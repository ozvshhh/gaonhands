# Architecture

## Current MVP Layout

- `src/gaon_hand/app`: application loop and orchestration
- `src/gaon_hand/camera`: webcam input
- `src/gaon_hand/tracking`: MediaPipe hand tracking
- `src/gaon_hand/analysis`: hand summary and finger state logic
- `src/gaon_hand/render`: overlay rendering
- `src/gaon_hand/models`: shared dataclasses
- `src/gaon_hand/services`: capture and future asset side effects
- `src/gaon_hand/config`: runtime environment configuration
- `src/gaon_hand/utils`: shared path and timing helpers

## Asset And Output Layout

- `assets/images`: UI images, references, icons
- `assets/models`: 3D models such as `.glb`, `.fbx`, `.obj`
- `assets/textures`: texture files for models or scenes
- `data/samples`: local sample inputs for development
- `data/outputs`: generated captures, logs, exports
