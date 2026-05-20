from __future__ import annotations

import subprocess
import sys
from pathlib import Path
import os


ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "build_ver4.spec"
BUILD_DIR = ROOT / "build" / "ver4"
DIST_DIR = ROOT / "dist" / "ver4"
PYINSTALLER_CONFIG_DIR = ROOT / "build" / "pyinstaller_config"


def main() -> int:
    probe = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--version"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if probe.returncode != 0:
        print("PyInstaller가 설치되어 있지 않습니다.")
        print("먼저 실행하세요: pip install -r requirements-ver4-build.txt")
        return 1

    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "--noconfirm",
        "--workpath",
        str(BUILD_DIR),
        "--distpath",
        str(DIST_DIR),
        str(SPEC_PATH),
    ]
    print(" ".join(command))
    env = os.environ.copy()
    env["PYINSTALLER_CONFIG_DIR"] = str(PYINSTALLER_CONFIG_DIR)
    return subprocess.call(command, cwd=ROOT, env=env)


if __name__ == "__main__":
    raise SystemExit(main())
