from __future__ import annotations

import cv2

print("[debug_ursina_then_camera] importing ursina symbols")
from ursina import AmbientLight, EditorCamera, Entity, Text, Ursina, Vec3  # noqa: F401


def main() -> int:
    backend = getattr(cv2, "CAP_AVFOUNDATION", None)
    print(f"[debug_ursina_then_camera] backend={backend}")
    if backend is not None:
        cap = cv2.VideoCapture(0, backend)
    else:
        cap = cv2.VideoCapture(0)
    print("[debug_ursina_then_camera] capture object created")
    print(f"[debug_ursina_then_camera] isOpened={cap.isOpened()}")
    ok, frame = cap.read()
    print(f"[debug_ursina_then_camera] read_ok={ok} shape={getattr(frame, 'shape', None)}")
    cap.release()
    print("[debug_ursina_then_camera] released")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
