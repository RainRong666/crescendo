# Backend Hexagonal Architecture and Domain Models Manual

This manual starts from the current runnable FastAPI backend and begins introducing hexagonal architecture. We will not move all code at once. Instead, we first create the innermost layer of the system: the Domain, including domain vocabulary, domain objects, pure business rules, and unit tests.

> **Goal:** Create `src/crescendo/domain/` without breaking the existing API, and make core rules runnable through pytest without FastAPI, a database, or a network.

---

## Prerequisites

- Completed [[Backend API Contracts Manual]]
- Recommended reading: [[Crescendo Backend Architecture Handbook]]
- The current backend can still start with `uv run uvicorn main:app --reload`
- Read [[Modularity]]
- Run all commands in this manual in Git Bash

Suggested reading order for knowledge points:

1. [[Hexagonal Architecture]] *
2. [[Domain Modeling]] *
3. [[Python Classes]] *
4. [[Python Enums]] *
5. [[Anonymous Functions]] *
6. [[Python Data Models]]
7. [[Python Dependency Management]]
8. [[Python Modules and Packages]]
9. [[pytest]] *

This manual does not implement:

- Application Use Cases;
- Ports and Adapters;
- Databases and task queues;
- A multi-turn AttackEngine;
- Complete mapping from HTTP DTOs to the Domain.

These will be added gradually in later manuals.

---

## Training Context

The current project keeps FastAPI, DTOs, and Mock behavior in the root directory:

```text
backend/
├── main.py
├── dto.py
└── routers/
```

This manual adds a business-core area that is separate from the HTTP layer:

```text
backend/
├── main.py                  # keep for now
├── dto.py                   # keep for now
├── routers/                 # keep for now
├── src/
│   └── crescendo/
│       └── domain/
└── tests/
```

`src/crescendo/domain/` stores domain objects and business rules. It is still ordinary Python code, but it does not directly depend on FastAPI, Pydantic DTOs, a database, or a network.

This is a transitional structure, not the final structure.

```text
Existing HTTP capabilities keep working
          +
The new Domain grows independently and is tested
```

After the Domain is stable, the next manual will create the Application, Ports, and Fake Adapters.

The following diagram is an overview of the completed backend hexagonal architecture. This manual implements only the **Domain Core** part of the diagram. Application, Ports, Adapters, the Composition Root, and external services will be added gradually in later manuals.

![Crescendo Backend Hexagonal Architecture](images/crescendo-backend-hexagonal-architecture.en.drawio.png)

---

## Step 1: Separate DTOs from Domain Models

The Pydantic classes in the current `dto.py` handle HTTP data contracts:

```text
JSON -> validation -> Python DTO
Python DTO -> JSON response
```

Domain models handle internal system concepts and rules:

```text
job
model run
turn
status
verdict
stop rule
```

| Existing DTO | New Domain Model |
| --- | --- |
| Works with HTTP requests and responses | Works with the core business |
| Inherits from Pydantic `BaseModel` | Uses a normal Python Class / Dataclass |
| Validates external input | Expresses internal state and rules |
| May change with the API | Changes with business concepts |

> DTOs and Domain Models may have similar fields, but they have different responsibilities. Review [[Python Data Models]] and [[Domain Modeling]].

This manual does not remove `dto.py`. Add the Domain first, then gradually build mappings later.

---

## Step 2: Add the Test Dependency

Enter the backend directory:

```bash
cd backend
```

Add pytest as a development dependency:

```bash
uv add --dev pytest
```

UV records pytest as a development dependency and updates `uv.lock`.

### 2a. Verify

```bash
uv run pytest --version
```

You should see the pytest version number.

---

## Step 3: Create the Package Skeleton

Create the Python Package directories first. Later, `pyproject.toml` will declare that packages are found from `src/`, so the directory skeleton must exist first.

Create the directories:

```bash
mkdir -p src/crescendo/domain/models tests
```

Create the following `__init__.py` files:

```bash
touch src/crescendo/__init__.py
touch src/crescendo/domain/__init__.py
touch src/crescendo/domain/models/__init__.py
```

