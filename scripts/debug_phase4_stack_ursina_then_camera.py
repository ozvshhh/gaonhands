from __future__ import annotations

import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

print("[debug_phase4_stack_ursina_then_camera] importing CubeCollisionGame")
from gaon_hand.game.cube_game import CubeCollisionGame

print("[debug_phase4_stack_ursina_then_camera] importing ursina symbols")
from ursina import AmbientLight, EditorCamera, Entity, Text, Ursina, Vec3  # noqa: F401


def main() -> int:
    print("[debug_phase4_stack_ursina_then_camera] creating CubeCollisionGame()")
    game = CubeCollisionGame()
    print("[debug_phase4_stack_ursina_then_camera] game_created")

    print("[debug_phase4_stack_ursina_then_camera] opening camera from game.camera")
    with game.camera.open():
        print("[debug_phase4_stack_ursina_then_camera] camera_opened")
        frame = game.camera.read()
        print(
            f"[debug_phase4_stack_ursina_then_camera] read_ok=True shape={getattr(frame, 'shape', None)}"
        )

    print("[debug_phase4_stack_ursina_then_camera] camera_closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
