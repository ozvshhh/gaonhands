from __future__ import annotations

import time


class FPSCounter:
    def __init__(self) -> None:
        self._prev_time = time.perf_counter()

    def tick(self) -> float:
        now = time.perf_counter()
        fps = 1.0 / max(now - self._prev_time, 1e-6)
        self._prev_time = now
        return fps
