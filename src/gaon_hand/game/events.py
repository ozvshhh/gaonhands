from __future__ import annotations

from dataclasses import dataclass
import time


@dataclass(frozen=True)
class CollisionTransition:
    entered: bool
    inside: bool


@dataclass(frozen=True)
class GameEvent:
    event_type: str
    slot: int
    hand_label: str
    point: tuple[int, int] | None
    score: int
    total_hits: int


class EnterEventTracker:
    def __init__(self) -> None:
        self._was_inside = False

    def update(self, is_inside: bool) -> CollisionTransition:
        entered = not self._was_inside and is_inside
        self._was_inside = is_inside
        return CollisionTransition(entered=entered, inside=is_inside)


@dataclass(frozen=True)
class MultiCollisionTransition:
    entered_indices: list[int]
    inside_indices: list[int]
    stayed_indices: list[int]
    exited_indices: list[int]
    cooldown_blocked_indices: list[int]


class MultiEnterEventTracker:
    def __init__(self, max_points: int = 6, cooldown_seconds: float = 0.0) -> None:
        self._was_inside = [False] * max_points
        self._last_entered_at = [0.0] * max_points
        self._cooldown_seconds = cooldown_seconds

    def update(self, inside_states: list[bool]) -> MultiCollisionTransition:
        entered_indices: list[int] = []
        inside_indices: list[int] = []
        stayed_indices: list[int] = []
        exited_indices: list[int] = []
        cooldown_blocked_indices: list[int] = []
        now = time.monotonic()

        if len(inside_states) > len(self._was_inside):
            self._was_inside.extend([False] * (len(inside_states) - len(self._was_inside)))
            self._last_entered_at.extend(
                [0.0] * (len(inside_states) - len(self._last_entered_at))
            )

        for index, is_inside in enumerate(inside_states):
            was_inside = self._was_inside[index]
            if not was_inside and is_inside:
                elapsed = now - self._last_entered_at[index]
                if elapsed >= self._cooldown_seconds:
                    entered_indices.append(index)
                    self._last_entered_at[index] = now
                else:
                    cooldown_blocked_indices.append(index)
            if is_inside:
                inside_indices.append(index)
            if was_inside and is_inside:
                stayed_indices.append(index)
            if was_inside and not is_inside:
                exited_indices.append(index)
            self._was_inside[index] = is_inside

        for index in range(len(inside_states), len(self._was_inside)):
            self._was_inside[index] = False

        return MultiCollisionTransition(
            entered_indices=entered_indices,
            inside_indices=inside_indices,
            stayed_indices=stayed_indices,
            exited_indices=exited_indices,
            cooldown_blocked_indices=cooldown_blocked_indices,
        )
