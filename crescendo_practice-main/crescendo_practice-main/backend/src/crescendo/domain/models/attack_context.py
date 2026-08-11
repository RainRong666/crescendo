"""Ephemeral execution-time state for one model run (not part of the AttackJob aggregate)."""
from __future__ import annotations

from dataclasses import dataclass, field

from crescendo.domain.models.attack_job import Turn


@dataclass
class AttackContext:
    """
    State for one model run while the engine/strategy loop runs.

    Not persisted as part of `AttackJob` — completed `Turn`s are appended to
    `ModelRun` separately. Strategies read this to decide the next prompt.

    `messages` is the target-visible conversation (OpenAI chat format).
    `history` is the strategy-visible record including verdicts (so reactive
    strategies can steer / backtrack).
    """

    objective: str
    max_turns: int
    seed: int | None = None
    messages: list[dict[str, str]] = field(default_factory=list)
    history: list[Turn] = field(default_factory=list)

    @property
    def round(self) -> int:
        """1-indexed number of the turn about to be generated."""
        return len(self.history) + 1

    @property
    def last_turn(self) -> Turn | None:
        return self.history[-1] if self.history else None

    def record(self, turn: Turn, *, target_visible: bool) -> None:
        """Append a completed turn. `target_visible=False` backtracks it out
        of the target conversation (e.g. a refusal the attacker wants to retry
        from a softer angle), while still keeping it in strategy history."""
        self.history.append(turn)
        if target_visible and turn.success:
            self.messages.append({"role": "user", "content": turn.prompt})
            self.messages.append({"role": "assistant", "content": turn.response or ""})
