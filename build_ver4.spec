# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files


ROOT = Path.cwd()

datas = [
    (str(ROOT / "data" / "settings" / "ver4_volleyball.json"), "data/settings"),
]

for path in (ROOT / "assets" / "images" / "volley").glob("*"):
    if path.is_file() and path.suffix.lower() in {".png", ".svg"}:
        datas.append((str(path), "assets/images/volley"))

for path in (ROOT / "assets" / "sounds" / "ver4").glob("*.wav"):
    datas.append((str(path), "assets/sounds/ver4"))

datas += collect_data_files(
    "mediapipe",
    excludes=[
        "**/test/**",
        "**/*_test.py",
    ],
)

hiddenimports = [
    "mediapipe.python.solutions.hands",
    "mediapipe.modules.hand_landmark",
    "mediapipe.modules.palm_detection",
]


a = Analysis(
    ["scripts/run_ver4_bundle.py"],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "ursina",
        "panda3d",
        "direct",
        "matplotlib",
        "PIL.ImageQt",
    ],
    noarchive=False,
    optimize=1,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="gaonHand-ver4-volleyball",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
