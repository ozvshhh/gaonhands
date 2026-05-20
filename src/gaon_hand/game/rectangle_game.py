from __future__ import annotations

import logging
import cv2

from gaon_hand.analysis.hand_summary import summarize_hand
from gaon_hand.audio.sound_player import SoundPlayer
from gaon_hand.camera.webcam import WebcamStream
from gaon_hand.config.settings import load_rectangle_game_settings
from gaon_hand.game.engine import RectangleEngineConfig, RectangleGameEngine
from gaon_hand.game.input import build_hand_input
from gaon_hand.game.targets import RectangleTarget
from gaon_hand.render.overlay import OverlayRenderer
from gaon_hand.services.capture import FrameCaptureService
from gaon_hand.tracking.hand_tracker import MediaPipeHandTracker
from gaon_hand.utils.fps import FPSCounter


LOGGER = logging.getLogger("gaon_hand.rectangle_game")


class RectangleCollisionGame:
    def __init__(self, camera_index: int = 0) -> None:
        self.settings = load_rectangle_game_settings()
        self.camera = WebcamStream(camera_index=camera_index)
        self.tracker = MediaPipeHandTracker(max_num_hands=self.settings.max_num_hands)
        self.renderer = OverlayRenderer()
        self.capture_service = FrameCaptureService()
        self.fps_counter = FPSCounter()
        self.sound_player = SoundPlayer()
        self.engine = RectangleGameEngine(
            RectangleEngineConfig(
                target=RectangleTarget(
                    x=self.settings.target.x,
                    y=self.settings.target.y,
                    width=self.settings.target.width,
                    height=self.settings.target.height,
                ),
                max_points=self.settings.max_num_hands,
                cooldown_seconds=self.settings.cooldown_seconds,
            )
        )
        self.window_name = "gaonHand - Rectangle Game"

    def run(self) -> None:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        )

        with self.camera.open() as camera:
            while True:
                frame = camera.read()
                tracking_result = self.tracker.track(frame)
                summaries = [
                    summarize_hand(frame, hand.landmarks, hand.label)
                    for hand in tracking_result.hands
                ]
                hand_input = build_hand_input(
                    summaries=summaries,
                    max_points=self.settings.max_num_hands,
                )
                result = self.engine.update(hand_input)
                state = result.state

                should_play_hit_sound = False
                for event in result.events:
                    if event.event_type == "target_enter":
                        should_play_hit_sound = True
                        LOGGER.info(
                            "event=%s slot=%s hand=%s point=%s score=%s total_hits=%s cooldown=%.2f",
                            event.event_type,
                            event.slot + 1,
                            event.hand_label,
                            event.point,
                            event.score,
                            event.total_hits,
                            self.settings.cooldown_seconds,
                        )
                    elif event.event_type == "target_exit":
                        LOGGER.debug(
                            "event=%s slot=%s hand=%s point=%s",
                            event.event_type,
                            event.slot + 1,
                            event.hand_label,
                            event.point,
                        )

                if should_play_hit_sound:
                    self.sound_player.play_hit()

                rendered_frame = frame.copy()
                self.renderer.draw_tracking(rendered_frame, tracking_result.hands)
                if self.settings.show_hand_summaries:
                    self.renderer.draw_overlay(
                        rendered_frame,
                        summaries=summaries,
                        fps=self.fps_counter.tick(),
                    )
                else:
                    self.renderer.draw_status_bar(
                        rendered_frame,
                        fps=self.fps_counter.tick(),
                    )
                self.renderer.draw_rectangle_game(
                    rendered_frame,
                    rect=state.rect,
                    active_points=state.active_points,
                    inside_indices=state.inside_indices,
                    stayed_indices=state.stayed_indices,
                    cooldown_blocked_indices=state.cooldown_blocked_indices,
                    collision_count=state.collision_count,
                    score=state.score,
                    cooldown_seconds=self.settings.cooldown_seconds,
                    max_points=self.settings.max_num_hands,
                )

                cv2.imshow(self.window_name, rendered_frame)
                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break
                if key == ord("s"):
                    self.capture_service.save_frame(rendered_frame)

        cv2.destroyAllWindows()
