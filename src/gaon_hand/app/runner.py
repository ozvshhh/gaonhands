from __future__ import annotations

import cv2

from gaon_hand.analysis.hand_summary import summarize_hand
from gaon_hand.camera.webcam import WebcamStream
from gaon_hand.render.overlay import OverlayRenderer
from gaon_hand.services.capture import FrameCaptureService
from gaon_hand.tracking.hand_tracker import MediaPipeHandTracker
from gaon_hand.utils.fps import FPSCounter


class HandTrackingApp:
    def __init__(self, camera_index: int = 0) -> None:
        self.camera = WebcamStream(camera_index=camera_index)
        self.tracker = MediaPipeHandTracker()
        self.renderer = OverlayRenderer()
        self.capture_service = FrameCaptureService()
        self.fps_counter = FPSCounter()
        self.window_name = "gaonHand - Hand Tracking"

    def run(self) -> None:
        with self.camera.open() as camera:
            while True:
                frame = camera.read()
                tracking_result = self.tracker.track(frame)
                summaries = [
                    summarize_hand(frame, hand.landmarks, hand.label)
                    for hand in tracking_result.hands
                ]

                rendered_frame = frame.copy()
                self.renderer.draw_tracking(rendered_frame, tracking_result.hands)
                self.renderer.draw_overlay(
                    rendered_frame,
                    summaries=summaries,
                    fps=self.fps_counter.tick(),
                )

                cv2.imshow(self.window_name, rendered_frame)
                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break
                if key == ord("s"):
                    self.capture_service.save_frame(rendered_frame)

        cv2.destroyAllWindows()
