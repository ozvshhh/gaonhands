# gaonHand

MacBook webcam + OpenCV + MediaPipe based hand tracking starter project.

## Requirements

- macOS
- Python 3.11
- Webcam access permission for Terminal/Codex

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run

```bash
source .venv/bin/activate
python hand_tracking_app.py
```

Alternative entrypoint:

```bash
source .venv/bin/activate
python scripts/run_app.py
```

Phase 1 mini-game:

```bash
source .venv/bin/activate
python scripts/run_phase1.py
```

Phase 4 3D cube prototype:

```bash
source .venv/bin/activate
python scripts/run_phase4.py
```

Rectangle game settings:

`data/settings/rectangle_game.json`

Cube game settings:

`data/settings/cube_game_3d.json`

## Controls

- `q`: quit
- `s`: save current frame into `data/outputs/captures/`

## Current Features

- Webcam live view
- Single or dual hand landmark tracking
- Hand center position display
- Finger up/down estimation
- FPS display

## Notes

- The app stores matplotlib cache under `.cache/matplotlib` to avoid slow first-run issues on macOS sandboxed environments.

## Project Layout

```text
src/gaon_hand/   application source code
assets/          images, 3D models, textures
data/            sample inputs and generated outputs
scripts/         helper entrypoints
docs/            project notes
tests/           test files
```

## Next Features To Define

Tell me what you want among these and I can add them next:

- Gesture command mapping
- Click / drag / scroll simulation
- Left/right hand specific actions
- Drawing / pointer control
- WebSocket or local API output
- Calibration and smoothing
