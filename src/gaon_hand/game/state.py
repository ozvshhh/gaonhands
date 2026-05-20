from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RectangleGameState:
    rect: tuple[int, int, int, int]
    active_hand_labels: list[str] = field(default_factory=list)
    active_points: list[tuple[int, int]] = field(default_factory=list)
    collision_count: int = 0
    score: int = 0
    inside_indices: list[int] = field(default_factory=list)
    stayed_indices: list[int] = field(default_factory=list)
    exited_indices: list[int] = field(default_factory=list)
    cooldown_blocked_indices: list[int] = field(default_factory=list)


@dataclass
class CubeGameState:
    center: tuple[float, float, float]
    scale: tuple[float, float, float]
    active_hand_labels: list[str] = field(default_factory=list)
    active_points: list[tuple[float, float, float]] = field(default_factory=list)
    collision_count: int = 0
    score: int = 0
    inside_indices: list[int] = field(default_factory=list)
    stayed_indices: list[int] = field(default_factory=list)
    exited_indices: list[int] = field(default_factory=list)
    cooldown_blocked_indices: list[int] = field(default_factory=list)
