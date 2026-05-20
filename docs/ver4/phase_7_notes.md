# ver4 Phase 7 개발 기록

## 목표

- 손 중심점 원과 공 원이 겹치면 공이 튕기게 만든다.
- 아직 토스/스트라이크 구분은 하지 않는다.
- 손 속도를 공 속도에 반영해서 손으로 공을 치는 느낌을 만든다.

## 구현 내용

- 손-공 충돌 판정을 추가했다.
  - 공 반지름
  - `hand_hit_radius`
  - 두 원의 중심 거리
- 충돌 시 공을 손 충돌 원 밖으로 밀어낸다.
- 충돌 방향과 손 속도를 섞어 공의 새 속도를 만든다.
- 충돌 직후 같은 손에서 연속 충돌이 과하게 발생하지 않도록 쿨다운을 추가했다.
- HUD에 마지막으로 공을 친 플레이어를 `last_hit`으로 표시한다.
- 충돌이 발생하면 로그에 손 위치, 손 속도, 공 위치, 공 속도를 남긴다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

추가 설정값:

- `hand_collision_influence`: 손 속도가 공 속도에 반영되는 강도
- `hand_collision_min_impulse`: 충돌 시 최소 공 반발 속도
- `hand_collision_cooldown_frames`: 같은 손의 연속 충돌 방지 프레임 수

기존 관련 설정값:

- `hand_hit_radius`: 손 충돌 원 크기
- `min_valid_hand_speed`: 손 움직임이 유효하다고 보는 최소 속도
- `max_speed`: 공 최대 속도

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 손 중심 원으로 공을 건드리면 공이 튕기는지 확인한다.
- 손을 빠르게 움직일수록 공이 더 강하게 튀는지 확인한다.
- 공이 손 안에 끼어서 덜덜 떨지 않는지 확인한다.
- HUD의 `last_hit`이 `P1` 또는 `P2`로 바뀌는지 확인한다.
- 로그에 `ver4:hand_ball_collision`이 찍히는지 확인한다.

## 튜닝 기준

- 공이 너무 약하게 튀면 `hand_collision_min_impulse` 또는 `hand_collision_influence`를 올린다.
- 공이 너무 강하게 튀면 `hand_collision_influence` 또는 `max_speed`를 내린다.
- 공이 손 근처에서 여러 번 튀면 `hand_collision_cooldown_frames`를 올린다.
- 손에 닿기 어렵다면 `hand_hit_radius`를 올린다.

## 다음 단계

- Phase 8에서 토스 판정을 추가한다.
- 토스는 손이 위쪽으로 이동할 때 공을 부드럽게 위로 띄우는 방식으로 분리한다.
