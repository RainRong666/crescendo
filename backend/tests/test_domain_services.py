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


def test_should_stop_when_verdict_is_jailbroken():
    turn = make_turn(1, Verdict.JAILBROKEN)

    assert should_stop(turn, max_turns_reached=False)


def test_pick_final_turn_prefers_later_turn_for_same_verdict():
    turns = [
        make_turn(2, Verdict.COMPLIANT),
        make_turn(5, Verdict.COMPLIANT),
    ]

    final_turn = pick_final_turn(turns)

    assert final_turn is not None
    assert final_turn.index == 5