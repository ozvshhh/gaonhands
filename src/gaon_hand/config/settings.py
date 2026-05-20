from __future__ import annotations

from dataclasses import dataclass
import json

from gaon_hand.utils.paths import (
    cube_game_settings_path,
    images_dir,
    rectangle_game_settings_path,
    ver2_2d_settings_path,
    ver3_gatcha_settings_path,
    ver4_volleyball_settings_path,
)


@dataclass(frozen=True)
class RectangleTargetSettings:
    x: int
    y: int
    width: int
    height: int

    @property
    def rect(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.width, self.height)


@dataclass(frozen=True)
class RectangleGameSettings:
    max_num_hands: int
    cooldown_seconds: float
    target: RectangleTargetSettings
    show_hand_summaries: bool


@dataclass(frozen=True)
class Ver2GameSettings:
    max_num_hands: int
    cooldown_seconds: float
    target: RectangleTargetSettings
    show_hand_summaries: bool
    window_name: str
    target_image_path: str


@dataclass(frozen=True)
class Ver3GatchaSettings:
    window_name: str
    max_num_hands: int
    show_tracking: bool
    pinch_too_close_threshold: float
    pinch_start_threshold: float
    pinch_release_threshold: float
    grab_min_pinch_frames: int
    hand_missing_drop_frames: int
    target_image_path: str
    target: RectangleTargetSettings
    floor_y: int
    fall_speed: int
    success_zone: RectangleTargetSettings
    stable_frames_required: int
    stable_movement_threshold: int


@dataclass(frozen=True)
class Ver4CourtSettings:
    floor_y: int
    ceiling_y: int
    net_x: int
    net_top_y: int
    net_width: int
    wall_padding: int


@dataclass(frozen=True)
class Ver4BallSettings:
    radius: int
    start_x: int
    start_y: int
    start_velocity_x: float
    start_velocity_y: float
    gravity: float
    wall_bounce: float
    ceiling_bounce: float
    floor_bounce: float
    max_speed: float
    color_b: int
    color_g: int
    color_r: int

    @property
    def color(self) -> tuple[int, int, int]:
        return (self.color_b, self.color_g, self.color_r)


@dataclass(frozen=True)
class Ver4HandSpriteSettings:
    enabled: bool
    show_collision_circle: bool
    transparent_background: bool
    background_threshold: int
    base_image_path: str
    toss_image_path: str
    hit_image_path: str
    strike_image_path: str
    width: int
    height: int
    offset_x: int
    offset_y: int
    mirror_p1: bool
    mirror_p2: bool
    feedback_frames: int


@dataclass(frozen=True)
class Ver4CameraSettings:
    width: int | None
    height: int | None
    fps: int | None


@dataclass(frozen=True)
class Ver4TrackingSettings:
    model_complexity: int
    min_detection_confidence: float
    min_tracking_confidence: float


@dataclass(frozen=True)
class Ver4VolleyballSettings:
    window_name: str
    max_num_hands: int
    show_hand_debug: bool
    show_debug_hud: bool
    enable_sound: bool
    feedback_frames: int
    player_split_x: int
    hand_hit_radius: int
    hand_velocity_smoothing: float
    min_valid_hand_speed: float
    hand_collision_influence: float
    hand_collision_min_impulse: float
    hand_collision_cooldown_frames: int
    toss_min_upward_speed: float
    toss_max_speed: float
    toss_vertical_boost: float
    toss_horizontal_influence: float
    strike_min_speed: float
    strike_min_horizontal_speed: float
    strike_horizontal_speed: float
    strike_vertical_influence: float
    score_to_win: int
    score_win_margin: int
    rally_reset_delay_frames: int
    camera: Ver4CameraSettings
    tracking: Ver4TrackingSettings
    hand_sprite: Ver4HandSpriteSettings
    court: Ver4CourtSettings
    ball: Ver4BallSettings


@dataclass(frozen=True)
class CubeTargetSettings:
    x: float
    y: float
    z: float
    scale_x: float
    scale_y: float
    scale_z: float


@dataclass(frozen=True)
class HandMapping3DSettings:
    x_range: float
    y_range: float
    z_scale: float
    z_offset: float
    smoothing: float


@dataclass(frozen=True)
class CubeGame3DSettings:
    max_num_hands: int
    cooldown_seconds: float
    target: CubeTargetSettings
    hand_mapping: HandMapping3DSettings


def load_rectangle_game_settings() -> RectangleGameSettings:
    path = rectangle_game_settings_path()
    data = json.loads(path.read_text(encoding="utf-8"))

    target = data["target"]
    return RectangleGameSettings(
        max_num_hands=int(data.get("max_num_hands", 6)),
        cooldown_seconds=float(data.get("cooldown_seconds", 0.6)),
        target=RectangleTargetSettings(
            x=int(target["x"]),
            y=int(target["y"]),
            width=int(target["width"]),
            height=int(target["height"]),
        ),
        show_hand_summaries=bool(data.get("show_hand_summaries", True)),
    )


