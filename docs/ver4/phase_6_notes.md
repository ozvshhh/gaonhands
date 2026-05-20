# ver4 Phase 6 개발 기록

## 목표

- 손의 이동 속도를 계산해서 이후 토스/스트라이크 판정에 사용할 기반을 만든다.
- 아직 공과 손의 충돌은 구현하지 않는다.

## 구현 내용

- `PlayerHandState`에 속도 정보를 추가했다.
  - `vx`: 프레임당 x 이동량
  - `vy`: 프레임당 y 이동량
  - `speed`: `vx`, `vy`를 합친 이동 속도
- 각 플레이어의 이전 손 중심점을 저장한다.
- 현재 중심점과 이전 중심점 차이로 raw 속도를 계산한다.
- `hand_velocity_smoothing`으로 속도 흔들림을 줄인다.
- 화면에 손 속도 방향 화살표를 표시한다.
- `min_valid_hand_speed` 이상이면 손 중심점과 화살표를 초록색으로 강조한다.
- HUD에 `P1`, `P2` 손 속도를 표시한다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

추가 설정값:

- `hand_velocity_smoothing`: 손 속도 보정 강도
- `min_valid_hand_speed`: 유효한 손 움직임으로 볼 최소 속도

## 튜닝 기준

- 손을 가만히 두었는데 초록색이 자주 뜨면 `min_valid_hand_speed`를 올린다.
- 손을 빠르게 움직여도 초록색이 잘 안 뜨면 `min_valid_hand_speed`를 내린다.
- 속도 화살표가 너무 출렁이면 `hand_velocity_smoothing`을 올린다.
- 속도 반응이 너무 느리면 `hand_velocity_smoothing`을 내린다.

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 손을 움직이면 손 중심점에서 화살표가 생기는지 확인한다.
- 손을 빠르게 움직이면 초록색 강조가 뜨는지 확인한다.
- HUD의 `hand_speed P1`, `P2` 값이 손 움직임에 따라 변하는지 확인한다.
- 손을 화면에서 빼면 해당 플레이어 속도가 0으로 표시되는지 확인한다.

## 다음 단계

- Phase 7에서 손 중심점 원과 공 원의 충돌을 구현한다.
- 충돌 시 손 속도를 공 속도에 반영한다.
