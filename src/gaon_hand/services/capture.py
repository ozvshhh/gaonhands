from __future__ import annotations

import time

import cv2

from gaon_hand.utils.paths import output_capture_dir


class FrameCaptureService:
    def __init__(self) -> None:
        self.capture_dir = output_capture_dir()
        self.capture_dir.mkdir(parents=True, exist_ok=True)

    def save_frame(self, frame) -> None:
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        path = self.capture_dir / f"frame-{timestamp}.png"
        cv2.imwrite(str(path), frame)
        print(f"Saved frame to {path}")