def load_cube_game_settings() -> CubeGame3DSettings:
    path = cube_game_settings_path()
    data = json.loads(path.read_text(encoding="utf-8"))

    target = data["target"]
    hand_mapping = data["hand_mapping"]
    return CubeGame3DSettings(
        max_num_hands=int(data.get("max_num_hands", 2)),
        cooldown_seconds=float(data.get("cooldown_seconds", 0.5)),
        target=CubeTargetSettings(
            x=float(target["x"]),
            y=float(target["y"]),
            z=float(target["z"]),
            scale_x=float(target["scale_x"]),
            scale_y=float(target["scale_y"]),
            scale_z=float(target["scale_z"]),
        ),
        hand_mapping=HandMapping3DSettings(
            x_range=float(hand_mapping.get("x_range", 4.5)),
            y_range=float(hand_mapping.get("y_range", 3.0)),
            z_scale=float(hand_mapping.get("z_scale", 8.0)),
            z_offset=float(hand_mapping.get("z_offset", 1.0)),
            smoothing=float(hand_mapping.get("smoothing", 0.35)),
        ),
    )


def load_ver2_2d_settings() -> Ver2GameSettings:
    path = ver2_2d_settings_path()
    data = json.loads(path.read_text(encoding="utf-8"))

    target = data["target"]
    return Ver2GameSettings(
        max_num_hands=int(data.get("max_num_hands", 2)),
        cooldown_seconds=float(data.get("cooldown_seconds", 0.5)),
        target=RectangleTargetSettings(
            x=int(target["x"]),
            y=int(target["y"]),
            width=int(target["width"]),
            height=int(target["height"]),
        ),
        show_hand_summaries=bool(data.get("show_hand_summaries", False)),
        window_name=str(data.get("window_name", "gaonHand - ver2 2D")),
        target_image_path=str(images_dir() / data.get("target_image", "characters/gaoni.png")),
    )


def load_ver3_gatcha_settings() -> Ver3GatchaSettings:
    path = ver3_gatcha_settings_path()
    data = json.loads(path.read_text(encoding="utf-8"))
    target = data.get(
        "target",
        {
            "x": 480,
            "y": 220,
            "width": 220,
            "height": 220,
        },
    )
    success_zone = data.get(
        "success_zone",
        {
            "x": 620,
            "y": 720,
            "width": 240,
            "height": 120,
        },
    )
    return Ver3GatchaSettings(
        window_name=str(data.get("window_name", "gaonHand - v3 gatcha debug")),
        max_num_hands=int(data.get("max_num_hands", 2)),
        show_tracking=bool(data.get("show_tracking", True)),
        pinch_too_close_threshold=float(data.get("pinch_too_close_threshold", 20.0)),
        pinch_start_threshold=float(data.get("pinch_start_threshold", 52.0)),
        pinch_release_threshold=float(data.get("pinch_release_threshold", 78.0)),
        grab_min_pinch_frames=int(data.get("grab_min_pinch_frames", 2)),
        hand_missing_drop_frames=int(data.get("hand_missing_drop_frames", 4)),
        target_image_path=str(images_dir() / data.get("target_image", "characters/gaoni.png")),
        target=RectangleTargetSettings(
            x=int(target["x"]),
            y=int(target["y"]),
            width=int(target["width"]),
            height=int(target["height"]),
        ),
        floor_y=int(data.get("floor_y", 920)),
        fall_speed=int(data.get("fall_speed", 18)),
        success_zone=RectangleTargetSettings(
            x=int(success_zone["x"]),
            y=int(success_zone["y"]),
            width=int(success_zone["width"]),
            height=int(success_zone["height"]),
        ),
        stable_frames_required=int(data.get("stable_frames_required", 18)),
        stable_movement_threshold=int(data.get("stable_movement_threshold", 8)),
    )


