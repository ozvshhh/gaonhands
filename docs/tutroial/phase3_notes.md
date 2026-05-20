# Phase 3 모듈화 메모

## 목표

손 추적 입력, 게임 상태 갱신, 충돌 판정, 이벤트 발생, 사운드 재생, 렌더링을 분리해서 이후 3D 단계에서도 구조를 재사용할 수 있게 정리한다.

## 현재 분리 구조

- `src/gaon_hand/game/input.py`
  - 손 추적 요약값을 게임 입력 프레임으로 변환
- `src/gaon_hand/game/targets.py`
  - 타겟 데이터 구조 정의
- `src/gaon_hand/game/collision_2d.py`
  - 2D 충돌 판정
- `src/gaon_hand/game/events.py`
  - 저수준 충돌 전이와 게임 이벤트 데이터 구조
- `src/gaon_hand/game/state.py`
  - 게임 상태 저장
- `src/gaon_hand/game/engine.py`
  - 게임 상태 업데이트와 이벤트 생성
- `src/gaon_hand/audio/sound_player.py`
  - 사운드 재생
- `src/gaon_hand/game/rectangle_game.py`
  - 카메라, 추적기, 엔진, 오디오, 렌더러를 연결하는 실행 러너

## 핵심 변화

이전:

- `rectangle_game.py` 안에서 입력 변환, 충돌 판정, 상태 갱신, 로그, 사운드 조건 판단을 모두 처리

현재:

- 손 입력 변환은 `build_hand_input()`
- 게임 갱신은 `RectangleGameEngine.update()`
- 사운드 재생은 러너가 `GameEvent`를 소비해서 처리
- 렌더링은 기존 `OverlayRenderer`가 상태만 받아 표시

## 재사용 포인트

3D 단계에서 그대로 재사용 가능한 부분:

- `events.py`
- `state.py`
- `engine.py` 구조
- `audio/sound_player.py`

3D 단계에서 교체 또는 확장될 가능성이 큰 부분:

- `collision_2d.py`
- `targets.py`
- `render/`
- 손 좌표를 3D 입력으로 바꾸는 입력 변환 로직

## 실행

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_phase1.py
```
