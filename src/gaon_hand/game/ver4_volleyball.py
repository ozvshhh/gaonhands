from __future__ import annotations

from dataclasses import dataclass
import logging
import math
from time import perf_counter

import cv2

from gaon_hand.analysis.hand_summary import summarize_hand
from gaon_hand.audio.sound_player import SoundPlayer
from gaon_hand.camera.webcam import WebcamStream
from gaon_hand.config.settings import load_ver4_volleyball_settings
from gaon_hand.models.hand import HandSummary
from gaon_hand.render.sprites import SpriteRenderer
from gaon_hand.tracking.hand_tracker import MediaPipeHandTracker
from gaon_hand.utils.fps import FPSCounter


LOGGER = logging.getLogger("gaon_hand.ver4_volleyball")
TOUCH_FAULT_LIMIT = 4


@dataclass
class BallState:
    x: float
    y: float
    radius: int
    vx: float
    vy: float


@dataclass(frozen=True)
class PlayerHandState:
    player: str
    label: str
    center: tuple[int, int]
    index_tip: tuple[int, int]
    vx: float
    vy: float
    speed: float


@dataclass
class FeedbackState:
    text: str
    center: tuple[int, int]
    color: tuple[int, int, int]
    frames_left: int


class PerfTracker:
    def __init__(self, log_interval_frames: int = 120) -> None:
        self.log_interval_frames = log_interval_frames
        self.frame_count = 0
        self.totals: dict[str, float] = {}

    def add(self, name: str, elapsed_seconds: float) -> None:
        self.totals[name] = self.totals.get(name, 0.0) + elapsed_seconds

    def tick_and_report(self) -> dict[str, float] | None:
        self.frame_count += 1
        if self.frame_count < self.log_interval_frames:
            return None

        averages = {
            name: elapsed / self.frame_count * 1000.0
            for name, elapsed in self.totals.items()
        }
        self.frame_count = 0
        self.totals.clear()
        return averages


