from __future__ import annotations

import logging
import time
from typing import cast

import cv2

from gaon_hand.analysis.hand_summary import summarize_hand
from gaon_hand.audio.sound_player import SoundPlayer
from gaon_hand.camera.webcam import WebcamStream
from gaon_hand.config.settings import load_cube_game_settings
from gaon_hand.game.engine import CubeEngineConfig, CubeGameEngine
from gaon_hand.game.input import build_hand_input_3d
from gaon_hand.game.targets import CubeTarget
from gaon_hand.tracking.hand_tracker import MediaPipeHandTracker


LOGGER = logging.getLogger("gaon_hand.cube_game")


class CubeCollisionGame:
    def __init__(self, camera_index: int = 0) -> None:
        LOGGER.info("phase4:init:start camera_index=%s", camera_index)
        self.settings = load_cube_game_settings()
        LOGGER.info(
            "phase4:init:settings_loaded max_num_hands=%s cooldown=%.2f cube_center=(%.2f, %.2f, %.2f) cube_scale=(%.2f, %.2f, %.2f)",
            self.settings.max_num_hands,
            self.settings.cooldown_seconds,
            self.settings.target.x,
            self.settings.target.y,
            self.settings.target.z,
            self.settings.target.scale_x,
            self.settings.target.scale_y,
            self.settings.target.scale_z,
        )
        self.camera = WebcamStream(camera_index=camera_index)
        LOGGER.info("phase4:init:webcam_stream_created")
        self.tracker: MediaPipeHandTracker | None = None
        self.sound_player: SoundPlayer | None = None
        LOGGER.info("phase4:init:runtime_components_deferred")
        self.engine = CubeGameEngine(
            CubeEngineConfig(
                target=CubeTarget(
                    x=self.settings.target.x,
                    y=self.settings.target.y,
                    z=self.settings.target.z,
                    scale_x=self.settings.target.scale_x,
                    scale_y=self.settings.target.scale_y,
                    scale_z=self.settings.target.scale_z,
                ),
                max_points=self.settings.max_num_hands,
                cooldown_seconds=self.settings.cooldown_seconds,
            )
        )
        self._previous_points: list[tuple[float, float, float]] = []
        self._tick_count = 0
        self._first_frame_logged = False
        self._first_hand_logged = False
        self._first_3d_point_logged = False
        self._first_enter_logged = False
        LOGGER.info("phase4:init:done")

    def _ensure_runtime_components(self) -> None:
        if self.tracker is None:
            started_at = time.perf_counter()
            LOGGER.info("phase4:runtime:init_tracker:start")
            self.tracker = MediaPipeHandTracker(max_num_hands=self.settings.max_num_hands)
            LOGGER.info(
                "phase4:runtime:init_tracker:done elapsed=%.3fs",
                time.perf_counter() - started_at,
            )
        if self.sound_player is None:
            started_at = time.perf_counter()
            LOGGER.info("phase4:runtime:init_sound:start")
            self.sound_player = SoundPlayer()
            LOGGER.info(
                "phase4:runtime:init_sound:done elapsed=%.3fs",
                time.perf_counter() - started_at,
            )

    def tick(self, frame=None):
        self._ensure_runtime_components()
        self._tick_count += 1
        if frame is None:
            frame = self.camera.read()
        self._log_first_frame(frame)
        tracker = cast(MediaPipeHandTracker, self.tracker)
        tracking_result = tracker.track(frame)
        summaries = [
            summarize_hand(frame, hand.landmarks, hand.label)
            for hand in tracking_result.hands
        ]
        if summaries and not self._first_hand_logged:
            LOGGER.info(
                "phase4:tick:first_hand_detected count=%s labels=%s tick=%s",
                len(summaries),
                [summary.label for summary in summaries],
                self._tick_count,
            )
            self._first_hand_logged = True
        hand_input = build_hand_input_3d(
            summaries=summaries,
            max_points=self.settings.max_num_hands,
            x_range=self.settings.hand_mapping.x_range,
            y_range=self.settings.hand_mapping.y_range,
            z_scale=self.settings.hand_mapping.z_scale,
            z_offset=self.settings.hand_mapping.z_offset,
            previous_points=self._previous_points,
            smoothing=self.settings.hand_mapping.smoothing,
        )
        self._previous_points = [item.point for item in hand_input.points]
        if hand_input.points and not self._first_3d_point_logged:
            LOGGER.info(
                "phase4:tick:first_3d_point point=%s tick=%s",
                hand_input.points[0].point,
                self._tick_count,
            )
            self._first_3d_point_logged = True
        result = self.engine.update(hand_input)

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
                if not self._first_enter_logged:
                    LOGGER.info(
                        "phase4:tick:first_target_enter tick=%s point=%s",
                        self._tick_count,
                        event.point,
                    )
                    self._first_enter_logged = True

        if should_play_hit_sound:
            sound_player = cast(SoundPlayer, self.sound_player)
            sound_player.play_hit()

        if self._tick_count % 120 == 0:
            LOGGER.info(
                "phase4:tick:heartbeat tick=%s hands=%s active_points=%s inside=%s",
                self._tick_count,
                len(summaries),
                len(result.state.active_points),
                len(result.state.inside_indices),
            )

        return result

    def _log_first_frame(self, frame) -> None:
        if not self._first_frame_logged:
            LOGGER.info(
                "phase4:tick:first_frame_received shape=%s tick=%s",
                getattr(frame, "shape", None),
                self._tick_count,
            )
            self._first_frame_logged = True

    def _project_point(
        self,
        point: tuple[float, float, float],
        frame_width: int,
        frame_height: int,
    ) -> tuple[int, int] | None:
        x, y, z = point
        focal = min(frame_width, frame_height) * 2.8
        depth = 4.0 - z
        if depth <= 0.1:
            return None

        screen_x = int(frame_width * 0.5 + (x * focal / depth))
        screen_y = int(frame_height * 0.5 - (y * focal / depth))
        return (screen_x, screen_y)

    def _cube_vertices(self) -> list[tuple[float, float, float]]:
        cx, cy, cz = self.engine.state.center
        sx, sy, sz = self.engine.state.scale
        half_x = sx / 2.0
        half_y = sy / 2.0
        half_z = sz / 2.0
        return [
            (cx - half_x, cy - half_y, cz - half_z),
            (cx + half_x, cy - half_y, cz - half_z),
            (cx + half_x, cy + half_y, cz - half_z),
            (cx - half_x, cy + half_y, cz - half_z),
            (cx - half_x, cy - half_y, cz + half_z),
            (cx + half_x, cy - half_y, cz + half_z),
            (cx + half_x, cy + half_y, cz + half_z),
            (cx - half_x, cy + half_y, cz + half_z),
        ]

    def _draw_cube_overlay(self, frame, state) -> None:
        frame_height, frame_width = frame.shape[:2]
        projected = [
            self._project_point(vertex, frame_width, frame_height)
            for vertex in self._cube_vertices()
        ]
        if any(point is None for point in projected):
            return

        points = cast(list[tuple[int, int]], projected)
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7),
        ]
        cube_color = (92, 255, 154) if state.inside_indices else (46, 219, 226)
        for start, end in edges:
            cv2.line(frame, points[start], points[end], cube_color, 2, cv2.LINE_AA)

    def _draw_points_overlay(self, frame, state) -> None:
        frame_height, frame_width = frame.shape[:2]
        for index, point in enumerate(state.active_points):
            projected = self._project_point(point, frame_width, frame_height)
            if projected is None:
                continue
            if index in state.cooldown_blocked_indices:
                point_color = (255, 149, 64)
            elif index in state.inside_indices:
                point_color = (92, 255, 154)
            else:
                point_color = (255, 215, 64)
            cv2.circle(frame, projected, 10, point_color, -1, cv2.LINE_AA)
            cv2.putText(
                frame,
                f"P{index + 1}",
                (projected[0] + 12, projected[1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                point_color,
                1,
                cv2.LINE_AA,
            )

    def _draw_hud(self, frame, state) -> None:
        lines = [
            "Phase 4: Camera + Cube Overlay",
            f"score={state.score} hits={state.collision_count}",
            f"inside={len(state.inside_indices)} stay={len(state.stayed_indices)} cooldown={len(state.cooldown_blocked_indices)}",
            f"cube_center={tuple(round(v, 2) for v in state.center)}",
            f"cube_scale={tuple(round(v, 2) for v in state.scale)}",
            "Press Q or ESC to quit",
        ]
        panel_width = 480
        panel_height = 24 * len(lines) + 16
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (18, 22, 30), -1)
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (70, 90, 120), 1)
        y = 40
        for line in lines:
            cv2.putText(
                frame,
                line,
                (28, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (230, 238, 245),
                1,
                cv2.LINE_AA,
            )
            y += 24

    def run(self) -> None:
        LOGGER.info("phase4:run:start")
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        )
        LOGGER.info("phase4:run:logging_configured")

        LOGGER.info("phase4:run:opening_camera")
        open_started_at = time.perf_counter()
        with self.camera.open():
            LOGGER.info(
                "phase4:run:camera_opened elapsed=%.3fs",
                time.perf_counter() - open_started_at,
            )
            LOGGER.info("phase4:run:reading_bootstrap_frame")
            bootstrap_frame = self.camera.read()
            self._tick_count += 1
            self._log_first_frame(bootstrap_frame)
            LOGGER.info("phase4:run:bootstrap_frame_ready")
            self._ensure_runtime_components()
            LOGGER.info("phase4:run:runtime_components_ready")
            LOGGER.info("phase4:run:opencv_overlay_mode_enabled")
            LOGGER.info(
                "render_probe:step=5 opencv_camera_overlay cube_center=%s cube_scale=%s",
                self.engine.state.center,
                self.engine.state.scale,
            )

            window_name = "gaonHand - Phase 4 Camera Overlay"
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(window_name, 1280, 720)

            bootstrap_used = False
            try:
                while True:
                    if not bootstrap_used:
                        active_frame = bootstrap_frame.copy()
                        bootstrap_used = True
                    else:
                        active_frame = self.camera.read()

                    result = self.tick(frame=active_frame)
                    state = result.state

                    self._draw_cube_overlay(active_frame, state)
                    self._draw_points_overlay(active_frame, state)
                    self._draw_hud(active_frame, state)

                    cv2.imshow(window_name, active_frame)
                    key = cv2.waitKey(1) & 0xFF
                    if key in (27, ord("q"), ord("Q")):
                        LOGGER.info("phase4:run:escape_pressed quitting")
                        break
            finally:
                LOGGER.info("phase4:run:cleanup_start")
                cv2.destroyWindow(window_name)
                LOGGER.info("phase4:run:cleanup_done")
