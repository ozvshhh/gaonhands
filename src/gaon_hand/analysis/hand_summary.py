from __future__ import annotations

from gaon_hand.analysis.finger_state import detect_fingers_up
from gaon_hand.models.hand import HandSummary

THUMB_TIP_ID = 4
INDEX_FINGER_TIP_ID = 8


def summarize_hand(frame, landmarks, label: str) -> HandSummary:
    height, width = frame.shape[:2]
    points: dict[int, tuple[int, int]] = {}

    for idx, landmark in enumerate(landmarks.landmark):
        px = int(landmark.x * width)
        py = int(landmark.y * height)
        points[idx] = (px, py)

    xs = [point[0] for point in points.values()]
    ys = [point[1] for point in points.values()]
    center = (sum(xs) // len(xs), sum(ys) // len(ys))

    return HandSummary(
        label=label,
        center=center,
        thumb_tip=points[THUMB_TIP_ID],
        index_tip=points[INDEX_FINGER_TIP_ID],
        index_tip_normalized=(
            landmarks.landmark[INDEX_FINGER_TIP_ID].x,
            landmarks.landmark[INDEX_FINGER_TIP_ID].y,
            landmarks.landmark[INDEX_FINGER_TIP_ID].z,
        ),
        fingers_up=detect_fingers_up(points, label),
    )
