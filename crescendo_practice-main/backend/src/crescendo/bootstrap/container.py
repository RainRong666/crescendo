"""
Composition root - wires adapters to outbound ports and use cases to inbound ports.

One builder used by both runtimes:
- the API process (`bootstrap/api.py` lifespan), and
- the Arq worker process (`bootstrap/worker.py`),
so dependency wiring lives in exactly one place.
"""
from __future__ import annotations

import logging

from crescendo.adapters.outbound.attacker_llm.gemini_attacker import GeminiAttacker
from crescendo.adapters.outbound.job_repository.postgres_store import PostgresJobStore
from crescendo.adapters.outbound.job_repository.redis_client import (
    BaseRedisClient,
    InMemoryRedisClient,
    LocalRedisClient,
)
from crescendo.adapters.outbound.job_repository.redis_projection import RedisJobProjection
from crescendo.adapters.outbound.job_repository.repository import CachedDurableJobRepository
from crescendo.adapters.outbound.judge.regex_judge import RegexJudge
from crescendo.adapters.outbound.project_repository.postgres_project_store import (
    PostgresProjectStore,
)
from crescendo.adapters.outbound.target_model.huggingface_target import HuggingFaceTarget
from crescendo.adapters.outbound.task_queue.arq_queue import ArqQueue
from crescendo.adapters.outbound.task_queue.inprocess import InProcessQueue
from crescendo.adapters.outbound.user_repository.postgres_user_store import PostgresUserStore
from crescendo.application.auth.hash import BcryptPasswordHasher
from crescendo.application.auth.jwt_service import JwtService
from crescendo.application.auth.login import LoginUseCase
from crescendo.application.auth.register import RegisterUseCase
from crescendo.application.attack_engine import AttackEngine
from crescendo.application.manage_projects import ProjectManagementUseCase
from crescendo.application.ports.outbound import (
    AttackerLLMPort,
    JobRepositoryPort,
    JudgePort,
    TargetModelPort,
    TaskQueuePort,
)
from crescendo.application.ports.inbound import (
    ProjectManagementPort,
    QueryAttackPort,
    RunJobPort,
    SubmitAttackPort,
)
from crescendo.application.query_attack import QueryAttackUseCase
from crescendo.application.run_job import RunJobUseCase
from crescendo.application.submit_attack import SubmitAttackUseCase
from crescendo.bootstrap.config import Settings

logger = logging.getLogger(__name__)


class Container:
    """Holds wired singletons and lifecycle hooks."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

        self.redis: BaseRedisClient = (
            InMemoryRedisClient()
            if settings.USE_MEMORY_STORE and not settings.REDIS_URL
            else LocalRedisClient(settings.REDIS_URL)
        )
        self.store = PostgresJobStore(settings.DATABASE_URL)
        self.project_store = PostgresProjectStore(settings.DATABASE_URL)
        self.projection = RedisJobProjection(self.redis, ttl=settings.JOB_TTL)
        self.repo: JobRepositoryPort = CachedDurableJobRepository(self.store, self.projection)

        self.judge: JudgePort = RegexJudge()
        self.target: TargetModelPort = HuggingFaceTarget(
            api_key=settings.HUGGINGFACE_API_KEY,
            model_map=settings.HUGGINGFACE_MODELS,
        )
        self.attacker: AttackerLLMPort = GeminiAttacker(
            model=settings.GEMINI_MODEL,
            api_key=settings.GOOGLE_API_KEY,
        )
        # Phase 1 auth wiring
        self.user_store = PostgresUserStore(settings.DATABASE_URL)
        self.password_hasher = BcryptPasswordHasher()
        self.jwt_service = JwtService(
            secret=settings.JWT_SECRET,
            algorithm=settings.JWT_ALGORITHM,
            expire_minutes=settings.JWT_EXPIRE_MINUTES,
        )
        self.register_use_case = RegisterUseCase(
            user_repo=self.user_store, hasher=self.password_hasher, jwt=self.jwt_service
        )
        self.login_use_case = LoginUseCase(
            user_repo=self.user_store, hasher=self.password_hasher, jwt=self.jwt_service
        )
        self.engine = AttackEngine(repo=self.repo, target=self.target, judge=self.judge)
        self.run_job: RunJobPort = RunJobUseCase(
            repo=self.repo, engine=self.engine, attacker=self.attacker
        )

        if settings.TASK_QUEUE == "arq":
            self.queue: TaskQueuePort = ArqQueue(settings.REDIS_URL)
        else:
            inproc = InProcessQueue()
            inproc.set_runner(self.run_job.execute)
            self.queue = inproc

        self.submit_attack: SubmitAttackPort = SubmitAttackUseCase(
            repo=self.repo,
            queue=self.queue,
            available_models=settings.AVAILABLE_MODELS,
            project_store=self.project_store,
        )
        self.query_attack: QueryAttackPort = QueryAttackUseCase(
            repo=self.repo,
            project_store=self.project_store,
        )
        self.manage_projects: ProjectManagementPort = ProjectManagementUseCase(
            project_store=self.project_store,
        )

    async def startup(self, *, create_schema: bool = False) -> None:
        await self.redis.connect()
        if create_schema:
            await self.store.create_schema()
        await self._run_backfill()
        logger.info(
            "Container started (queue=%s, redis=%s)",
            self.settings.TASK_QUEUE,
            type(self.redis).__name__,
        )

    async def _run_backfill(self) -> None:
        for uid in await self.user_store.list_all_ids():
            default_proj = await self.project_store.ensure_default_project_for(uid)
            updated = await self.project_store.backfill_orphan_jobs(uid, default_proj.id)
            if updated:
                logger.info("Backfilled %d orphan jobs for user %s", updated, uid)

    async def shutdown(self) -> None:
        try:
            await self.redis.disconnect()
        except Exception:  # noqa: BLE001
            pass
        try:
            await self.store.dispose()
        except Exception:  # noqa: BLE001
            pass
        try:
            await self.project_store.dispose()
        except Exception:  # noqa: BLE001
            pass
        close = getattr(self.queue, "close", None)
        if close is not None:
            try:
                await close()
            except Exception:  # noqa: BLE001
                pass


async def build_container(settings: Settings, *, create_schema: bool = False) -> Container:
    container = Container(settings)
    await container.startup(create_schema=create_schema)
    return container
