# Phase 4 3D 정육면체 메모

## 추가된 항목

- `Ursina` 기반 3D 씬
- 3D 정육면체 타겟
- 손 검지 끝점의 3D 매핑
- 3D 박스 충돌 판정
- 충돌 시 사운드와 로그 연결

## 주요 파일

- `src/gaon_hand/game/collision_3d.py`
  - 3D 박스 충돌
- `src/gaon_hand/game/input.py`
  - 2D 입력 프레임 + 3D 입력 프레임 변환
- `src/gaon_hand/game/targets.py`
  - `CubeTarget`
- `src/gaon_hand/game/state.py`
  - `CubeGameState`
- `src/gaon_hand/game/engine.py`
  - `CubeGameEngine`
- `src/gaon_hand/game/cube_game.py`
  - `Ursina` 씬 실행
- `data/settings/cube_game_3d.json`
  - 3D 큐브/손 매핑 설정

## 3D 손 좌표 매핑 방식

현재는 빠른 프로토타입 방식이다.

- `x`
  - `MediaPipe` 정규화 좌표를 좌우 월드 범위로 변환
- `y`
  - `MediaPipe` 정규화 좌표를 상하 월드 범위로 변환
- `z`
  - 검지 끝점의 `landmark.z` 값을 사용해서 깊이로 변환

즉, 실제 카메라 보정 기반 3D가 아니라 게임용 근사 좌표다.

## 실행

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_phase4.py
```

## 설정 파일

- `data/settings/cube_game_3d.json`

수정 가능한 값:

- `max_num_hands`
- `cooldown_seconds`
- `target.x`
- `target.y`
- `target.z`
- `target.scale_x`
- `target.scale_y`
- `target.scale_z`
- `hand_mapping.x_range`
- `hand_mapping.y_range`
- `hand_mapping.z_scale`
- `hand_mapping.z_offset`
- `hand_mapping.smoothing`

## 현재 디버그 규칙

- 손 점은 노란 3D 마커로 표시
- 큐브 안에 들어온 손 점은 초록색으로 표시
- cooldown 때문에 무시된 손 점은 주황색으로 표시
- 큐브에 손이 들어오면 큐브 색도 초록색으로 바뀜

## Phase 4 Polish

- 우측 상단 Ursina 기본 디버그 카운터 숨김
- 중앙 큐브와 바닥/배경 대비 개선
- HUD를 좌상단 패널 형태로 정리
- 손 마커를 `sphere` 대신 안정적인 3D 마커로 변경
- 큐브 충돌 시 색과 크기 반응을 조금 더 명확하게 표시
