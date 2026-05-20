from __future__ import annotations

from dataclasses import dataclass

import cv2

from gaon_hand.config.runtime import configure_runtime

configure_runtime()

import mediapipe as mp


@dataclass(frozen=True)
class TrackedHand:
    label: str
    landmarks: object


@dataclass(frozen=True)
class TrackingResult:
    hands: list[TrackedHand]


class MediaPipeHandTracker:
    def __init__(
        self,
        max_num_hands: int = 6,
        model_complexity: int = 1,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.6,
    ) -> None:
        self.mp_hands = mp.solutions.hands
        self._hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            model_complexity=model_complexity,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

    def track(self, frame) -> TrackingResult:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._hands.process(rgb_frame)

        hands: list[TrackedHand] = []
        if not (results.multi_hand_landmarks and results.multi_handedness):
            return TrackingResult(hands=hands)

        for landmarks, handedness in zip(
            results.multi_hand_landmarks,
            results.multi_handedness,
        ):
            label = handedness.classification[0].label
            hands.append(TrackedHand(label=label, landmarks=landmarks))

        return TrackingResult(hands=hands)
