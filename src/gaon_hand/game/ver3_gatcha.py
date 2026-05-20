from __future__ import annotations

from dataclasses import dataclass
import logging

import cv2

from gaon_hand.analysis.hand_summary import summarize_hand
from gaon_hand.analysis.pinch_metrics import PinchDebugState, PinchStateTracker
from gaon_hand.camera.webcam import WebcamStream
from gaon_hand.config.settings import load_ver3_gatcha_settings
from gaon_hand.render.overlay import OverlayRenderer
from gaon_hand.render.sprites import SpriteRenderer
from gaon_hand.tracking.hand_tracker import MediaPipeHandTracker
from gaon_hand.utils.fps import FPSCounter


LOGGER = logging.getLogger("gaon_hand.ver3_gatcha")


@dataclass
class PlushState:
    rect: tuple[int, int, int, int]
    grabbed_by: str | None = None
    grab_offset: tuple[int, int] = (0, 0)
    drop_count: int = 0
    missing_frames: int = 0
    is_falling: bool = False
    is_success: bool = False
    stable_frames: int = 0
    last_stable_rect: tuple[int, int, int, int] | None = None


class Ver3GatchaDebugGame:
    def __init__(self, camera_index: int = 0) -> None:
        self.settings = load_ver3_gatcha_settings()
        self.camera = WebcamStream(camera_index=camera_index)
        self.tracker = MediaPipeHandTracker(max_num_hands=self.settings.max_num_hands)
        self.overlay = OverlayRenderer()
        self.sprite_renderer = SpriteRenderer()
        self.fps_counter = FPSCounter()
        self.pinch_tracker = PinchStateTracker(
            pinch_too_close_threshold=self.settings.pinch_too_close_threshold,
            pinch_start_threshold=self.settings.pinch_start_threshold,
            pinch_release_threshold=self.settings.pinch_release_threshold,
        )
        self.window_name = self.settings.window_name
        self.plush = PlushState(rect=self.settings.target.rect)

    def run(self) -> None:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        )
        LOGGER.info(
            (
                "v3_gatcha:start window=%s max_hands=%s pinch_min=%.2f pinch_start=%.2f "
                "pinch_release=%.2f grab_min_frames=%s hand_missing_drop_frames=%s "
                "target_rect=%s target_image=%s"
            ),
            self.window_name,
            self.settings.max_num_hands,
            self.settings.pinch_too_close_threshold,
            self.settings.pinch_start_threshold,
            self.settings.pinch_release_threshold,
            self.settings.grab_min_pinch_frames,
            self.settings.hand_missing_drop_frames,
            self.plush.rect,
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
                pinch_states = self.pinch_tracker.update(summaries)
                self._update_plush(pinch_states, frame.shape[:2])

                rendered_frame = frame.copy()
                if self.settings.show_tracking:
                    self.overlay.draw_tracking(rendered_frame, tracking_result.hands)
                self._draw_scene(rendered_frame, pinch_states, fps=self.fps_counter.tick())

                cv2.imshow(self.window_name, rendered_frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    LOGGER.info("v3_gatcha:quit_requested")
                    break

        cv2.destroyAllWindows()

    def _update_plush(
        self,
        pinch_states: list[PinchDebugState],
        frame_shape: tuple[int, int],
    ) -> None:
        if self.plush.is_success:
            return

        if self.plush.grabbed_by is not None:
            active_state = next(
                (state for state in pinch_states if state.label == self.plush.grabbed_by),
                None,
            )
            if active_state is None:
                fallback_state = self._find_reassigned_owner(pinch_states)
                if fallback_state is not None:
                    LOGGER.info(
                        "v3_gatcha:ownership_reassigned from=%s to=%s center=%s rect=%s",
                        self.plush.grabbed_by,
                        fallback_state.label,
                        fallback_state.pinch_center,
                        self.plush.rect,
                    )
                    self.plush.grabbed_by = fallback_state.label
                    self.plush.missing_frames = 0
                    active_state = fallback_state
                else:
                    self.plush.missing_frames += 1
                    if self.plush.missing_frames < self.settings.hand_missing_drop_frames:
                        LOGGER.info(
                            (
                                "v3_gatcha:hand_missing_grace hand=%s grace=%s/%s rect=%s"
                            ),
                            self.plush.grabbed_by,
                            self.plush.missing_frames,
                            self.settings.hand_missing_drop_frames,
                            self.plush.rect,
                        )
                        return
                    self._begin_drop(reason="hand_missing", hand_label=self.plush.grabbed_by)
                    return

            if active_state.pinch_released:
                self._begin_drop(reason="pinch_released", hand_label=active_state.label)
                return

            if active_state.is_pinching:
                self.plush.missing_frames = 0
                self._move_plush_to_center(active_state.pinch_center)
                self.plush.is_falling = False
                self.plush.stable_frames = 0
                self.plush.last_stable_rect = self.plush.rect
            return

        for state in pinch_states:
            if not state.is_pinching:
                continue
            if state.pinch_frames < self.settings.grab_min_pinch_frames:
                continue
            if not self._point_in_rect(state.thumb_tip, self.plush.rect):
                continue
            if not self._point_in_rect(state.index_tip, self.plush.rect):
                continue

            rect_x, rect_y, rect_w, rect_h = self.plush.rect
            center_x = rect_x + rect_w // 2
            center_y = rect_y + rect_h // 2
            self.plush.grab_offset = (
                center_x - state.pinch_center[0],
                center_y - state.pinch_center[1],
            )
            self.plush.grabbed_by = state.label
            self.plush.missing_frames = 0
            self.plush.is_falling = False
            self.plush.stable_frames = 0
            self.plush.last_stable_rect = self.plush.rect
            self._move_plush_to_center(state.pinch_center)
            LOGGER.info(
                (
                    "v3_gatcha:grab hand=%s center=%s thumb=%s index=%s "
                    "distance=%.1f pinch_frames=%s offset=%s rect=%s"
                ),
                state.label,
                state.pinch_center,
                state.thumb_tip,
                state.index_tip,
                state.pinch_distance,
                state.pinch_frames,
                self.plush.grab_offset,
                self.plush.rect,
            )
            break

        self._update_falling_and_success(frame_shape)

    def _begin_drop(self, reason: str, hand_label: str | None) -> None:
        LOGGER.info(
            "v3_gatcha:drop reason=%s hand=%s rect=%s drops=%s",
            reason,
            hand_label,
            self.plush.rect,
            self.plush.drop_count + 1,
        )
        self.plush.grabbed_by = None
        self.plush.drop_count += 1
        self.plush.missing_frames = 0
        self.plush.is_falling = True
        self.plush.stable_frames = 0
        self.plush.last_stable_rect = self.plush.rect

    def _update_falling_and_success(self, frame_shape: tuple[int, int]) -> None:
        frame_height, frame_width = frame_shape
        x, y, width, height = self.plush.rect
        floor_top = min(self.settings.floor_y, frame_height - 1)
        max_y = max(0, floor_top - height)

        if self.plush.is_falling or y < max_y:
            new_y = min(y + self.settings.fall_speed, max_y)
            self.plush.rect = (
                max(0, min(x, max(0, frame_width - width))),
                new_y,
                width,
                height,
            )
            self.plush.is_falling = new_y < max_y
            if self.plush.is_falling:
                return

        if self._rect_intersects(self.plush.rect, self.settings.success_zone.rect):
            movement = self._rect_movement(
                self.plush.last_stable_rect or self.plush.rect,
                self.plush.rect,
            )
            if movement <= self.settings.stable_movement_threshold:
                self.plush.stable_frames += 1
            else:
                self.plush.stable_frames = 0
            self.plush.last_stable_rect = self.plush.rect

            if self.plush.stable_frames == 1:
                LOGGER.info(
                    "v3_gatcha:success_zone_enter rect=%s zone=%s",
                    self.plush.rect,
                    self.settings.success_zone.rect,
                )

            if self.plush.stable_frames >= self.settings.stable_frames_required:
                self.plush.is_success = True
                self.plush.is_falling = False
                LOGGER.info(
                    (
                        "v3_gatcha:success rect=%s zone=%s "
                        "stable_frames=%s movement_threshold=%s"
                    ),
                    self.plush.rect,
                    self.settings.success_zone.rect,
                    self.plush.stable_frames,
                    self.settings.stable_movement_threshold,
                )
        else:
            if self.plush.stable_frames > 0:
                LOGGER.info(
                    "v3_gatcha:success_zone_exit rect=%s zone=%s",
                    self.plush.rect,
                    self.settings.success_zone.rect,
                )
            self.plush.stable_frames = 0
            self.plush.last_stable_rect = self.plush.rect

    def _move_plush_to_center(self, pinch_center: tuple[int, int]) -> None:
        _, _, width, height = self.plush.rect
        offset_x, offset_y = self.plush.grab_offset
        center_x = pinch_center[0] + offset_x
        center_y = pinch_center[1] + offset_y
        new_x = int(center_x - (width / 2))
        new_y = int(center_y - (height / 2))
        self.plush.rect = (new_x, new_y, width, height)

    @staticmethod
    def _point_in_rect(point: tuple[int, int], rect: tuple[int, int, int, int]) -> bool:
        x, y, width, height = rect
        px, py = point
        return x <= px <= x + width and y <= py <= y + height

    def _find_reassigned_owner(
        self,
        pinch_states: list[PinchDebugState],
    ) -> PinchDebugState | None:
        rect_x, rect_y, rect_w, rect_h = self.plush.rect
        rect_center = (rect_x + rect_w // 2, rect_y + rect_h // 2)
        candidate: PinchDebugState | None = None
        best_distance: float | None = None

        for state in pinch_states:
            if not state.is_pinching:
                continue
            if state.pinch_frames < self.settings.grab_min_pinch_frames:
                continue
            dx = state.pinch_center[0] - rect_center[0]
            dy = state.pinch_center[1] - rect_center[1]
            distance_sq = (dx * dx) + (dy * dy)
            max_distance = max(rect_w, rect_h)
            if distance_sq > max_distance * max_distance:
                continue
            if best_distance is None or distance_sq < best_distance:
                best_distance = distance_sq
                candidate = state

        return candidate

    @staticmethod
    def _rect_intersects(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
        ax, ay, aw, ah = a
        bx, by, bw, bh = b
        return not (ax + aw < bx or bx + bw < ax or ay + ah < by or by + bh < ay)

    @staticmethod
    def _rect_movement(
        previous: tuple[int, int, int, int],
        current: tuple[int, int, int, int],
    ) -> int:
        px, py, _, _ = previous
        cx, cy, _, _ = current
        return abs(cx - px) + abs(cy - py)

    def _draw_scene(
        self,
        frame,
        pinch_states: list[PinchDebugState],
        fps: float,
    ) -> None:
        self.sprite_renderer.draw_sprite(
            frame,
            sprite_path=self.settings.target_image_path,
            rect=self.plush.rect,
            alpha_scale=1.0,
        )

        floor_y = min(self.settings.floor_y, frame.shape[0] - 1)
        zone_x, zone_y, zone_w, zone_h = self.settings.success_zone.rect
        zone_color = (92, 255, 154) if self._rect_intersects(self.plush.rect, self.settings.success_zone.rect) else (120, 180, 255)
        cv2.line(frame, (0, floor_y), (frame.shape[1], floor_y), (255, 180, 90), 2, cv2.LINE_AA)
        cv2.rectangle(frame, (zone_x, zone_y), (zone_x + zone_w, zone_y + zone_h), zone_color, 2)
        cv2.putText(
            frame,
            "SUCCESS ZONE",
            (zone_x + 8, max(24, zone_y - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            zone_color,
            2,
            cv2.LINE_AA,
        )

        rect_x, rect_y, rect_w, rect_h = self.plush.rect
        if self.plush.is_success:
            border_color = (92, 255, 154)
        elif self.plush.grabbed_by:
            border_color = (255, 210, 90)
        elif self.plush.is_falling:
            border_color = (255, 160, 90)
        else:
            border_color = (120, 180, 255)
        cv2.rectangle(frame, (rect_x, rect_y), (rect_x + rect_w, rect_y + rect_h), border_color, 2)

        if self.plush.grabbed_by is not None:
            active_state = next(
                (state for state in pinch_states if state.label == self.plush.grabbed_by),
                None,
            )
            if active_state is not None:
                center_x = rect_x + rect_w // 2
                center_y = rect_y + rect_h // 2
                cv2.line(
                    frame,
                    active_state.pinch_center,
                    (center_x, center_y),
                    (92, 255, 154),
                    2,
                    cv2.LINE_AA,
                )

        self._draw_pinch_debug(frame, pinch_states, fps=fps)

    def _draw_pinch_debug(self, frame, pinch_states, fps: float) -> None:
        panel_width = 620
        panel_height = 270
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (16, 20, 28), -1)
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (72, 88, 112), 1)

        if self.plush.is_success:
            plush_label = "success"
        elif self.plush.grabbed_by:
            plush_label = "grabbed"
        elif self.plush.is_falling:
            plush_label = "falling"
        else:
            plush_label = "idle"
        lines = [
            "v3_gatcha Step 9-13",
            f"FPS {fps:.1f}",
            f"pinch_min={self.settings.pinch_too_close_threshold:.1f}",
            f"pinch_start={self.settings.pinch_start_threshold:.1f}",
            f"pinch_release={self.settings.pinch_release_threshold:.1f}",
            f"grab_min_frames={self.settings.grab_min_pinch_frames}",
            f"missing_drop_frames={self.settings.hand_missing_drop_frames}",
            f"plush_state={plush_label}",
            f"grabbed_by={self.plush.grabbed_by or '-'}",
            f"missing_frames={self.plush.missing_frames}",
            f"plush_rect={self.plush.rect}",
            f"drop_count={self.plush.drop_count}",
            f"floor_y={self.settings.floor_y}",
            f"success_zone={self.settings.success_zone.rect}",
            f"stable_frames={self.plush.stable_frames}/{self.settings.stable_frames_required}",
            "Q / ESC to quit",
        ]
        y = 42
        for line in lines:
            cv2.putText(
                frame,
                line,
                (28, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.63,
                (232, 238, 246),
                1,
                cv2.LINE_AA,
            )
            y += 24

        if not pinch_states:
            cv2.putText(
                frame,
                "No hands detected",
                (28, y + 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (120, 180, 255),
                2,
                cv2.LINE_AA,
            )
            return

        for index, state in enumerate(pinch_states):
            thumb_color = (255, 160, 0)
            index_color = (0, 255, 255)
            pinch_color = (92, 255, 154) if state.is_pinching else (88, 170, 255)

            cv2.circle(frame, state.thumb_tip, 10, thumb_color, -1, cv2.LINE_AA)
            cv2.circle(frame, state.index_tip, 10, index_color, -1, cv2.LINE_AA)
            cv2.circle(frame, state.pinch_center, 9, pinch_color, -1, cv2.LINE_AA)
            cv2.line(frame, state.thumb_tip, state.index_tip, pinch_color, 2, cv2.LINE_AA)

            text_y = 246 + index * 30
            event_label = "start" if state.pinch_started else "release" if state.pinch_released else "-"
            cv2.putText(
                frame,
                (
                    f"{state.label} dist={state.pinch_distance:.1f} "
                    f"pinch={'ON' if state.is_pinching else 'OFF'} "
                    f"frames={state.pinch_frames} "
                    f"event={event_label} center={state.pinch_center}"
                ),
                (28, text_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.56,
                pinch_color,
                1,
                cv2.LINE_AA,
            )
