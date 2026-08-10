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