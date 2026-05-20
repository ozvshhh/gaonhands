from __future__ import annotations

from dataclasses import dataclass

from gaon_hand.models.hand import HandSummary


@dataclass(frozen=True)
class HandInputPoint:
    slot: int
    label: str
    point: tuple[int, int]


@dataclass(frozen=True)
class HandInputFrame:
    points: list[HandInputPoint]


@dataclass(frozen=True)
class HandInputPoint3D:
    slot: int
    label: str
    point: tuple[float, float, float]


@dataclass(frozen=True)
class HandInputFrame3D:
    points: list[HandInputPoint3D]


def build_hand_input(
    summaries: list[HandSummary],
    max_points: int,
) -> HandInputFrame:
    points = [
        HandInputPoint(
            slot=index,
            label=summary.label,
            point=summary.index_tip,
        )
        for index, summary in enumerate(summaries[:max_points])
    ]
    return HandInputFrame(points=points)


def build_hand_input_3d(
    summaries: list[HandSummary],
    max_points: int,
    x_range: float,
    y_range: float,
    z_scale: float,
    z_offset: float,
    previous_points: list[tuple[float, float, float]] | None = None,
    smoothing: float = 0.0,
) -> HandInputFrame3D:
    points: list[HandInputPoint3D] = []
    previous_points = previous_points or []

    for index, summary in enumerate(summaries[:max_points]):
        norm_x, norm_y, norm_z = summary.index_tip_normalized
        mapped_point = (
            (norm_x - 0.5) * x_range * 2.0,
            (0.5 - norm_y) * y_range * 2.0,
            (-norm_z * z_scale) - z_offset,
        )

        if index < len(previous_points):
            prev_x, prev_y, prev_z = previous_points[index]
            alpha = max(0.0, min(1.0, smoothing))
            mapped_point = (
                (1.0 - alpha) * mapped_point[0] + alpha * prev_x,
                (1.0 - alpha) * mapped_point[1] + alpha * prev_y,
                (1.0 - alpha) * mapped_point[2] + alpha * prev_z,
            )

        points.append(
            HandInputPoint3D(
                slot=index,
                label=summary.label,
                point=mapped_point,
            )
        )

    return HandInputFrame3D(points=points)
