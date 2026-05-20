# ver4 Phase 3 개발 기록

## 목표

- 손 추적 없이 공 1개가 기본 물리 규칙으로 움직이게 만든다.
- 이후 손 충돌, 토스, 스트라이크 구현 전에 공 물리만 단독으로 검증한다.

## 구현 내용

- `BallState`에 속도값을 추가했다.
  - `vx`: x축 속도
  - `vy`: y축 속도
- 매 프레임 공 위치를 갱신한다.
  - `gravity`로 아래 방향 속도를 증가시킨다.
  - `max_speed`로 속도가 과도하게 커지는 것을 막는다.
  - 좌우 벽에 닿으면 x축 속도를 반대로 바꾼다.
  - 천장에 닿으면 y축 속도를 아래 방향으로 바꾼다.
  - 바닥에 닿으면 y축 속도를 위 방향으로 바꾼다.
- HUD에 공 위치와 속도를 표시한다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

주요 설정값:

- `start_velocity_x`: 시작 x축 속도
- `start_velocity_y`: 시작 y축 속도
- `gravity`: 중력
- `wall_bounce`: 좌우 벽 반사 강도
- `ceiling_bounce`: 천장 반사 강도
- `floor_bounce`: 바닥 반사 강도
- `max_speed`: 공 최대 속도

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 공이 아래로 떨어지는지 확인한다.
- 좌우 벽에 닿았을 때 반대 방향으로 튕기는지 확인한다.
- 바닥에 닿았을 때 위로 튕기는지 확인한다.
- 공이 코트 밖으로 나가지 않는지 확인한다.
- HUD의 `ball=(x, y) v=(vx, vy)` 값이 계속 바뀌는지 확인한다.

## 다음 단계

- Phase 4에서 중앙 네트 충돌을 추가한다.
- 네트 충돌은 공-사각형 충돌로 별도 구현해서 바닥/벽 충돌과 분리한다.
