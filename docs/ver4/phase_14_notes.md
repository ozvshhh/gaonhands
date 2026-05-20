# Phase 14 튜닝 패스 기록

## 목표

- 2명이 짧은 랠리를 실제로 이어갈 수 있도록 게임 감각을 조정한다.
- 플레이 화면은 기본적으로 깔끔하게 두고, 필요할 때만 `D` 키로 디버그 정보를 켠다.
- 토스와 스트라이크가 같은 판정으로 뭉개지지 않도록 기준값을 분리한다.

## 변경 내용

### 1. 플레이 화면 기본값 조정

- `show_hand_debug` 기본값을 `false`로 변경했다.
- `show_debug_hud`도 `false` 유지.
- 실행 직후에는 점수판, 코트, 공, 피드백 중심으로 보인다.
- `D` 키를 누르면 손 판정 반지름, 속도 벡터, 상세 HUD가 같이 켜진다.

### 2. 토스 판정 튜닝

토스는 “위로 받치는 중간 속도 움직임”으로 제한했다.

- `toss_min_upward_speed`: 위쪽 손 속도의 최소 기준
- `toss_max_speed`: 토스로 인정할 최대 손 속도
- `toss_vertical_boost`: 토스 시 공을 위로 띄우는 힘
- `toss_horizontal_influence`: 토스 시 손의 좌우 움직임 반영 비율

너무 빠른 손 움직임은 토스가 아니라 스트라이크 또는 일반 히트로 넘어가게 했다.

### 3. 스트라이크 판정 튜닝

스트라이크는 “빠르고 좌우 방향성이 있는 움직임”으로 제한했다.

- `strike_min_speed`: 전체 손 속도의 최소 기준
- `strike_min_horizontal_speed`: 좌우 손 속도의 최소 기준
- `strike_horizontal_speed`: 스트라이크 시 상대 코트로 보내는 기본 속도
- `strike_vertical_influence`: 스트라이크 시 손의 세로 움직임 반영 비율

스트라이크 판정을 토스보다 먼저 검사해서, 빠른 공격 동작이 토스로 먹히는 문제를 줄였다.

### 4. 공 물리 튜닝

- `gravity`: `1.08`
- `max_speed`: `58.0`
- `net_top_y`: `455`

템포를 조금 더 빠르게 만들고, 네트를 약간 낮춰 랠리 성공 가능성을 높였다.

## 현재 주요 설정값

```json
{
  "hand_hit_radius": 64,
  "hand_collision_influence": 2.05,
  "hand_collision_min_impulse": 19.0,
  "hand_collision_cooldown_frames": 3,
  "toss_min_upward_speed": 9.0,
  "toss_max_speed": 27.0,
  "toss_vertical_boost": 31.0,
  "toss_horizontal_influence": 0.8,
  "strike_min_speed": 17.0,
  "strike_min_horizontal_speed": 10.0,
  "strike_horizontal_speed": 50.0,
  "strike_vertical_influence": 0.95,
  "gravity": 1.08,
  "max_speed": 58.0,
  "net_top_y": 455
}
```

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 테스트할 것

- 토스가 너무 쉽게 스트라이크로 바뀌지 않는지 확인한다.
- 스트라이크가 상대 코트 방향으로 충분히 빠르게 넘어가는지 확인한다.
- 공이 너무 빨라져서 랠리가 바로 끊기지 않는지 확인한다.
- 네트가 너무 낮아져서 배구 느낌이 약해지지 않는지 확인한다.

## 다음 튜닝 후보

- 공이 너무 빠르면 `ball.max_speed`를 낮춘다.
- 공이 너무 무거우면 `ball.gravity`를 낮춘다.
- 손이 너무 쉽게 맞으면 `hand_hit_radius`를 낮춘다.
- 토스가 잘 안 되면 `toss_max_speed`를 높이거나 `toss_min_upward_speed`를 낮춘다.
- 스트라이크가 잘 안 나가면 `strike_min_horizontal_speed`를 낮춘다.
