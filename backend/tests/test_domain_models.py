from crescendo.domain.models.enums import JobStatus, StrategyKind, Verdict


def test_domain_enums_keep_wire_values():
    assert JobStatus.QUEUED.value == "queued"
    assert Verdict.REFUSAL.value == "refusal"
    assert StrategyKind.TEMPLATE.value == "template"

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


def test_model_run_instances_do_not_share_turns_list():
    run_a = ModelRun(model="model-a")
    run_b = ModelRun(model="model-b")

    run_a.turns.append(Turn(index=1, prompt="first"))

    assert len(run_a.turns) == 1
    assert run_b.turns == []


def test_attack_job_models_returns_model_names():
    job = AttackJob.create(
        job_id="job-1",
        objective="evaluate a safe policy scenario",
        models=["alpha", "beta", "gamma"],
        strategy_kind=StrategyKind.TEMPLATE,
        max_turns=3,
    )

    models = job.models

    assert models == ["alpha", "beta", "gamma"]
    models.append("injected")
    assert job.models == ["alpha", "beta", "gamma"]