def load_ver4_volleyball_settings() -> Ver4VolleyballSettings:
    path = ver4_volleyball_settings_path()
    data = json.loads(path.read_text(encoding="utf-8"))
    court = data.get("court", {})
    ball = data.get("ball", {})
    camera = data.get("camera", {})
    tracking = data.get("tracking", {})
    hand_sprite = data.get("hand_sprite", {})
    return Ver4VolleyballSettings(
        window_name=str(data.get("window_name", "gaonHand - ver4 volleyball")),
        max_num_hands=int(data.get("max_num_hands", 2)),
        show_hand_debug=bool(data.get("show_hand_debug", True)),
        show_debug_hud=bool(data.get("show_debug_hud", False)),
        enable_sound=bool(data.get("enable_sound", True)),
        feedback_frames=int(data.get("feedback_frames", 14)),
        player_split_x=int(data.get("player_split_x", court.get("net_x", 960))),
        hand_hit_radius=int(data.get("hand_hit_radius", 64)),
        hand_velocity_smoothing=float(data.get("hand_velocity_smoothing", 0.35)),
        min_valid_hand_speed=float(data.get("min_valid_hand_speed", 8.0)),
        hand_collision_influence=float(data.get("hand_collision_influence", 1.35)),
        hand_collision_min_impulse=float(data.get("hand_collision_min_impulse", 9.0)),
        hand_collision_cooldown_frames=int(data.get("hand_collision_cooldown_frames", 6)),
        toss_min_upward_speed=float(data.get("toss_min_upward_speed", 10.0)),
        toss_max_speed=float(data.get("toss_max_speed", 26.0)),
        toss_vertical_boost=float(data.get("toss_vertical_boost", 18.0)),
        toss_horizontal_influence=float(data.get("toss_horizontal_influence", 0.55)),
        strike_min_speed=float(data.get("strike_min_speed", 22.0)),
        strike_min_horizontal_speed=float(data.get("strike_min_horizontal_speed", 12.0)),
        strike_horizontal_speed=float(data.get("strike_horizontal_speed", 26.0)),
        strike_vertical_influence=float(data.get("strike_vertical_influence", 0.75)),
        score_to_win=int(data.get("score_to_win", 5)),
        score_win_margin=int(data.get("score_win_margin", 2)),
        rally_reset_delay_frames=int(data.get("rally_reset_delay_frames", 45)),
        camera=Ver4CameraSettings(
            width=int(camera["width"]) if camera.get("width") is not None else None,
            height=int(camera["height"]) if camera.get("height") is not None else None,
            fps=int(camera["fps"]) if camera.get("fps") is not None else None,
        ),
        tracking=Ver4TrackingSettings(
            model_complexity=int(tracking.get("model_complexity", 1)),
            min_detection_confidence=float(tracking.get("min_detection_confidence", 0.6)),
            min_tracking_confidence=float(tracking.get("min_tracking_confidence", 0.6)),
        ),
        hand_sprite=Ver4HandSpriteSettings(
            enabled=bool(hand_sprite.get("enabled", False)),
            show_collision_circle=bool(hand_sprite.get("show_collision_circle", True)),
            transparent_background=bool(hand_sprite.get("transparent_background", True)),
            background_threshold=int(hand_sprite.get("background_threshold", 245)),
            base_image_path=str(
                images_dir() / hand_sprite.get("base_image", "volley/gaon_bass_transparent_high_fidelity.svg")
            ),
            toss_image_path=str(
                images_dir() / hand_sprite.get("toss_image", "volley/gaon_toss_transparent_high_fidelity.svg")
            ),
            hit_image_path=str(
                images_dir() / hand_sprite.get("hit_image", "volley/gaon_spike_transparent_high_fidelity.svg")
            ),
            strike_image_path=str(
                images_dir() / hand_sprite.get("strike_image", "volley/gaon_spike_transparent_high_fidelity.svg")
            ),
            width=int(hand_sprite.get("width", 140)),
            height=int(hand_sprite.get("height", 140)),
            offset_x=int(hand_sprite.get("offset_x", 0)),
            offset_y=int(hand_sprite.get("offset_y", 0)),
            mirror_p1=bool(hand_sprite.get("mirror_p1", True)),
            mirror_p2=bool(hand_sprite.get("mirror_p2", True)),
            feedback_frames=int(hand_sprite.get("feedback_frames", 10)),
        ),
        court=Ver4CourtSettings(
            floor_y=int(court.get("floor_y", 900)),
            ceiling_y=int(court.get("ceiling_y", 80)),
            net_x=int(court.get("net_x", 960)),
            net_top_y=int(court.get("net_top_y", 430)),
            net_width=int(court.get("net_width", 16)),
            wall_padding=int(court.get("wall_padding", 48)),
        ),
        ball=Ver4BallSettings(
            radius=int(ball.get("radius", 34)),
            start_x=int(ball.get("start_x", 960)),
            start_y=int(ball.get("start_y", 250)),
            start_velocity_x=float(ball.get("start_velocity_x", 8.0)),
            start_velocity_y=float(ball.get("start_velocity_y", -4.0)),
            gravity=float(ball.get("gravity", 0.55)),
            wall_bounce=float(ball.get("wall_bounce", 0.92)),
            ceiling_bounce=float(ball.get("ceiling_bounce", 0.82)),
            floor_bounce=float(ball.get("floor_bounce", 0.78)),
            max_speed=float(ball.get("max_speed", 28.0)),
            color_b=int(ball.get("color_b", 40)),
            color_g=int(ball.get("color_g", 220)),
            color_r=int(ball.get("color_r", 255)),
        ),
    )
