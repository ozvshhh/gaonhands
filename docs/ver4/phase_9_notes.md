# ver4 Phase 9 개발 기록

## 목표

- 토스가 아닌 빠른 손 충돌을 `strike`로 분리한다.
- 스트라이크는 공을 상대 코트 방향으로 강하게 보내는 공격 판정으로 만든다.

## 구현 내용

- `hand.speed >= strike_min_speed`이면 `strike`로 판정한다.
- 판정 우선순위는 다음과 같다.
  - `toss`
  - `strike`
  - 일반 `hit`
- `strike` 발생 시 공의 x축 속도를 상대 코트 방향으로 강하게 설정한다.
  - `P1` 스트라이크: 오른쪽으로 이동
  - `P2` 스트라이크: 왼쪽으로 이동
- y축 속도는 손의 y축 움직임을 일부 반영한다.
- 스트라이크 가능한 속도에 도달하면 손 중심점과 화살표를 빨간색 계열로 표시한다.
- HUD와 로그에는 `type=strike`로 표시된다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

추가 설정값:

- `strike_min_speed`: 스트라이크로 인정할 최소 손 속도
- `strike_horizontal_speed`: 스트라이크 시 상대 코트 방향으로 주는 최소 x축 속도
- `strike_vertical_influence`: 손의 y축 속도를 공에 반영하는 정도

## 튜닝 기준

- 스트라이크가 너무 쉽게 발생하면 `strike_min_speed`를 올린다.
- 스트라이크가 잘 안 나오면 `strike_min_speed`를 내린다.
- 공이 너무 약하게 넘어가면 `strike_horizontal_speed`를 올린다.
- 공이 너무 빠르면 `strike_horizontal_speed` 또는 `ball.max_speed`를 내린다.
- 스트라이크 후 공의 높낮이가 이상하면 `strike_vertical_influence`를 조정한다.

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 빠르게 손을 휘둘러 공을 맞추면 `type=strike`가 뜨는지 확인한다.
- `P1`이 치면 공이 오른쪽으로 강하게 가는지 확인한다.
- `P2`가 치면 공이 왼쪽으로 강하게 가는지 확인한다.
- 위로 쓸어올리는 동작은 계속 `type=toss`로 남는지 확인한다.
- 일반 느린 충돌은 `type=hit`으로 남는지 확인한다.

## 다음 단계

- Phase 10에서 득점 판정을 추가한다.
- 공이 바닥에 닿은 위치를 기준으로 어느 플레이어가 득점했는지 판단한다.
