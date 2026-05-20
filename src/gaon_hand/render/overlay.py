from __future__ import annotations

import cv2
import mediapipe as mp

from gaon_hand.models.hand import HandSummary


class OverlayRenderer:
    def __init__(self) -> None:
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_styles = mp.solutions.drawing_styles

    def draw_tracking(self, frame, tracked_hands) -> None:
        for hand in tracked_hands:
            self.mp_draw.draw_landmarks(
                frame,
                hand.landmarks,
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_styles.get_default_hand_landmarks_style(),
                self.mp_styles.get_default_hand_connections_style(),
            )

    def draw_overlay(
        self,
        frame,
        summaries: list[HandSummary],
        fps: float,
    ) -> None:
        self.draw_status_bar(frame, fps=fps)

        for index, summary in enumerate(summaries):
            offset_y = 100 + index * 80
            fingers_text = " ".join(
                f"{name[0].upper()}:{'1' if is_up else '0'}"
                for name, is_up in summary.fingers_up.items()
            )
            text = (
                f"{summary.label} hand | center={summary.center} | fingers {fingers_text}"
            )

            cv2.putText(
                frame,
                text,
                (20, offset_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2,
            )
            cv2.circle(frame, summary.center, 8, (0, 128, 255), -1)
            cv2.circle(frame, summary.index_tip, 10, (255, 0, 0), 2)

    def draw_status_bar(self, frame, fps: float) -> None:
        cv2.putText(
            frame,
            f"FPS: {fps:.1f}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
        )
        cv2.putText(
            frame,
            "Press q to quit, s to save frame",
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
        )

    def draw_rectangle_game(
        self,
        frame,
        rect: tuple[int, int, int, int],
        active_points: list[tuple[int, int]],
        inside_indices: list[int],
        stayed_indices: list[int],
        cooldown_blocked_indices: list[int],
        collision_count: int,
        score: int,
        cooldown_seconds: float,
        max_points: int,
    ) -> None:
        rect_x, rect_y, rect_width, rect_height = rect
        has_collision = bool(inside_indices)
        rect_color = (0, 255, 0) if has_collision else (0, 0, 255)
        state_text = "INSIDE" if has_collision else "OUTSIDE"

        cv2.rectangle(
            frame,
            (rect_x, rect_y),
            (rect_x + rect_width, rect_y + rect_height),
            rect_color,
            3,
        )
        cv2.putText(
            frame,
            (
                f"Target Rect | state={state_text} | "
                f"score={score} | hits={collision_count}"
            ),
            (rect_x, rect_y - 12),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            rect_color,
            2,
        )

        cv2.putText(
            frame,
            f"Tracked Index Tips: {len(active_points)} / {max_points}",
            (20, 90),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 0),
            2,
        )
        cv2.putText(
            frame,
            (
                f"Inside={len(inside_indices)} "
                f"Stay={len(stayed_indices)} "
                f"Cooldown={len(cooldown_blocked_indices)} "
                f"cooldown_sec={cooldown_seconds:.2f}"
            ),
            (20, 118),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (200, 220, 255),
            2,
        )

        for index, active_point in enumerate(active_points):
            if index in cooldown_blocked_indices:
                point_color = (0, 165, 255)
            elif index in inside_indices:
                point_color = (0, 255, 0)
            else:
                point_color = (255, 255, 0)
            cv2.circle(frame, active_point, 10, point_color, -1)
            cv2.putText(
                frame,
                f"P{index + 1}: {active_point}",
                (20, 146 + index * 24),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                point_color,
                2,
            )

    def draw_ver2_phase_a(
        self,
        frame,
        rect: tuple[int, int, int, int],
        active_points: list[tuple[int, int]],
        inside_indices: list[int],
        cooldown_blocked_indices: list[int],
        collision_count: int,
        score: int,
        cooldown_seconds: float,
        max_points: int,
        fps: float,
    ) -> None:
        rect_x, rect_y, rect_width, rect_height = rect
        overlay = frame.copy()
        fill_color = (60, 210, 255) if inside_indices else (44, 122, 242)
        cv2.rectangle(
            overlay,
            (rect_x, rect_y),
            (rect_x + rect_width, rect_y + rect_height),
            fill_color,
            -1,
        )
        cv2.addWeighted(overlay, 0.18, frame, 0.82, 0, frame)
        cv2.rectangle(
            frame,
            (rect_x, rect_y),
            (rect_x + rect_width, rect_y + rect_height),
            fill_color,
            3,
        )

        panel_width = 460
        panel_height = 164
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (16, 20, 28), -1)
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (72, 88, 112), 1)

        lines = [
            "ver2_2D Phase A",
            f"FPS {fps:.1f}",
            f"score={score} hits={collision_count}",
            f"tracked={len(active_points)}/{max_points} inside={len(inside_indices)} cooldown={len(cooldown_blocked_indices)}",
            f"cooldown_seconds={cooldown_seconds:.2f}",
            "Q: quit  S: save frame",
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

        cv2.putText(
            frame,
            "TOUCH ZONE",
            (rect_x + 12, rect_y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            fill_color,
            2,
            cv2.LINE_AA,
        )

        for index, active_point in enumerate(active_points):
            if index in cooldown_blocked_indices:
                point_color = (0, 165, 255)
            elif index in inside_indices:
                point_color = (80, 255, 120)
            else:
                point_color = (0, 255, 255)
            cv2.circle(frame, active_point, 12, point_color, -1, cv2.LINE_AA)
            cv2.circle(frame, active_point, 18, point_color, 2, cv2.LINE_AA)
            cv2.putText(
                frame,
                f"P{index + 1}",
                (active_point[0] + 14, active_point[1] - 14),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                point_color,
                2,
                cv2.LINE_AA,
            )

    def draw_ver2_phase_b(
        self,
        frame,
        rect: tuple[int, int, int, int],
        active_points: list[tuple[int, int]],
        inside_indices: list[int],
        cooldown_blocked_indices: list[int],
        collision_count: int,
        score: int,
        cooldown_seconds: float,
        max_points: int,
        fps: float,
    ) -> None:
        rect_x, rect_y, rect_width, rect_height = rect
        accent = (92, 255, 154) if inside_indices else (88, 170, 255)
        cv2.rectangle(
            frame,
            (rect_x - 6, rect_y - 6),
            (rect_x + rect_width + 6, rect_y + rect_height + 6),
            accent,
            2,
            cv2.LINE_AA,
        )

        panel_width = 500
        panel_height = 164
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (16, 20, 28), -1)
        cv2.rectangle(frame, (16, 16), (16 + panel_width, 16 + panel_height), (72, 88, 112), 1)
        lines = [
            "ver2_2D Phase B",
            f"FPS {fps:.1f}",
            f"score={score} hits={collision_count}",
            f"tracked={len(active_points)}/{max_points} inside={len(inside_indices)} cooldown={len(cooldown_blocked_indices)}",
            f"cooldown_seconds={cooldown_seconds:.2f}",
            "PNG target: gaoni",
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

        for index, active_point in enumerate(active_points):
            if index in cooldown_blocked_indices:
                point_color = (0, 165, 255)
            elif index in inside_indices:
                point_color = (92, 255, 154)
            else:
                point_color = (0, 255, 255)
            cv2.circle(frame, active_point, 12, point_color, -1, cv2.LINE_AA)
            cv2.circle(frame, active_point, 20, point_color, 2, cv2.LINE_AA)
            cv2.putText(
                frame,
                f"P{index + 1}",
                (active_point[0] + 14, active_point[1] - 14),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                point_color,
                2,
                cv2.LINE_AA,
            )
