"""
Arq worker entrypoint (used only when TASK_QUEUE=arq).

Run with:  arq crescendo.bootstrap.worker.WorkerSettings

Executes queued attack jobs in a separate process from the API, so jobs
survive API restarts and can be retried/scaled independently.
"""
from __future__ import annotations

from arq.connections import RedisSettings

from crescendo.adapters.outbound.task_queue.arq_queue import RUN_ATTACK_TASK
from crescendo.bootstrap.config import get_settings
from crescendo.bootstrap.container import Container
from crescendo.bootstrap.observability import configure_logging


async def run_attack_job(ctx, job_id: str) -> None:
    await ctx["container"].run_job.execute(job_id)


# arq dispatches by function name; keep it aligned with the enqueue task name.
run_attack_job.__name__ = RUN_ATTACK_TASK


async def _startup(ctx) -> None:
    configure_logging()
    container = Container(get_settings())
    await container.startup(create_schema=False)
    ctx["container"] = container


async def _shutdown(ctx) -> None:
    await ctx["container"].shutdown()


class WorkerSettings:
    functions = [run_attack_job]
    on_startup = _startup
    on_shutdown = _shutdown
    redis_settings = RedisSettings.from_dsn(get_settings().REDIS_URL)
