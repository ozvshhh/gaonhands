from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HandSummary:
    label: str
    center: tuple[int, int]
    thumb_tip: tuple[int, int]
    index_tip: tuple[int, int]
    index_tip_normalized: tuple[float, float, float]
    fingers_up: dict[str, bool]
