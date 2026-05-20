from __future__ import annotations

import cv2


def main() -> int:
    backend = getattr(cv2, "CAP_AVFOUNDATION", None)
    print(f"[debug_camera_open] backend={backend}")
    if backend is not None:
        cap = cv2.VideoCapture(0, backend)
    else:
        cap = cv2.VideoCapture(0)
    print("[debug_camera_open] capture object created")
    print(f"[debug_camera_open] isOpened={cap.isOpened()}")
    ok, frame = cap.read()
    print(f"[debug_camera_open] read_ok={ok} shape={getattr(frame, 'shape', None)}")
    cap.release()
    print("[debug_camera_open] released")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