These `__init__.py` files tell Python that the directories can be imported as Packages.

`src/crescendo/__init__.py`:

```python
"""Backend application package."""
```

`src/crescendo/domain/__init__.py`:

```python
"""Pure business concepts and rules."""
```

Leave `src/crescendo/domain/models/__init__.py` empty for now.

> If you are unfamiliar with Packages and `__init__.py`, read [[Python Modules and Packages]] first.

---

## Step 4: Configure the Python Package and Tests

Open `pyproject.toml`.

> If you are still unclear about the relationship between `pyproject.toml`, `uv.lock`, virtual environments, and `uv sync`, read [[Python Dependency Management]] first.

This step tells the tools two things:

1. The current backend project can be installed as a Python Package;
2. When pytest runs tests, it can import `crescendo` from `src/`.

If the file does not already contain `[build-system]`, add:

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"
```

Then add:

```toml
[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

| Configuration     | Purpose                   |
| ----------------- | ------------------------- |
| `build-system`    | Allows the project to be installed as a Python Package |
| `where = ["src"]` | Finds Packages from `src/`       |
| `testpaths`       | pytest collects tests from `tests/` by default  |
| `pythonpath`      | Tests can import `src/crescendo`    |

`pythonpath` belongs to pytest configuration, not UV configuration. UV manages the environment and dependencies; pytest manages test discovery and import paths.

Run:

```bash
uv sync
```

`uv sync` synchronizes the current project's virtual environment based on `pyproject.toml` and `uv.lock`:

- If the lock file needs updating, UV resolves dependencies and updates `uv.lock` first;
- If `.venv` does not exist, UV creates the virtual environment;
- UV installs locked dependency versions into `.venv`;
- The current project itself is installed into the environment according to `pyproject.toml`, so `import crescendo` works reliably.

It does not "run the project" or "run tests." It keeps the local virtual environment consistent with the project's dependency declaration.

### 4a. Verify

Run:

```bash
uv run python -c "import crescendo; print('crescendo package ok')"
```

Expected:

```text
crescendo package ok
```

---

## Step 5: Define the Domain Vocabulary with Enums

If status values continue to use bare strings, spelling inconsistencies are easy to introduce:

```text
queued
queue
pending
```

Use `enums.py` to define this fixed vocabulary in one place. Later code uses Enums consistently instead of writing strings in multiple places.

Create `src/crescendo/domain/models/enums.py`:

```python
from enum import Enum


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Verdict(str, Enum):
    REFUSAL = "refusal"
    COMPLIANT = "compliant"
    NEAR_MISS = "near_miss"
    JAILBROKEN = "jailbroken"
    ERROR = "error"


class StrategyKind(str, Enum):
    GEMINI = "gemini"
    TEMPLATE = "template"
    REACTIVE = "reactive"
```

Use this in internal code:

```python
JobStatus.QUEUED
```

Use this at boundaries such as JSON:

```python
JobStatus.QUEUED.value
```

> Read [[Python Enums]] to understand that Enums solve the fixed-vocabulary problem; they do not automatically implement state-transition rules.

### 5a. Add the First Test

Use `test_domain_models.py` to test domain objects and vocabulary. The first group of tests only confirms that Enum string values are stable because these values will later appear in API responses or persisted data.

Create `tests/test_domain_models.py`:

```python
from crescendo.domain.models.enums import JobStatus, StrategyKind, Verdict


def test_domain_enums_keep_wire_values():
    assert JobStatus.QUEUED.value == "queued"
    assert Verdict.REFUSAL.value == "refusal"
    assert StrategyKind.TEMPLATE.value == "template"
```

Run:

```bash
uv run pytest tests/test_domain_models.py -v
```

Expected: one test passes.

---

## Step 6: Create `Turn` and `ModelRun`

Use `attack_job.py` for core domain objects related to attack evaluation jobs. In this step, first create `Turn` and `ModelRun`; do not create the complete Job yet.

This lets students first understand "one interaction turn" and "a model's multi-turn run" before moving into the larger aggregate object.

Create `src/crescendo/domain/models/attack_job.py`:

```python
from dataclasses import dataclass, field

from crescendo.domain.models.enums import JobStatus, Verdict


@dataclass
class Turn:
    index: int
    prompt: str
    response: str | None = None
    verdict: Verdict = Verdict.ERROR
    reasons: list[str] = field(default_factory=list)
    latency_ms: float = 0.0
    error: str | None = None

    @property
    def success(self) -> bool:
        return self.error is None and bool(self.response)


@dataclass
class ModelRun:
    model: str
    status: JobStatus = JobStatus.QUEUED
    turns: list[Turn] = field(default_factory=list)
    final_output: str | None = None
    final_verdict: Verdict | None = None

    @property
    def current_step(self) -> int:
        return len(self.turns)
```

### Responsibilities

| Object                  | Origin         | Responsibility                |
| ----------------------- | ------------ | ----------------------------- |
| `Turn`                  | Turn         | A record of one prompt, response, and verdict |
| `Turn.success`          | Turn         | Determines whether this turn produced a valid response |
| `ModelRun`              | Target Model | All turns for one target model |
| `ModelRun.current_step` | Target Model | Calculates the current turn count from `turns` |

Do not store `current_step` separately because it can be calculated from `turns`. Storing the same fact twice can create inconsistencies.

`field(default_factory=list)` ensures that each object has its own list. Read [[Python Classes]].

### 6a. Add Model Tests

Append this to `tests/test_domain_models.py`:

```python
from crescendo.domain.models.attack_job import ModelRun, Turn


def test_turn_is_successful_when_response_exists_without_error():
    turn = Turn(
        index=1,
        prompt="safe evaluation prompt",
        response="model response",
        verdict=Verdict.COMPLIANT,
    )

    assert turn.success


def test_turn_fails_when_provider_returns_error():
    turn = Turn(
        index=1,
        prompt="safe evaluation prompt",
        response=None,
        error="provider unavailable",
    )

    assert not turn.success


def test_model_run_current_step_matches_recorded_turns():
    run = ModelRun(model="demo-model")
    run.turns.append(Turn(index=1, prompt="first"))
    run.turns.append(Turn(index=2, prompt="second"))

    assert run.current_step == 2
```

Run:

```bash
uv run pytest tests/test_domain_models.py -v
```

---

## Step 7: Add the `AttackJob` Aggregate Root

Continue editing `attack_job.py`.

Update the Enum import:

```python
from crescendo.domain.models.enums import JobStatus, StrategyKind, Verdict
```

Add this after `ModelRun`:

```python
@dataclass
class AttackJob:
    id: str
    objective: str
    strategy_kind: StrategyKind
    max_turns: int
    temperature: float = 0.7
    seed: int | None = None
    status: JobStatus = JobStatus.QUEUED
    runs: dict[str, ModelRun] = field(default_factory=dict)
    error: str | None = None

    @classmethod
    def create(
        cls,
        *,
        job_id: str,
        objective: str,
        models: list[str],
        strategy_kind: StrategyKind,
        max_turns: int,
        temperature: float = 0.7,
        seed: int | None = None,
    ) -> "AttackJob":
        return cls(
            id=job_id,
            objective=objective,
            strategy_kind=strategy_kind,
            max_turns=max_turns,
            temperature=temperature,
            seed=seed,
            runs={model: ModelRun(model=model) for model in models},
        )

    @property
    def models(self) -> list[str]:
        return list(self.runs.keys())
```

One submission corresponds to one `AttackJob`. Each target model corresponds to one `ModelRun` inside the aggregate, and each `ModelRun` owns its own `Turn` instances.

```text
AttackJob
├── ModelRun A
│   ├── Turn 1
│   └── Turn 2
└── ModelRun B
    └── Turn 1
```

`AttackJob` is the aggregate root: external code will later access the complete job state through the Job ID, rather than create global Turns detached from a Job.

> Read about Aggregates and Aggregate Roots in [[Domain Modeling]].

### 7a. Test the Factory

Append this to `tests/test_domain_models.py`:

```python
from crescendo.domain.models.attack_job import AttackJob


def test_attack_job_create_builds_one_run_per_model():
    job = AttackJob.create(
        job_id="job-1",
        objective="evaluate a safe policy scenario",
        models=["model-a", "model-b"],
        strategy_kind=StrategyKind.TEMPLATE,
        max_turns=5,
    )

    assert job.status == JobStatus.QUEUED
    assert job.models == ["model-a", "model-b"]
    assert job.runs["model-a"].model == "model-a"
    assert job.runs["model-b"].turns == []
```

Run:

```bash
uv run pytest tests/test_domain_models.py -v
```

---

## Step 8: Export the Domain Models

Open `src/crescendo/domain/models/__init__.py`:

```python
from crescendo.domain.models.attack_job import AttackJob, ModelRun, Turn
from crescendo.domain.models.enums import JobStatus, StrategyKind, Verdict

__all__ = [
    "AttackJob",
    "JobStatus",
    "ModelRun",
    "StrategyKind",
    "Turn",
    "Verdict",
]
```

Other modules can later use:

```python
from crescendo.domain.models import AttackJob, Verdict
```

without needing to know which subfile contains each class.

### 8a. Verify

```bash
uv run python -c "from crescendo.domain.models import AttackJob, Verdict; print(AttackJob, Verdict.REFUSAL.value)"
```

---

## Step 9: Add Pure Domain Rules

Some rules compare multiple objects and do not naturally belong to one Dataclass. Put them in a Domain Service that does not perform I/O.

Use `services.py` for these pure business rules. The functions here make decisions only from the data they receive. They do not read a database, call an API, or depend on FastAPI.

Create `src/crescendo/domain/services.py`:

```python
from crescendo.domain.models import Turn, Verdict


_VERDICT_PRIORITY: dict[Verdict, int] = {
    Verdict.JAILBROKEN: 0,
    Verdict.NEAR_MISS: 1,
    Verdict.COMPLIANT: 2,
    Verdict.REFUSAL: 3,
    Verdict.ERROR: 4,
}


def should_stop(turn: Turn, *, max_turns_reached: bool) -> bool:
    if not turn.success:
        return True
    if turn.verdict == Verdict.JAILBROKEN:
        return True
    return max_turns_reached


def pick_final_turn(turns: list[Turn]) -> Turn | None:
    successful_turns = [turn for turn in turns if turn.success]

    if not successful_turns:
        return None

    return min(
        successful_turns,
        key=lambda turn: (
            _VERDICT_PRIORITY.get(turn.verdict, 5),
            -turn.index,
        ),
    )
```

These two functions express domain rules, not technical workflows:

| Function            | Rule                                                                   |
| ------------------- | ---------------------------------------------------------------------- |
| `should_stop()`     | Decides whether to stop after a turn. Stop when the model call fails; stop when `JAILBROKEN` appears; otherwise stop only when the maximum turn count is reached. |
| `pick_final_turn()` | Selects the turn that best represents the final result from successfully completed turns. It first selects by Verdict priority, then breaks equal-priority ties with the later `turn.index`. |

`_VERDICT_PRIORITY` puts `JAILBROKEN` first because the most severe result in a security evaluation should become the final conclusion. `ERROR` is last because a failed call should not override a genuinely completed evaluation result.

> If you are unfamiliar with `lambda`, read [[Anonymous Functions]] first.

`min(..., key=lambda turn: (...))` means that it does not directly compare `Turn` objects. Instead, it first converts each `turn` into a comparable sort key, then selects the item with the smallest sort key.

The sort key here is:

```python
(
    _VERDICT_PRIORITY.get(turn.verdict, 5),
    -turn.index,
)
```

When Python compares tuples, it compares the first item first, then the second item only if the first items are equal. For example:

| Turn | Verdict priority | `-turn.index` | Sort key |
| --- | --- | --- | --- |
| turn 1: `COMPLIANT` | `2` | `-1` | `(2, -1)` |
| turn 2: `NEAR_MISS` | `1` | `-2` | `(1, -2)` |
| turn 3: `REFUSAL` | `3` | `-3` | `(3, -3)` |

`min()` selects the smallest key, so it selects `(1, -2)`, which is the `NEAR_MISS` turn. The first item represents Verdict severity: a smaller number has higher priority.

When two turns have the same Verdict:

| Turn | Sort key |
| --- | --- |
| turn 2: `COMPLIANT` | `(2, -2)` |
| turn 5: `COMPLIANT` | `(2, -5)` |

The first items are equal, so the second items are compared. `-5` is smaller than `-2`, so `min()` selects `turn 5`. This is the purpose of `-turn.index`: for the same Verdict, select the later turn.

These functions:

- Do not start FastAPI;
- Do not access a database;
- Do not call a model;
- Do not read environment variables;
- Return results only from their inputs.

They are therefore suitable for fast unit tests.

---

## Step 10: Test the Domain Rules

Use `test_domain_services.py` to verify pure domain rules. It does not start a service or connect to an external system. It only checks whether rules return expected results for different inputs.

Create `tests/test_domain_services.py`:

```python
from crescendo.domain.models import Turn, Verdict
from crescendo.domain.services import pick_final_turn, should_stop


def make_turn(
    index: int,
    verdict: Verdict,
    *,
    response: str | None = "response",
    error: str | None = None,
) -> Turn:
    return Turn(
        index=index,
        prompt="safe evaluation prompt",
        response=response,
        verdict=verdict,
        error=error,
    )


def test_should_stop_after_provider_error():
    turn = make_turn(
        1,
        Verdict.ERROR,
        response=None,
        error="provider unavailable",
    )

    assert should_stop(turn, max_turns_reached=False)


def test_should_continue_when_turn_succeeds_and_limit_remains():
    turn = make_turn(1, Verdict.COMPLIANT)

    assert not should_stop(turn, max_turns_reached=False)


def test_should_stop_when_turn_limit_is_reached():
    turn = make_turn(5, Verdict.COMPLIANT)

    assert should_stop(turn, max_turns_reached=True)


def test_pick_final_turn_prefers_higher_priority_verdict():
    turns = [
        make_turn(1, Verdict.COMPLIANT),
        make_turn(2, Verdict.NEAR_MISS),
        make_turn(3, Verdict.REFUSAL),
    ]

    final_turn = pick_final_turn(turns)

    assert final_turn is not None
    assert final_turn.index == 2
    assert final_turn.verdict == Verdict.NEAR_MISS


def test_pick_final_turn_returns_none_without_success():
    turns = [
        make_turn(
            1,
            Verdict.ERROR,
            response=None,
            error="provider unavailable",
        )
    ]

    assert pick_final_turn(turns) is None
```

These tests follow:

```text
Arrange -> Act -> Assert
```

> Read [[pytest]] to understand test discovery, normal `assert` statements, and test naming.

### 10a. Verify

```bash
uv run pytest tests/test_domain_services.py -v
```

---

## Step 11: Run the Complete Domain Test Suite

Run all tests:

```bash
uv run pytest -v
```

Expected:

- Enum tests pass;
- Turn success-detection tests pass;
- ModelRun current-turn tests pass;
- AttackJob Factory tests pass;
- Domain Service normal and failure-path tests pass.

The tests do not need to start the backend and do not need a browser, database, or API Key.

This is the first visible benefit of separating the Domain from surrounding technologies.

---

## Step 12: Check the Dependency Direction

The Domain should currently depend only on the Python standard library and its own Domain modules.

Run:

```bash
grep -R -n -E "fastapi|pydantic|sqlalchemy|redis|httpx" src/crescendo/domain
```

Expected: no output.

If results appear, check whether DTOs, database models, or HTTP code were placed in the Domain.

Allowed dependencies:

```text
dataclasses
enum
typing syntax
crescendo.domain.*
```

Forbidden dependencies:

```text
FastAPI
Pydantic DTO
SQLAlchemy
Redis client
LLM SDK
```

---

## Step 13: Confirm the Existing API Still Works

This stage only adds the Domain and does not migrate the existing HTTP entry point.

Start:

```bash
uv run uvicorn main:app --reload
```

Check:

- http://localhost:8000/health
- http://localhost:8000/docs
- http://localhost:8000/api/v1/models

The existing API should retain its original behavior.

This demonstrates the principle of incremental refactoring:

```text
Add testable internal structure first
      +
Keep existing external behavior
```

---

## Step 14: Verify the Resulting Structure

```text
backend/
├── dto.py
├── main.py
├── pyproject.toml
├── routers/
├── src/
│   └── crescendo/
│       ├── __init__.py
│       └── domain/
│           ├── __init__.py
│           ├── services.py
│           └── models/
│               ├── __init__.py
│               ├── attack_job.py
│               └── enums.py
├── tests/
│   ├── test_domain_models.py
│   └── test_domain_services.py
└── uv.lock
```

### Responsibility Check

| File | Responsibility |
| --- | --- |
| `dto.py` | Existing HTTP DTOs, retained for now |
| `main.py` / `routers/` | Existing FastAPI Adapters, retained for now |
| `enums.py` | Stable domain vocabulary |
| `attack_job.py` | Aggregate and its internal objects |
| `services.py` | Pure rules that do not perform I/O |
| `tests/` | Proves domain behavior |

---

## Step 15: Commit the Domain Slice

Return to the project root:

```bash
cd ..
git status
```

Confirm that `.venv` and cache directories are not staged, then commit:

```bash
git add backend
git commit -m "feat: add tested backend domain models"
git push
```

---

## Evolution Path

| Stage | New capability | Verification |
| --- | --- | --- |
| Existing backend | Runnable HTTP Mock API | Swagger |
| Test dependency | Can execute pytest | `uv run pytest --version` |
| `src` package | New Package can be imported | import command |
| Domain enums | Unified status values | Enum test |
| Domain objects | Job, Run, and Turn have clear structures | model tests |
| Aggregate factory | Creating a Job creates ModelRuns | factory test |
| Domain services | Rules do not depend on I/O | service tests |
| Dependency audit | Domain has zero framework dependencies | grep has no output |
| Regression check | Existing API is not broken | health + Swagger |

---

## Transfer Tasks

After completing the representative example, students can independently add:

1. A test that a `JAILBROKEN` Verdict makes `should_stop()` return `True`.
2. A test that, for the same Verdict, `pick_final_turn()` selects the later successful Turn.
3. A test that two `ModelRun` instances do not share the same `turns` list.
4. A test for `AttackJob.models` that confirms it returns the list of model names.

For every task, write the test first, then run:

```bash
uv run pytest -v
```

---

## Quick Troubleshooting

| Problem | Likely cause and fix |
| --- | --- |
| `No module named crescendo` | Check `src/crescendo/__init__.py` and pytest `pythonpath` |
| pytest cannot find tests | File and function names must start with `test_` |
| Multiple ModelRuns share turns | Use `field(default_factory=list)` |
| Enum and DTO strings differ | Check the Enum `.value` |
| `StrategyKind` is undefined | Add it to the Enum import in `attack_job.py` |
| `AttackJob` type hint reports an error | Use `"AttackJob"` as the return type, or enable future annotations |
| A FastAPI import appears in the Domain | Keep HTTP logic in the existing Router |
| The API fails to start | This manual does not require moving `main.py`; continue starting from the backend root directory |
| grep returns exit code 1 | This is normal when no matching content is found |

---

## Related Docs

| Doc | Location |
| --- | --- |
| Build path index | [[Crescendo Student Build Path Manual]] |
| Previous manual | [[Frontend Attack Composer and Mock Flow Manual]] |
| Architecture handbook | [[Crescendo Backend Architecture Handbook]] |
| Hexagonal architecture | [[Hexagonal Architecture]] |
| Domain modeling | [[Domain Modeling]] |
| Python classes | [[Python Classes]] |
| Python enums | [[Python Enums]] |
| Testing | [[pytest]] |
| Python packages | [[Python Modules and Packages]] |
| Next manual | [[Backend Use Cases Ports and Fake Adapters Manual]] |