class Ver4VolleyballGame:
    def __init__(self, camera_index: int = 0) -> None:
        self.settings = load_ver4_volleyball_settings()
        self.camera = WebcamStream(
            camera_index=camera_index,
            width=self.settings.camera.width,
            height=self.settings.camera.height,
            fps=self.settings.camera.fps,
        )
        self.tracker = MediaPipeHandTracker(
            max_num_hands=self.settings.max_num_hands,
            model_complexity=self.settings.tracking.model_complexity,
            min_detection_confidence=self.settings.tracking.min_detection_confidence,
            min_tracking_confidence=self.settings.tracking.min_tracking_confidence,
        )
        self.sound_player = SoundPlayer() if self.settings.enable_sound else None
        self.sprite_renderer = SpriteRenderer()
        self.fps_counter = FPSCounter()
        self.perf_tracker = PerfTracker()
        self.latest_perf_ms: dict[str, float] = {}
        self.window_name = self.settings.window_name
        self.show_hand_debug = self.settings.show_hand_debug and self.settings.show_debug_hud
        self.show_debug_hud = self.settings.show_debug_hud
        self.player_hands: dict[str, PlayerHandState] = {}
        self.previous_hand_centers: dict[str, tuple[int, int]] = {}
        self.previous_hand_velocities: dict[str, tuple[float, float]] = {}
        self.hand_collision_cooldowns: dict[str, int] = {}
        self.sound_cooldowns: dict[str, int] = {}
        self.last_hit_player: str | None = None
        self.last_hit_type: str | None = None
        self.consecutive_touch_player: str | None = None
        self.consecutive_touch_count = 0
        self.sprite_states = {"P1": "base", "P2": "base"}
        self.sprite_state_timers = {"P1": 0, "P2": 0}
        self.sprite_load_failed = False
        self.scores = {"P1": 0, "P2": 0}
        self.last_score_player: str | None = None
        self.ball_was_on_floor = False
        self.rally_state = "start_screen"
        self.reset_timer = 0
        self.next_server = "P1"
        self.winner: str | None = None
        self.start_button_rect: tuple[int, int, int, int] | None = None
        self.restart_button_rect: tuple[int, int, int, int] | None = None
        self.feedback: FeedbackState | None = None
        self.ball = BallState(
            x=float(self.settings.ball.start_x),
            y=float(self.settings.ball.start_y),
            radius=self.settings.ball.radius,
            vx=self.settings.ball.start_velocity_x,
            vy=self.settings.ball.start_velocity_y,
        )
        self._preload_hand_sprites()

    def run(self) -> None:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        )
        LOGGER.info(
            "ver4:start window=%s camera=%s tracking=%s court=%s ball=%s",
            self.window_name,
            self.settings.camera,
            self.settings.tracking,
            self.settings.court,
            self.ball,
        )

        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self._handle_mouse_event)

        with self.camera.open() as camera:
            LOGGER.info(
                "ver4:camera_opened requested=%sx%s@%s actual=%sx%s@%.1f",
                self.settings.camera.width or "--",
                self.settings.camera.height or "--",
                self.settings.camera.fps or "--",
                camera.actual_width or 0,
                camera.actual_height or 0,
                camera.actual_fps or 0.0,
            )
            while True:
                frame_start = perf_counter()
                step_start = frame_start
                frame = camera.read()
                self.perf_tracker.add("camera_read", perf_counter() - step_start)

                step_start = perf_counter()
                tracking_result = self.tracker.track(frame)
                self.perf_tracker.add("tracking", perf_counter() - step_start)

                step_start = perf_counter()
                hand_summaries = [
                    summarize_hand(frame, hand.landmarks, hand.label)
                    for hand in tracking_result.hands
                ]
                self.player_hands = self._classify_player_hands(hand_summaries)
                self.perf_tracker.add("hand_summary", perf_counter() - step_start)

                step_start = perf_counter()
                rendered_frame = frame.copy()
                self._update_ball(rendered_frame.shape[:2])
                self.perf_tracker.add("physics", perf_counter() - step_start)

                step_start = perf_counter()
                self._draw_court(rendered_frame)
                self._draw_scoreboard(rendered_frame)
                self._draw_player_hands(rendered_frame)
                self._draw_ball(rendered_frame)
                self._draw_rally_state(rendered_frame)
                self._draw_feedback(rendered_frame)
                self._draw_hud(rendered_frame, fps=self.fps_counter.tick())
                self._draw_start_screen(rendered_frame)
                self._draw_game_over(rendered_frame)
                self.perf_tracker.add("render", perf_counter() - step_start)

                step_start = perf_counter()
                cv2.imshow(self.window_name, rendered_frame)
                key = cv2.waitKey(1) & 0xFF
                self.perf_tracker.add("imshow_wait", perf_counter() - step_start)
                self.perf_tracker.add("frame_total", perf_counter() - frame_start)
                self._report_perf_if_ready()
                if key in (ord("q"), 27):
                    LOGGER.info("ver4:quit_requested")
                    break
                if key == ord("d"):
                    self.show_debug_hud = not self.show_debug_hud
                    self.show_hand_debug = self.show_debug_hud
                    LOGGER.info(
                        "ver4:debug_toggle hud=%s hand=%s",
                        self.show_debug_hud,
                        self.show_hand_debug,
                    )
                if key in (10, 13, 32) and self.rally_state == "start_screen":
                    self._start_game()

        cv2.destroyAllWindows()

    def _classify_player_hands(
        self,
        hand_summaries: list[HandSummary],
    ) -> dict[str, PlayerHandState]:
        player_hands: dict[str, PlayerHandState] = {}
        split_x = self.settings.player_split_x

        for summary in hand_summaries:
            player = "P1" if summary.center[0] < split_x else "P2"
            if player in player_hands:
                continue
            previous_center = self.previous_hand_centers.get(player)
            previous_velocity = self.previous_hand_velocities.get(player, (0.0, 0.0))
            raw_vx = 0.0
            raw_vy = 0.0
            if previous_center is not None:
                raw_vx = float(summary.center[0] - previous_center[0])
                raw_vy = float(summary.center[1] - previous_center[1])

            smoothing = self.settings.hand_velocity_smoothing
            vx = previous_velocity[0] * smoothing + raw_vx * (1.0 - smoothing)
            vy = previous_velocity[1] * smoothing + raw_vy * (1.0 - smoothing)
            speed = math.hypot(vx, vy)
            player_hands[player] = PlayerHandState(
                player=player,
                label=summary.label,
                center=summary.center,
                index_tip=summary.index_tip,
                vx=vx,
                vy=vy,
                speed=speed,
            )
            self.previous_hand_centers[player] = summary.center
            self.previous_hand_velocities[player] = (vx, vy)

        for player in ("P1", "P2"):
            if player not in player_hands:
                self.previous_hand_centers.pop(player, None)
                self.previous_hand_velocities.pop(player, None)

        return player_hands

    def _update_ball(self, frame_shape: tuple[int, int]) -> None:
        self._tick_sound_cooldowns()

        if self.rally_state == "start_screen":
            return

        if self.rally_state == "game_over":
            return

        if self.rally_state == "scored":
            self.reset_timer -= 1
            if self.reset_timer <= 0:
                self._reset_rally()
            return

        height, width = frame_shape
        court = self.settings.court
        ball_settings = self.settings.ball
        ball = self.ball

        left_wall = float(max(0, court.wall_padding))
        right_wall = float(min(width - 1, width - court.wall_padding))
        ceiling_y = float(max(0, court.ceiling_y))
        floor_y = float(min(height - 1, court.floor_y))

        ball.vy += ball_settings.gravity
        self._limit_ball_speed()

        previous_ball_position = (ball.x, ball.y)
        ball.x += ball.vx
        ball.y += ball.vy

        if ball.x - ball.radius <= left_wall:
            ball.x = left_wall + ball.radius
            ball.vx = abs(ball.vx) * ball_settings.wall_bounce
            self._play_sound("wall", cooldown_frames=8)
            self._reset_touch_streak_if_opponent_wall_touched("left")
        elif ball.x + ball.radius >= right_wall:
            ball.x = right_wall - ball.radius
            ball.vx = -abs(ball.vx) * ball_settings.wall_bounce
            self._play_sound("wall", cooldown_frames=8)
            self._reset_touch_streak_if_opponent_wall_touched("right")

        if ball.y - ball.radius <= ceiling_y:
            ball.y = ceiling_y + ball.radius
            ball.vy = abs(ball.vy) * ball_settings.ceiling_bounce
            self._play_sound("wall", cooldown_frames=8)
        elif ball.y + ball.radius >= floor_y:
            ball.y = floor_y - ball.radius
            ball.vy = -abs(ball.vy) * ball_settings.floor_bounce
            if not self.ball_was_on_floor:
                self._award_score_for_floor_contact()
            self.ball_was_on_floor = True
        else:
            self.ball_was_on_floor = False

        self._handle_net_collision(previous_ball_position=previous_ball_position)
        hand_collision_occurred = self._handle_hand_ball_collisions()
        if hand_collision_occurred and self.rally_state == "playing":
            self._handle_net_collision()
            LOGGER.info(
                "ver4:net_recheck_after_hand_collision ball=(%.1f, %.1f) ball_v=(%.1f, %.1f)",
                self.ball.x,
                self.ball.y,
                self.ball.vx,
                self.ball.vy,
            )
        self._limit_ball_speed()

    def _award_score_for_floor_contact(self) -> None:
        scored_player = "P2" if self.ball.x < self.settings.court.net_x else "P1"
        self._award_score(
            scored_player=scored_player,
            reason="floor_contact",
            feedback_text=f"{scored_player} SCORE",
            feedback_color=(80, 230, 255),
        )

    def _award_score(
        self,
        *,
        scored_player: str,
        reason: str,
        feedback_text: str,
        feedback_color: tuple[int, int, int],
        sound_name: str | None = None,
    ) -> None:
        self.scores[scored_player] += 1
        self.last_score_player = scored_player
        self.next_server = scored_player
        self.ball.vx = 0.0
        self.ball.vy = 0.0
        self.consecutive_touch_player = None
        self.consecutive_touch_count = 0
        winner = self._get_winner()
        if winner is None:
            self.rally_state = "scored"
            self.reset_timer = self.settings.rally_reset_delay_frames
        else:
            self.winner = winner
            self.rally_state = "game_over"
            self.reset_timer = 0
        self._play_sound(self._score_sound_name(sound_name))
        self._set_feedback(
            text=feedback_text,
            center=(int(round(self.ball.x)), int(round(self.ball.y)) - 90),
            color=feedback_color,
        )
        LOGGER.info(
            "ver4:score player=%s reason=%s scores=P1:%s P2:%s winner=%s ball=(%.1f, %.1f) reset_delay=%s",
            scored_player,
            reason,
            self.scores["P1"],
            self.scores["P2"],
            self.winner or "--",
            self.ball.x,
            self.ball.y,
            self.reset_timer,
        )

    def _get_winner(self) -> str | None:
        p1_score = self.scores["P1"]
        p2_score = self.scores["P2"]
        leading_score = max(p1_score, p2_score)
        score_gap = abs(p1_score - p2_score)
        if leading_score < self.settings.score_to_win:
            return None
        if score_gap < self.settings.score_win_margin:
            return None
        return "P1" if p1_score > p2_score else "P2"

    def _score_sound_name(self, requested_sound_name: str | None = None) -> str:
        if self.winner is not None:
            return "win"
        if requested_sound_name is not None:
            return requested_sound_name

        p1_score = self.scores["P1"]
        p2_score = self.scores["P2"]
        leading_score = max(p1_score, p2_score)
        score_gap = abs(p1_score - p2_score)
        pre_win_score = max(0, self.settings.score_to_win - 1)

        if p1_score == p2_score and leading_score >= pre_win_score:
            return "deuce"
        if leading_score >= pre_win_score and score_gap == 1:
            return "match_point"
        return "score"

    def _reset_game(self) -> None:
        self.scores = {"P1": 0, "P2": 0}
        self.last_score_player = None
        self.last_hit_player = None
        self.last_hit_type = None
        self.consecutive_touch_player = None
        self.consecutive_touch_count = 0
        self.previous_hand_centers.clear()
        self.previous_hand_velocities.clear()
        self.hand_collision_cooldowns.clear()
        self.sound_cooldowns.clear()
        self.ball_was_on_floor = False
        self.rally_state = "playing"
        self.reset_timer = 0
        self.next_server = "P1"
        self.winner = None
        self.feedback = None
        self.sprite_states = {"P1": "base", "P2": "base"}
        self.sprite_state_timers = {"P1": 0, "P2": 0}
        self.ball.x = float(self.settings.ball.start_x)
        self.ball.y = float(self.settings.ball.start_y)
        self.ball.vx = self.settings.ball.start_velocity_x
        self.ball.vy = self.settings.ball.start_velocity_y
        self._play_sound("restart")
        LOGGER.info("ver4:game_reset")

    def _start_game(self) -> None:
        self._reset_game()
        LOGGER.info("ver4:start_button_pressed")

    def _handle_mouse_event(self, event, x: int, y: int, flags, param) -> None:
        del flags, param
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        if self.rally_state == "start_screen" and self.start_button_rect is not None:
            button_x, button_y, button_w, button_h = self.start_button_rect
            if button_x <= x <= button_x + button_w and button_y <= y <= button_y + button_h:
                self._start_game()
            return
        if self.rally_state != "game_over" or self.restart_button_rect is None:
            return

        button_x, button_y, button_w, button_h = self.restart_button_rect
        if button_x <= x <= button_x + button_w and button_y <= y <= button_y + button_h:
            self._reset_game()

    def _report_perf_if_ready(self) -> None:
        averages = self.perf_tracker.tick_and_report()
        if averages is None:
            return

        self.latest_perf_ms = averages
        LOGGER.info(
            "ver4:perf avg_ms camera=%.2f tracking=%.2f summary=%.2f physics=%.2f render=%.2f imshow=%.2f total=%.2f",
            averages.get("camera_read", 0.0),
            averages.get("tracking", 0.0),
            averages.get("hand_summary", 0.0),
            averages.get("physics", 0.0),
            averages.get("render", 0.0),
            averages.get("imshow_wait", 0.0),
            averages.get("frame_total", 0.0),
        )

    def _reset_rally(self) -> None:
        serve_direction = 1.0 if self.next_server == "P1" else -1.0
        self.ball.x = float(self.settings.ball.start_x)
        self.ball.y = float(self.settings.ball.start_y)
        self.ball.vx = abs(self.settings.ball.start_velocity_x) * serve_direction
        self.ball.vy = self.settings.ball.start_velocity_y
        self.ball_was_on_floor = False
        self.hand_collision_cooldowns.clear()
        self.sound_cooldowns.clear()
        self.consecutive_touch_player = None
        self.consecutive_touch_count = 0
        self.rally_state = "playing"
        LOGGER.info(
            "ver4:rally_reset server=%s ball=(%.1f, %.1f) ball_v=(%.1f, %.1f)",
            self.next_server,
            self.ball.x,
            self.ball.y,
            self.ball.vx,
            self.ball.vy,
        )

    def _limit_ball_speed(self) -> None:
        max_speed = self.settings.ball.max_speed
        speed = math.hypot(self.ball.vx, self.ball.vy)
        if speed <= max_speed or speed <= 0:
            return

        scale = max_speed / speed
        self.ball.vx *= scale
        self.ball.vy *= scale

    def _handle_net_collision(self, previous_ball_position: tuple[float, float] | None = None) -> bool:
        court = self.settings.court
        ball = self.ball
        ball_settings = self.settings.ball

        net_half_width = max(1.0, court.net_width / 2)
        net_left = float(court.net_x) - net_half_width
        net_right = float(court.net_x) + net_half_width
        net_top = float(court.net_top_y)
        net_bottom = float(court.floor_y)

        if previous_ball_position is not None and self._handle_swept_net_collision(
            previous_ball_position=previous_ball_position,
            net_left=net_left,
            net_right=net_right,
            net_top=net_top,
            net_bottom=net_bottom,
        ):
            self._play_sound("net", cooldown_frames=8)
            return True

        nearest_x = min(max(ball.x, net_left), net_right)
        nearest_y = min(max(ball.y, net_top), net_bottom)
        dx = ball.x - nearest_x
        dy = ball.y - nearest_y
        distance_sq = dx * dx + dy * dy
        radius_sq = float(ball.radius * ball.radius)
        if distance_sq > radius_sq:
            return False

        overlap_x = min(abs((ball.x + ball.radius) - net_left), abs(net_right - (ball.x - ball.radius)))
        overlap_y = min(abs((ball.y + ball.radius) - net_top), abs(net_bottom - (ball.y - ball.radius)))

        if ball.y < net_top and overlap_y <= overlap_x:
            ball.y = net_top - ball.radius
            ball.vy = -abs(ball.vy) * ball_settings.ceiling_bounce
            self._play_sound("net", cooldown_frames=8)
            return True

        if ball.x < court.net_x:
            ball.x = net_left - ball.radius
            ball.vx = -abs(ball.vx) * ball_settings.wall_bounce
        else:
            ball.x = net_right + ball.radius
            ball.vx = abs(ball.vx) * ball_settings.wall_bounce
        self._play_sound("net", cooldown_frames=8)
        return True

    def _handle_swept_net_collision(
        self,
        *,
        previous_ball_position: tuple[float, float],
        net_left: float,
        net_right: float,
        net_top: float,
        net_bottom: float,
    ) -> bool:
        ball = self.ball
        ball_settings = self.settings.ball
        previous_x, previous_y = previous_ball_position
        current_x = ball.x
        current_y = ball.y
        dx = current_x - previous_x
        dy = current_y - previous_y
        radius = float(ball.radius)

        if abs(dx) <= 0.001:
            return False

        moving_right = dx > 0.0
        if moving_right:
            previous_edge = previous_x + radius
            current_edge = current_x + radius
            collision_x = net_left
            crossed_net_face = previous_edge <= collision_x <= current_edge
        else:
            previous_edge = previous_x - radius
            current_edge = current_x - radius
            collision_x = net_right
            crossed_net_face = current_edge <= collision_x <= previous_edge

        if not crossed_net_face:
            return False

        travel = current_edge - previous_edge
        if abs(travel) <= 0.001:
            return False

        collision_ratio = (collision_x - previous_edge) / travel
        if collision_ratio < 0.0 or collision_ratio > 1.0:
            return False

        collision_center_y = previous_y + dy * collision_ratio
        if collision_center_y + radius < net_top or collision_center_y - radius > net_bottom:
            return False

        if collision_center_y < net_top:
            ball.y = net_top - radius
            ball.vy = -abs(ball.vy) * ball_settings.ceiling_bounce
            LOGGER.info(
                "ver4:net_swept_collision face=top prev=(%.1f, %.1f) curr=(%.1f, %.1f) corrected=(%.1f, %.1f)",
                previous_x,
                previous_y,
                current_x,
                current_y,
                ball.x,
                ball.y,
            )
            return True

        if moving_right:
            ball.x = net_left - radius
            ball.vx = -abs(ball.vx) * ball_settings.wall_bounce
            face = "left"
        else:
            ball.x = net_right + radius
            ball.vx = abs(ball.vx) * ball_settings.wall_bounce
            face = "right"
        ball.y = collision_center_y
        LOGGER.info(
            "ver4:net_swept_collision face=%s prev=(%.1f, %.1f) curr=(%.1f, %.1f) corrected=(%.1f, %.1f)",
            face,
            previous_x,
            previous_y,
            current_x,
            current_y,
            ball.x,
            ball.y,
        )
        return True

    def _handle_hand_ball_collisions(self) -> bool:
        for player in list(self.hand_collision_cooldowns):
            self.hand_collision_cooldowns[player] -= 1
            if self.hand_collision_cooldowns[player] <= 0:
                self.hand_collision_cooldowns.pop(player, None)

        ball = self.ball
        hand_radius = float(self.settings.hand_hit_radius)
        collision_distance = float(ball.radius) + hand_radius

        for player, hand in self.player_hands.items():
            if player in self.hand_collision_cooldowns:
                continue

            dx = ball.x - float(hand.center[0])
            dy = ball.y - float(hand.center[1])
            distance = math.hypot(dx, dy)
            if distance > collision_distance:
                continue

            if distance <= 0.001:
                normal_x = 0.0
                normal_y = -1.0
            else:
                normal_x = dx / distance
                normal_y = dy / distance

            relative_vx = ball.vx - hand.vx
            relative_vy = ball.vy - hand.vy
            approach_speed = relative_vx * normal_x + relative_vy * normal_y
            if approach_speed > 0 and hand.speed < self.settings.min_valid_hand_speed:
                continue

            ball.x = float(hand.center[0]) + normal_x * (collision_distance + 1.0)
            ball.y = float(hand.center[1]) + normal_y * (collision_distance + 1.0)

            if self._is_toss(hand):
                hit_type = "toss"
                ball.vx = hand.vx * self.settings.toss_horizontal_influence
                ball.vy = -max(
                    self.settings.toss_vertical_boost,
                    abs(hand.vy) * self.settings.hand_collision_influence,
                )
            elif self._is_strike(hand):
                hit_type = "strike"
                attack_direction = 1.0 if player == "P1" else -1.0
                ball.vx = attack_direction * max(
                    self.settings.strike_horizontal_speed,
                    abs(hand.vx) * self.settings.hand_collision_influence,
                )
                ball.vy = hand.vy * self.settings.strike_vertical_influence
            else:
                hit_type = "hit"
                impulse = max(abs(approach_speed), self.settings.hand_collision_min_impulse)
                ball.vx = normal_x * impulse + hand.vx * self.settings.hand_collision_influence
                ball.vy = normal_y * impulse + hand.vy * self.settings.hand_collision_influence

            self.last_hit_player = player
            self.last_hit_type = hit_type
            self._set_player_sprite_state(player, hit_type)
            self.hand_collision_cooldowns[player] = self.settings.hand_collision_cooldown_frames
            touch_fault = self._register_player_touch(player)
            if touch_fault:
                return True
            self._play_sound(hit_type)
            self._set_hit_feedback(hit_type, ball)
            LOGGER.info(
                "ver4:hand_ball_collision type=%s player=%s hand_center=%s hand_v=(%.1f, %.1f) "
                "ball=(%.1f, %.1f) ball_v=(%.1f, %.1f) touch_streak=%s",
                hit_type,
                player,
                hand.center,
                hand.vx,
                hand.vy,
                ball.x,
                ball.y,
                ball.vx,
                ball.vy,
                self.consecutive_touch_count,
            )
            return True

        return False

    def _register_player_touch(self, player: str) -> bool:
        if self.consecutive_touch_player == player:
            self.consecutive_touch_count += 1
        else:
            self.consecutive_touch_player = player
            self.consecutive_touch_count = 1

        LOGGER.info(
            "ver4:touch_streak player=%s count=%s",
            self.consecutive_touch_player,
            self.consecutive_touch_count,
        )

        if self.consecutive_touch_count < TOUCH_FAULT_LIMIT:
            return False

        scored_player = self._opponent_of(player)
        self._award_score(
            scored_player=scored_player,
            reason=f"{player}_{TOUCH_FAULT_LIMIT}_consecutive_touches",
            feedback_text=f"{TOUCH_FAULT_LIMIT} TOUCH FAULT",
            feedback_color=(60, 80, 255),
            sound_name="fault",
        )
        return True

    def _opponent_of(self, player: str) -> str:
        return "P2" if player == "P1" else "P1"

    def _reset_touch_streak_if_opponent_wall_touched(self, wall_side: str) -> None:
        if self.consecutive_touch_player is None:
            return

        opponent_wall_by_player = {
            "P1": "right",
            "P2": "left",
        }
        if opponent_wall_by_player.get(self.consecutive_touch_player) != wall_side:
            return

        LOGGER.info(
            "ver4:touch_streak_reset reason=opponent_wall player=%s count=%s wall=%s",
            self.consecutive_touch_player,
            self.consecutive_touch_count,
            wall_side,
        )
        self.consecutive_touch_player = None
        self.consecutive_touch_count = 0

    def _is_toss(self, hand: PlayerHandState) -> bool:
        return (
            hand.vy <= -self.settings.toss_min_upward_speed
            and hand.speed <= self.settings.toss_max_speed
        )

    def _is_strike(self, hand: PlayerHandState) -> bool:
        return (
            hand.speed >= self.settings.strike_min_speed
            and abs(hand.vx) >= self.settings.strike_min_horizontal_speed
        )

    def _preload_hand_sprites(self) -> None:
        sprite_settings = self.settings.hand_sprite
        if not sprite_settings.enabled:
            return

        for state_name, sprite_path in self._hand_sprite_paths().items():
            try:
                self.sprite_renderer.load_rgba(
                    sprite_path,
                    transparent_background=sprite_settings.transparent_background,
                    background_threshold=sprite_settings.background_threshold,
                )
                if sprite_settings.mirror_p1 or sprite_settings.mirror_p2:
                    self.sprite_renderer.load_rgba(
                        sprite_path,
                        mirror=True,
                        transparent_background=sprite_settings.transparent_background,
                        background_threshold=sprite_settings.background_threshold,
                    )
            except FileNotFoundError as error:
                self.sprite_load_failed = True
                LOGGER.warning("ver4:hand_sprite_load_failed state=%s error=%s", state_name, error)
        if not self.sprite_load_failed:
            LOGGER.info(
                "ver4:hand_sprites_loaded base=%s toss=%s hit=%s strike=%s",
                sprite_settings.base_image_path,
                sprite_settings.toss_image_path,
                sprite_settings.hit_image_path,
                sprite_settings.strike_image_path,
            )

    def _hand_sprite_paths(self) -> dict[str, str]:
        sprite_settings = self.settings.hand_sprite
        return {
            "base": sprite_settings.base_image_path,
            "toss": sprite_settings.toss_image_path,
            "hit": sprite_settings.hit_image_path,
            "strike": sprite_settings.strike_image_path,
        }

    def _set_player_sprite_state(self, player: str, state: str) -> None:
        if state not in self._hand_sprite_paths():
            state = "base"
        self.sprite_states[player] = state
        self.sprite_state_timers[player] = self.settings.hand_sprite.feedback_frames

    def _update_sprite_state_timers(self) -> None:
        for player in ("P1", "P2"):
            if self.sprite_state_timers[player] <= 0:
                self.sprite_states[player] = "base"
                continue
            self.sprite_state_timers[player] -= 1
            if self.sprite_state_timers[player] <= 0:
                self.sprite_states[player] = "base"

    def _sprite_state_for_hand(self, player: str, hand: PlayerHandState) -> str:
        if self.sprite_state_timers[player] > 0:
            return self.sprite_states[player]
        if self._is_strike(hand):
            return "strike"
        if self._is_toss(hand):
            return "toss"
        return "base"

    def _tick_sound_cooldowns(self) -> None:
        sound_cooldowns = getattr(self, "sound_cooldowns", None)
        if sound_cooldowns is None:
            return
        for sound_name in list(sound_cooldowns):
            sound_cooldowns[sound_name] -= 1
            if sound_cooldowns[sound_name] <= 0:
                sound_cooldowns.pop(sound_name, None)

    def _play_sound(self, sound_name: str, *, cooldown_frames: int = 0) -> None:
        sound_cooldowns = getattr(self, "sound_cooldowns", None)
        if sound_cooldowns is not None and sound_cooldowns.get(sound_name, 0) > 0:
            return

        sound_player = getattr(self, "sound_player", None)
        if sound_player is None:
            return
        sound_player.play(sound_name)
        if cooldown_frames > 0 and sound_cooldowns is not None:
            sound_cooldowns[sound_name] = cooldown_frames

    def _set_hit_feedback(self, hit_type: str, ball: BallState) -> None:
        feedback_styles = {
            "hit": ("HIT", (236, 244, 255)),
            "toss": ("TOSS", (80, 255, 120)),
            "strike": ("STRIKE", (60, 80, 255)),
        }
        text, color = feedback_styles[hit_type]
        self._set_feedback(
            text=text,
            center=(int(round(ball.x)), int(round(ball.y)) - ball.radius - 18),
            color=color,
        )

    def _set_feedback(
        self,
        *,
        text: str,
        center: tuple[int, int],
        color: tuple[int, int, int],
    ) -> None:
        self.feedback = FeedbackState(
            text=text,
            center=center,
            color=color,
            frames_left=self.settings.feedback_frames,
        )

    def _draw_court(self, frame) -> None:
        height, width = frame.shape[:2]
        court = self.settings.court
        left_wall = max(0, court.wall_padding)
        right_wall = min(width - 1, width - court.wall_padding)
        floor_y = min(height - 1, court.floor_y)
        ceiling_y = max(0, court.ceiling_y)
        net_x = min(max(court.net_x, left_wall), right_wall)
        net_half_width = max(1, court.net_width // 2)
        net_top_y = min(max(court.net_top_y, ceiling_y), floor_y)

        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (left_wall, ceiling_y),
            (net_x - net_half_width, floor_y),
            (255, 160, 80),
            -1,
        )
        cv2.rectangle(
            overlay,
            (net_x + net_half_width, ceiling_y),
            (right_wall, floor_y),
            (80, 180, 255),
            -1,
        )
        cv2.addWeighted(overlay, 0.12, frame, 0.88, 0, dst=frame)

        line_color = (236, 244, 255)
        cv2.rectangle(frame, (left_wall, ceiling_y), (right_wall, floor_y), line_color, 2)
        cv2.line(frame, (left_wall, floor_y), (right_wall, floor_y), (80, 230, 255), 4)
        cv2.rectangle(
            frame,
            (net_x - net_half_width, net_top_y),
            (net_x + net_half_width, floor_y),
            (245, 245, 245),
            -1,
        )
        cv2.line(frame, (net_x, ceiling_y), (net_x, floor_y), (180, 180, 180), 1)

        cv2.putText(
            frame,
            "P1",
            (left_wall + 18, ceiling_y + 44),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (255, 210, 120),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "P2",
            (right_wall - 72, ceiling_y + 44),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (120, 220, 255),
            2,
            cv2.LINE_AA,
        )

    def _draw_ball(self, frame) -> None:
        ball_x = int(round(self.ball.x))
        ball_y = int(round(self.ball.y))
        cv2.circle(
            frame,
            (ball_x, ball_y),
            self.ball.radius,
            self.settings.ball.color,
            -1,
            cv2.LINE_AA,
        )
        cv2.circle(frame, (ball_x, ball_y), self.ball.radius, (255, 255, 255), 3, cv2.LINE_AA)
        cv2.circle(
            frame,
            (ball_x - self.ball.radius // 3, ball_y - self.ball.radius // 3),
            max(4, self.ball.radius // 5),
            (255, 255, 255),
            -1,
            cv2.LINE_AA,
        )

    def _draw_player_hands(self, frame) -> None:
        self._update_sprite_state_timers()
        colors = {
            "P1": (255, 210, 80),
            "P2": (80, 220, 255),
        }
        radius = self.settings.hand_hit_radius
        for player, hand in self.player_hands.items():
            color = colors[player]
            sprite_state = self._sprite_state_for_hand(player, hand)
            self._draw_hand_sprite(frame, player, hand, sprite_state)
            if hand.speed >= self.settings.strike_min_speed:
                speed_color = (60, 80, 255)
            elif hand.speed >= self.settings.min_valid_hand_speed:
                speed_color = (80, 255, 120)
            else:
                speed_color = color
            if self.settings.hand_sprite.show_collision_circle or self.show_hand_debug:
                cv2.circle(frame, hand.center, radius, color, 2, cv2.LINE_AA)
            if self.show_hand_debug:
                cv2.circle(frame, hand.center, 10, speed_color, -1, cv2.LINE_AA)
            if not self.show_hand_debug:
                continue

            end_point = (
                int(round(hand.center[0] + hand.vx * 4.0)),
                int(round(hand.center[1] + hand.vy * 4.0)),
            )
            cv2.circle(frame, hand.index_tip, 8, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.line(frame, hand.center, hand.index_tip, color, 2, cv2.LINE_AA)
            cv2.arrowedLine(frame, hand.center, end_point, speed_color, 3, cv2.LINE_AA, tipLength=0.25)
            cv2.putText(
                frame,
                f"{player} {hand.label} v={hand.speed:.1f} sprite={sprite_state}",
                (hand.center[0] + 14, hand.center[1] - 14),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2,
                cv2.LINE_AA,
            )

    def _draw_hand_sprite(
        self,
        frame,
        player: str,
        hand: PlayerHandState,
        sprite_state: str,
    ) -> None:
        sprite_settings = self.settings.hand_sprite
        if not sprite_settings.enabled or self.sprite_load_failed:
            return

        sprite_paths = self._hand_sprite_paths()
        sprite_path = sprite_paths.get(sprite_state, sprite_paths["base"])
        mirror = (
            (player == "P1" and sprite_settings.mirror_p1)
            or (player == "P2" and sprite_settings.mirror_p2)
        )
        center_x = hand.center[0] + sprite_settings.offset_x
        center_y = hand.center[1] + sprite_settings.offset_y
        x = int(round(center_x - sprite_settings.width / 2))
        y = int(round(center_y - sprite_settings.height / 2))

        try:
            self.sprite_renderer.draw_sprite(
                frame,
                sprite_path,
                (x, y, sprite_settings.width, sprite_settings.height),
                mirror=mirror,
                transparent_background=sprite_settings.transparent_background,
                background_threshold=sprite_settings.background_threshold,
            )
        except FileNotFoundError as error:
            self.sprite_load_failed = True
            LOGGER.warning(
                "ver4:hand_sprite_draw_failed player=%s state=%s error=%s",
                player,
                sprite_state,
                error,
            )

    def _draw_scoreboard(self, frame) -> None:
        height, width = frame.shape[:2]
        del height
        board_width = 360
        board_height = 74
        x1 = width // 2 - board_width // 2
        y1 = 18
        x2 = x1 + board_width
        y2 = y1 + board_height
        cv2.rectangle(frame, (x1, y1), (x2, y2), (12, 18, 28), -1)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (236, 244, 255), 2)
        cv2.line(frame, (width // 2, y1), (width // 2, y2), (236, 244, 255), 1)

        cv2.putText(
            frame,
            f"P1 {self.scores['P1']}",
            (x1 + 34, y1 + 48),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.15,
            (255, 210, 80),
            3,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            f"P2 {self.scores['P2']}",
            (width // 2 + 34, y1 + 48),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.15,
            (80, 220, 255),
            3,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "D debug  Q quit",
            (x1 + 104, y2 + 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.62,
            (236, 244, 255),
            1,
            cv2.LINE_AA,
        )

    def _draw_rally_state(self, frame) -> None:
        if self.rally_state != "scored":
            return

        height, width = frame.shape[:2]
        del height
        message = f"{self.last_score_player or '--'} SCORE"
        sub_message = f"Next serve: {self.next_server}"
        cv2.rectangle(frame, (width // 2 - 240, 112), (width // 2 + 240, 204), (10, 16, 24), -1)
        cv2.rectangle(frame, (width // 2 - 240, 112), (width // 2 + 240, 204), (80, 230, 255), 2)
        cv2.putText(
            frame,
            message,
            (width // 2 - 170, 152),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.1,
            (80, 230, 255),
            3,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            sub_message,
            (width // 2 - 132, 188),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.72,
            (236, 244, 255),
            2,
            cv2.LINE_AA,
        )

    def _draw_start_screen(self, frame) -> None:
        if self.rally_state != "start_screen":
            self.start_button_rect = None
            return

        height, width = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, height), (8, 12, 20), -1)
        cv2.addWeighted(overlay, 0.66, frame, 0.34, 0, dst=frame)

        panel_width = min(720, width - 96)
        panel_height = 360
        panel_x1 = width // 2 - panel_width // 2
        panel_y1 = height // 2 - panel_height // 2
        panel_x2 = panel_x1 + panel_width
        panel_y2 = panel_y1 + panel_height
        accent_color = (80, 230, 255)

        cv2.rectangle(frame, (panel_x1, panel_y1), (panel_x2, panel_y2), (14, 20, 32), -1)
        cv2.rectangle(frame, (panel_x1, panel_y1), (panel_x2, panel_y2), accent_color, 4)

        title = "GAON VOLLEYBALL"
        cv2.putText(
            frame,
            title,
            (panel_x1 + 106, panel_y1 + 88),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.35,
            accent_color,
            4,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "Move hands to hit the ball. First to 5, win by 2.",
            (panel_x1 + 96, panel_y1 + 146),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.68,
            (236, 244, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "P1: left side    P2: right side",
            (panel_x1 + 178, panel_y1 + 186),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.68,
            (200, 210, 226),
            2,
            cv2.LINE_AA,
        )

        button_w = 260
        button_h = 76
        button_x = width // 2 - button_w // 2
        button_y = panel_y1 + 230
        self.start_button_rect = (button_x, button_y, button_w, button_h)
        cv2.rectangle(frame, (button_x, button_y), (button_x + button_w, button_y + button_h), accent_color, -1)
        cv2.rectangle(
            frame,
            (button_x, button_y),
            (button_x + button_w, button_y + button_h),
            (255, 255, 255),
            2,
        )
        cv2.putText(
            frame,
            "START",
            (button_x + 66, button_y + 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.15,
            (10, 16, 24),
            4,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "Click START or press Enter / Space. Q / ESC to quit.",
            (width // 2 - 268, panel_y2 + 46),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.64,
            (236, 244, 255),
            2,
            cv2.LINE_AA,
        )

    def _draw_game_over(self, frame) -> None:
        if self.rally_state != "game_over":
            self.restart_button_rect = None
            return

        height, width = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, height), (8, 12, 20), -1)
        cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, dst=frame)

        panel_width = 720
        panel_height = 360
        panel_x1 = width // 2 - panel_width // 2
        panel_y1 = height // 2 - panel_height // 2
        panel_x2 = panel_x1 + panel_width
        panel_y2 = panel_y1 + panel_height

        winner = self.winner or self._get_winner() or "--"
        winner_color = (255, 210, 80) if winner == "P1" else (80, 220, 255)

        cv2.rectangle(frame, (panel_x1, panel_y1), (panel_x2, panel_y2), (14, 20, 32), -1)
        cv2.rectangle(frame, (panel_x1, panel_y1), (panel_x2, panel_y2), winner_color, 4)
        cv2.putText(
            frame,
            f"{winner} WINS",
            (panel_x1 + 186, panel_y1 + 94),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.8,
            winner_color,
            5,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            f"FINAL SCORE  P1 {self.scores['P1']} : {self.scores['P2']} P2",
            (panel_x1 + 116, panel_y1 + 158),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.95,
            (236, 244, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            f"First to {self.settings.score_to_win}, win by {self.settings.score_win_margin}",
            (panel_x1 + 184, panel_y1 + 204),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.72,
            (200, 210, 226),
            2,
            cv2.LINE_AA,
        )

        button_w = 260
        button_h = 72
        button_x = width // 2 - button_w // 2
        button_y = panel_y1 + 240
        self.restart_button_rect = (button_x, button_y, button_w, button_h)
        cv2.rectangle(frame, (button_x, button_y), (button_x + button_w, button_y + button_h), winner_color, -1)
        cv2.rectangle(
            frame,
            (button_x, button_y),
            (button_x + button_w, button_y + button_h),
            (255, 255, 255),
            2,
        )
        cv2.putText(
            frame,
            "RESTART",
            (button_x + 46, button_y + 47),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (10, 16, 24),
            3,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "Q / ESC to quit",
            (width // 2 - 112, panel_y2 + 46),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (236, 244, 255),
            2,
            cv2.LINE_AA,
        )

    def _draw_feedback(self, frame) -> None:
        if self.feedback is None:
            return

        feedback = self.feedback
        progress = feedback.frames_left / max(1, self.settings.feedback_frames)
        scale = 0.8 + (1.0 - progress) * 0.45
        thickness = 2 if feedback.text != "STRIKE" else 3
        x, y = feedback.center
        cv2.putText(
            frame,
            feedback.text,
            (x - 58, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            scale,
            feedback.color,
            thickness,
            cv2.LINE_AA,
        )
        feedback.frames_left -= 1
        if feedback.frames_left <= 0:
            self.feedback = None

    def _draw_hud(self, frame, fps: float) -> None:
        if not self.show_debug_hud:
            return

        cv2.rectangle(frame, (16, 16), (760, 450), (16, 20, 28), -1)
        cv2.rectangle(frame, (16, 16), (760, 450), (72, 88, 112), 1)
        p1_speed = self.player_hands["P1"].speed if "P1" in self.player_hands else 0.0
        p2_speed = self.player_hands["P2"].speed if "P2" in self.player_hands else 0.0
        lines = [
            "ver4 volleyball Phase 15",
            f"FPS {fps:.1f}",
            f"state={self.rally_state} reset={max(0, self.reset_timer)} server={self.next_server}",
            f"score P1={self.scores['P1']} P2={self.scores['P2']} to_win={self.settings.score_to_win} by={self.settings.score_win_margin}",
            f"ball=({self.ball.x:.0f}, {self.ball.y:.0f}) v=({self.ball.vx:.1f}, {self.ball.vy:.1f})",
            f"hands P1={'ON' if 'P1' in self.player_hands else '--'} P2={'ON' if 'P2' in self.player_hands else '--'}",
            f"hand_speed P1={p1_speed:.1f} P2={p2_speed:.1f}",
            f"toss up>={self.settings.toss_min_upward_speed:.1f} max={self.settings.toss_max_speed:.1f}",
            f"strike speed>={self.settings.strike_min_speed:.1f} x>={self.settings.strike_min_horizontal_speed:.1f}",
            f"last_hit={self.last_hit_player or '--'} type={self.last_hit_type or '--'}",
            f"touch_streak={self.consecutive_touch_player or '--'}:{self.consecutive_touch_count}",
            f"sprite P1={self.sprite_states['P1']} P2={self.sprite_states['P2']}",
            f"last_score={self.last_score_player or '--'}",
            (
                "perf ms "
                f"cam={self.latest_perf_ms.get('camera_read', 0.0):.1f} "
                f"trk={self.latest_perf_ms.get('tracking', 0.0):.1f} "
                f"rnd={self.latest_perf_ms.get('render', 0.0):.1f} "
                f"tot={self.latest_perf_ms.get('frame_total', 0.0):.1f}"
            ),
            "Q / ESC to quit",
        ]
        y = 42
        for line in lines:
            cv2.putText(
                frame,
                line,
                (30, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.68,
                (232, 238, 246),
                1,
                cv2.LINE_AA,
            )
            y += 25
