from __future__ import annotations


FINGER_TIP_IDS = {
    "thumb": 4,
    "index": 8,
    "middle": 12,
    "ring": 16,
    "pinky": 20,
}

FINGER_PIP_IDS = {
    "thumb": 3,
    "index": 6,
    "middle": 10,
    "ring": 14,
    "pinky": 18,
}


def detect_fingers_up(
    points: dict[int, tuple[int, int]],
    label: str,
) -> dict[str, bool]:
    fingers_up: dict[str, bool] = {}

    thumb_tip_x = points[FINGER_TIP_IDS["thumb"]][0]
    thumb_ip_x = points[FINGER_PIP_IDS["thumb"]][0]
    if label == "Right":
        fingers_up["thumb"] = thumb_tip_x < thumb_ip_x
    else:
        fingers_up["thumb"] = thumb_tip_x > thumb_ip_x

    for finger in ("index", "middle", "ring", "pinky"):
        tip_y = points[FINGER_TIP_IDS[finger]][1]
        pip_y = points[FINGER_PIP_IDS[finger]][1]
        fingers_up[finger] = tip_y < pip_y

    return fingers_up
