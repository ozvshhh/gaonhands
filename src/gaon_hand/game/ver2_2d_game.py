from __future__ import annotations

import logging

import cv2

from gaon_hand.analysis.hand_summary import summarize_hand
from gaon_hand.audio.sound_player import SoundPlayer
from gaon_hand.camera.webcam import WebcamStream
from gaon_hand.config.settings import load_ver2_2d_settings
from gaon_hand.game.engine import RectangleEngineConfig, RectangleGameEngine
from gaon_hand.game.input import build_hand_input
from gaon_hand.game.targets import RectangleTarget
from gaon_hand.render.overlay import OverlayRenderer
from gaon_hand.render.sprites import SpriteRenderer
from gaon_hand.services.capture import FrameCaptureService
from gaon_hand.tracking.hand_tracker import MediaPipeHandTracker
from gaon_hand.utils.fps import FPSCounter


LOGGER = logging.getLogger("gaon_hand.ver2_2d")


class Ver2PhaseAGame:
    def __init__(self, camera_index: int = 0) -> None:
        self.settings = load_ver2_2d_settings()
        self.camera = WebcamStream(camera_index=camera_index)
        self.tracker = MediaPipeHandTracker(max_num_hands=self.settings.max_num_hands)
        self.renderer = OverlayRenderer()
        self.sprite_renderer = SpriteRenderer()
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
        self.window_name = self.settings.window_name

    def run(self) -> None:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        )
        LOGGER.info(
            "ver2_2d:start window=%s max_hands=%s cooldown=%.2f rect=%s target_image=%s",
            self.window_name,
            self.settings.max_num_hands,
            self.settings.cooldown_seconds,
            self.settings.target.rect,
            self.settings.target_image_path,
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

                if should_play_hit_sound:
                    self.sound_player.play_hit()

                rendered_frame = frame.copy()
                sprite_alpha = 0.9 if state.inside_indices else 1.0
                self.sprite_renderer.draw_sprite(
                    rendered_frame,
                    self.settings.target_image_path,
                    state.rect,
                    alpha_scale=sprite_alpha,
                )
                self.renderer.draw_tracking(rendered_frame, tracking_result.hands)
                if self.settings.show_hand_summaries:
                    self.renderer.draw_overlay(
                        rendered_frame,
                        summaries=summaries,
                        fps=self.fps_counter.tick(),
                    )
                else:
                    self.renderer.draw_ver2_phase_b(
                        rendered_frame,
                        rect=state.rect,
                        active_points=state.active_points,
                        inside_indices=state.inside_indices,
                        cooldown_blocked_indices=state.cooldown_blocked_indices,
                        collision_count=state.collision_count,
                        score=state.score,
                        cooldown_seconds=self.settings.cooldown_seconds,
                        max_points=self.settings.max_num_hands,
                        fps=self.fps_counter.tick(),
                    )

                cv2.imshow(self.window_name, rendered_frame)
                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    LOGGER.info("ver2_2d:quit_requested")
                    break
                if key == ord("s"):
                    self.capture_service.save_frame(rendered_frame)

        cv2.destroyAllWindows()
