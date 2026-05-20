from __future__ import annotations

import logging

from gaon_hand.config.runtime import configure_runtime

configure_runtime()

from gaon_hand.app.runner import HandTrackingApp
from gaon_hand.game.cube_game import CubeCollisionGame
from gaon_hand.game.rectangle_game import RectangleCollisionGame
from gaon_hand.game.ver2_2d_game import Ver2PhaseAGame
from gaon_hand.game.ver3_gatcha import Ver3GatchaDebugGame
from gaon_hand.game.ver4_volleyball import Ver4VolleyballGame


def main() -> int:
    app = HandTrackingApp()
    app.run()
    return 0


def run_phase1() -> int:
    game = RectangleCollisionGame()
    game.run()
    return 0


def run_phase4() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    # On macOS, importing Ursina/Panda3D symbols before constructing the Phase 4
    # game avoids a camera-open stall observed when MediaPipe is initialized first.
    from ursina import AmbientLight, EditorCamera, Entity, Text, Ursina, Vec3  # noqa: F401

    game = CubeCollisionGame()
    game.run()
    return 0


def run_ver2_2d() -> int:
    game = Ver2PhaseAGame()
    game.run()
    return 0


def run_ver3_gatcha() -> int:
    game = Ver3GatchaDebugGame()
    game.run()
    return 0


def run_ver4_volleyball() -> int:
    game = Ver4VolleyballGame()
    game.run()
    return 0
