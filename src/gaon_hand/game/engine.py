from __future__ import annotations

from dataclasses import dataclass

from gaon_hand.game.collision_2d import point_in_rect
from gaon_hand.game.collision_3d import point_in_box
from gaon_hand.game.events import GameEvent, MultiEnterEventTracker
from gaon_hand.game.input import HandInputFrame, HandInputFrame3D
from gaon_hand.game.state import CubeGameState, RectangleGameState
from gaon_hand.game.targets import CubeTarget, RectangleTarget


@dataclass(frozen=True)
class RectangleEngineConfig:
    target: RectangleTarget
    max_points: int
    cooldown_seconds: float


@dataclass(frozen=True)
class RectangleEngineResult:
    state: RectangleGameState
    events: list[GameEvent]


class RectangleGameEngine:
    def __init__(self, config: RectangleEngineConfig) -> None:
        self.config = config
        self.state = RectangleGameState(rect=config.target.rect)
        self._event_tracker = MultiEnterEventTracker(
            max_points=config.max_points,
            cooldown_seconds=config.cooldown_seconds,
        )

    def update(self, hand_input: HandInputFrame) -> RectangleEngineResult:
        active_labels = [item.label for item in hand_input.points]
        active_points = [item.point for item in hand_input.points]
        inside_states = [
            point_in_rect(item.point, self.state.rect)
            for item in hand_input.points
        ]
        transition = self._event_tracker.update(inside_states)

        self.state.active_hand_labels = active_labels
        self.state.active_points = active_points
        self.state.inside_indices = transition.inside_indices
        self.state.stayed_indices = transition.stayed_indices
        self.state.exited_indices = transition.exited_indices
        self.state.cooldown_blocked_indices = transition.cooldown_blocked_indices

        events: list[GameEvent] = []

        if transition.entered_indices:
            entered_count = len(transition.entered_indices)
            self.state.collision_count += entered_count
            self.state.score += entered_count

            for entered_index in transition.entered_indices:
                events.append(
                    GameEvent(
                        event_type="target_enter",
                        slot=entered_index,
                        hand_label=active_labels[entered_index],
                        point=active_points[entered_index],
                        score=self.state.score,
                        total_hits=self.state.collision_count,
                    )
                )

        for exited_index in transition.exited_indices:
            hand_label = (
                active_labels[exited_index]
                if exited_index < len(active_labels)
                else "N/A"
            )
            point = (
                active_points[exited_index]
                if exited_index < len(active_points)
                else None
            )
            events.append(
                GameEvent(
                    event_type="target_exit",
                    slot=exited_index,
                    hand_label=hand_label,
                    point=point,
                    score=self.state.score,
                    total_hits=self.state.collision_count,
                )
            )

        return RectangleEngineResult(state=self.state, events=events)


@dataclass(frozen=True)
class CubeEngineConfig:
    target: CubeTarget
    max_points: int
    cooldown_seconds: float


@dataclass(frozen=True)
class CubeEngineResult:
    state: CubeGameState
    events: list[GameEvent]


class CubeGameEngine:
    def __init__(self, config: CubeEngineConfig) -> None:
        self.config = config
        self.state = CubeGameState(
            center=config.target.center,
            scale=config.target.scale,
        )
        self._event_tracker = MultiEnterEventTracker(
            max_points=config.max_points,
            cooldown_seconds=config.cooldown_seconds,
        )

    def update(self, hand_input: HandInputFrame3D) -> CubeEngineResult:
        active_labels = [item.label for item in hand_input.points]
        active_points = [item.point for item in hand_input.points]
        inside_states = [
            point_in_box(item.point, self.state.center, self.state.scale)
            for item in hand_input.points
        ]
        transition = self._event_tracker.update(inside_states)

        self.state.active_hand_labels = active_labels
        self.state.active_points = active_points
        self.state.inside_indices = transition.inside_indices
        self.state.stayed_indices = transition.stayed_indices
        self.state.exited_indices = transition.exited_indices
        self.state.cooldown_blocked_indices = transition.cooldown_blocked_indices

        events: list[GameEvent] = []

        if transition.entered_indices:
            entered_count = len(transition.entered_indices)
            self.state.collision_count += entered_count
            self.state.score += entered_count

            for entered_index in transition.entered_indices:
                events.append(
                    GameEvent(
                        event_type="target_enter",
                        slot=entered_index,
                        hand_label=active_labels[entered_index],
                        point=active_points[entered_index],
                        score=self.state.score,
                        total_hits=self.state.collision_count,
                    )
                )

        for exited_index in transition.exited_indices:
            hand_label = (
                active_labels[exited_index]
                if exited_index < len(active_labels)
                else "N/A"
            )
            point = (
                active_points[exited_index]
                if exited_index < len(active_points)
                else None
            )
            events.append(
                GameEvent(
                    event_type="target_exit",
                    slot=exited_index,
                    hand_label=hand_label,
                    point=point,
                    score=self.state.score,
                    total_hits=self.state.collision_count,
                )
            )

        return CubeEngineResult(state=self.state, events=events)
