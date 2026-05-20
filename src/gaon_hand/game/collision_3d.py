from __future__ import annotations


def point_in_box(
    point: tuple[float, float, float],
    center: tuple[float, float, float],
    scale: tuple[float, float, float],
) -> bool:
    x, y, z = point
    cx, cy, cz = center
    sx, sy, sz = scale
    return (
        (cx - sx / 2) <= x <= (cx + sx / 2)
        and (cy - sy / 2) <= y <= (cy + sy / 2)
        and (cz - sz / 2) <= z <= (cz + sz / 2)
    )
