from __future__ import annotations

import cv2

from gaon_hand.config.runtime import configure_runtime

configure_runtime()

print("[debug_mediapipe_ursina_then_camera] importing mediapipe")
import mediapipe as mp

print("[debug_mediapipe_ursina_then_camera] creating Hands()")
hands = mp.solutions.hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    model_complexity=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6,
)
print(f"[debug_mediapipe_ursina_then_camera] hands_created={hands is not None}")

print("[debug_mediapipe_ursina_then_camera] importing ursina symbols")
from ursina import AmbientLight, EditorCamera, Entity, Text, Ursina, Vec3  # noqa: F401


def main() -> int:
    backend = getattr(cv2, "CAP_AVFOUNDATION", None)
    print(f"[debug_mediapipe_ursina_then_camera] backend={backend}")
    if backend is not None:
        cap = cv2.VideoCapture(0, backend)
    else:
        cap = cv2.VideoCapture(0)
    print("[debug_mediapipe_ursina_then_camera] capture object created")
    print(f"[debug_mediapipe_ursina_then_camera] isOpened={cap.isOpened()}")
    ok, frame = cap.read()
    print(
        f"[debug_mediapipe_ursina_then_camera] read_ok={ok} shape={getattr(frame, 'shape', None)}"
    )
    cap.release()
    print("[debug_mediapipe_ursina_then_camera] released")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
