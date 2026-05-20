from __future__ import annotations

from dataclasses import dataclass
import math

from gaon_hand.models.hand import HandSummary


@dataclass(frozen=True)
class PinchDebugState:
    label: str
    thumb_tip: tuple[int, int]
    index_tip: tuple[int, int]
    pinch_center: tuple[int, int]
    pinch_distance: float
    is_pinching: bool
    pinch_started: bool
    pinch_released: bool
    pinch_frames: int


class PinchStateTracker:
    def __init__(
        self,
        pinch_too_close_threshold: float,
        pinch_start_threshold: float,
        pinch_release_threshold: float,
    ) -> None:
        self.pinch_too_close_threshold = pinch_too_close_threshold
        self.pinch_start_threshold = pinch_start_threshold
        self.pinch_release_threshold = pinch_release_threshold
        self._active_by_label: dict[str, bool] = {}
        self._pinch_frames_by_label: dict[str, int] = {}

    def update(self, summaries: list[HandSummary]) -> list[PinchDebugState]:
        states: list[PinchDebugState] = []
        active_labels = {summary.label for summary in summaries}

        for label in list(self._active_by_label.keys()):
            if label not in active_labels:
                del self._active_by_label[label]
        for label in list(self._pinch_frames_by_label.keys()):
            if label not in active_labels:
                del self._pinch_frames_by_label[label]

        for summary in summaries:
            distance = math.dist(summary.thumb_tip, summary.index_tip)
            was_pinching = self._active_by_label.get(summary.label, False)
            if was_pinching:
                is_pinching = (
                    self.pinch_too_close_threshold <= distance <= self.pinch_release_threshold
                )
            else:
                is_pinching = (
                    self.pinch_too_close_threshold <= distance <= self.pinch_start_threshold
                )

            self._active_by_label[summary.label] = is_pinching
            pinch_started = is_pinching and not was_pinching
            pinch_released = was_pinching and not is_pinching
            if is_pinching:
                pinch_frames = self._pinch_frames_by_label.get(summary.label, 0) + 1
            else:
                pinch_frames = 0
            self._pinch_frames_by_label[summary.label] = pinch_frames
            center = (
                (summary.thumb_tip[0] + summary.index_tip[0]) // 2,
                (summary.thumb_tip[1] + summary.index_tip[1]) // 2,
            )
            states.append(
                PinchDebugState(
                    label=summary.label,
                    thumb_tip=summary.thumb_tip,
                    index_tip=summary.index_tip,
                    pinch_center=center,
                    pinch_distance=distance,
                    is_pinching=is_pinching,
                    pinch_started=pinch_started,
                    pinch_released=pinch_released,
                    pinch_frames=pinch_frames,
                )
            )

        return states
