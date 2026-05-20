# ver4 Phase 8 개발 기록

## 목표

- 손-공 충돌 중 손이 위쪽으로 움직이는 경우를 `toss`로 분리한다.
- 토스는 공을 강하게 때리는 것이 아니라 위로 안정적으로 띄우는 판정으로 만든다.

## 구현 내용

- `PlayerHandState.vy`가 음수이면 손이 위로 움직이는 상태로 본다.
- `vy <= -toss_min_upward_speed` 조건을 만족하면 `toss`로 판정한다.
- `toss`일 때는 일반 충돌과 다른 공 속도를 부여한다.
  - x축 속도는 손의 x축 속도를 약하게 반영한다.
  - y축 속도는 `toss_vertical_boost` 이상으로 위쪽 방향을 보장한다.
- 일반 충돌은 기존처럼 `hit`으로 유지한다.
- HUD에 마지막 충돌 타입을 표시한다.
  - `type=toss`
  - `type=hit`
- 충돌 로그에 `type`을 추가했다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

추가 설정값:

- `toss_min_upward_speed`: 토스로 인정할 최소 위쪽 손 속도
- `toss_vertical_boost`: 토스 시 공에 주는 최소 위쪽 속도
- `toss_horizontal_influence`: 토스 시 손의 좌우 움직임이 공에 반영되는 정도

## 튜닝 기준

- 토스가 너무 쉽게 발생하면 `toss_min_upward_speed`를 올린다.
- 토스가 잘 안 뜨면 `toss_min_upward_speed`를 내린다.
- 토스 높이가 낮으면 `toss_vertical_boost`를 올린다.
- 토스가 좌우로 너무 많이 흔들리면 `toss_horizontal_influence`를 내린다.

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 손을 위로 쓸어올리며 공을 맞추면 `type=toss`가 뜨는지 확인한다.
- 토스된 공이 위로 부드럽게 올라가는지 확인한다.
- 옆이나 아래 방향으로 건드릴 때는 `type=hit`으로 남는지 확인한다.
- 토스가 너무 자주 발생하거나 너무 안 발생하면 설정값을 조정한다.

## 다음 단계

- Phase 9에서 스트라이크 판정을 추가한다.
- 스트라이크는 빠른 손 속도와 방향성을 기준으로 강한 공격성 반사를 만든다.
