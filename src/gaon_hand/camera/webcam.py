from __future__ import annotations

from contextlib import AbstractContextManager

import cv2


class WebcamStream(AbstractContextManager["WebcamStream"]):
    def __init__(
        self,
        camera_index: int = 0,
        mirror: bool = True,
        width: int | None = None,
        height: int | None = None,
        fps: int | None = None,
    ) -> None:
        self.camera_index = camera_index
        self.mirror = mirror
        self.width = width
        self.height = height
        self.fps = fps
        self._capture: cv2.VideoCapture | None = None

    def open(self) -> "WebcamStream":
        backend = getattr(cv2, "CAP_AVFOUNDATION", None)
        if backend is not None:
            self._capture = cv2.VideoCapture(self.camera_index, backend)
        else:
            self._capture = cv2.VideoCapture(self.camera_index)
        if not self._capture.isOpened():
            raise RuntimeError(
                "Webcam could not be opened. Check macOS camera permission and device index."
            )
        if self.width is not None:
            self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        if self.height is not None:
            self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        if self.fps is not None:
            self._capture.set(cv2.CAP_PROP_FPS, self.fps)
        return self

    @property
    def actual_width(self) -> int | None:
        if self._capture is None:
            return None
        return int(self._capture.get(cv2.CAP_PROP_FRAME_WIDTH))

    @property
    def actual_height(self) -> int | None:
        if self._capture is None:
            return None
        return int(self._capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    @property
    def actual_fps(self) -> float | None:
        if self._capture is None:
            return None
        return float(self._capture.get(cv2.CAP_PROP_FPS))

    def read(self):
        if self._capture is None:
            raise RuntimeError("WebcamStream must be opened before reading frames.")

        ok, frame = self._capture.read()
        if not ok:
            raise RuntimeError("Frame read failed. Exiting.")

        if self.mirror:
            frame = cv2.flip(frame, 1)

        return frame

    def close(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()
