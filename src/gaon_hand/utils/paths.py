from __future__ import annotations

from pathlib import Path
import sys


PACKAGE_ROOT = Path(__file__).resolve().parents[3]


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    return PACKAGE_ROOT


def assets_dir() -> Path:
    return project_root() / "assets"


def images_dir() -> Path:
    return assets_dir() / "images"


def data_dir() -> Path:
    return project_root() / "data"


def settings_dir() -> Path:
    return data_dir() / "settings"


def output_dir() -> Path:
    return data_dir() / "outputs"


def output_capture_dir() -> Path:
    return output_dir() / "captures"


def matplotlib_cache_dir() -> Path:
    return project_root() / ".cache" / "matplotlib"


def rectangle_game_settings_path() -> Path:
    return settings_dir() / "rectangle_game.json"


def cube_game_settings_path() -> Path:
    return settings_dir() / "cube_game_3d.json"


def ver2_2d_settings_path() -> Path:
    return settings_dir() / "ver2_2d.json"


def ver3_gatcha_settings_path() -> Path:
    return settings_dir() / "ver3_gatcha.json"


def ver4_volleyball_settings_path() -> Path:
    return settings_dir() / "ver4_volleyball.json"
