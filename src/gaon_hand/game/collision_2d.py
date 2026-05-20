from __future__ import annotations


def point_in_rect(
    point: tuple[int, int],
    rect: tuple[int, int, int, int],
) -> bool:
    x, y = point
    rect_x, rect_y, rect_width, rect_height = rect
    return (
        rect_x <= x <= rect_x + rect_width
        and rect_y <= y <= rect_y + rect_height
    )
