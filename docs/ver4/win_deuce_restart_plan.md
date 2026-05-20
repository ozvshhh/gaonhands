# win_deuce_restart_plan

## 목표

- 5점을 먼저 만들고 2점 차를 낸 플레이어가 승리한다.
- 듀스 상황에서는 2점 차가 날 때까지 게임을 계속한다.
- 승리하면 플레이 화면 위에 승리 페이지를 띄운다.
- `RESTART` 버튼을 누르면 점수와 공 상태를 초기화하고 다시 플레이한다.

## 승리 규칙

기본값:

- `score_to_win`: `5`
- `score_win_margin`: `2`

승리 조건:

```text
max(P1 점수, P2 점수) >= score_to_win
abs(P1 점수 - P2 점수) >= score_win_margin
```

예시:

- `5:0`: 승리
- `5:3`: 승리
- `5:4`: 듀스 계열, 계속 진행
- `6:4`: 승리
- `7:6`: 계속 진행
- `8:6`: 승리

## 상태 흐름

기존 상태:

- `playing`: 랠리 진행
- `scored`: 득점 후 다음 랠리 대기

추가 상태:

- `game_over`: 승리 화면 표시, 공 물리 정지

흐름:

```text
playing
  -> 득점
  -> 승리 조건 미충족: scored
  -> 승리 조건 충족: game_over
```

## 다시하기 버튼

승리 화면에서 `RESTART` 버튼을 표시한다.

클릭 시 초기화할 값:

- `scores`
- `last_score_player`
- `last_hit_player`
- `last_hit_type`
- `consecutive_touch_player`
- `consecutive_touch_count`
- `hand_collision_cooldowns`
- `ball_was_on_floor`
- `rally_state`
- `reset_timer`
- `next_server`
- `winner`
- `ball` 위치와 속도

## 구현 계획

### 1. 설정 추가

`data/settings/ver4_volleyball.json`

```json
{
  "score_to_win": 5,
  "score_win_margin": 2
}
```

`Ver4VolleyballSettings`에 `score_win_margin`을 추가한다.

### 2. 승리 판정 함수 추가

```python
def _get_winner(self) -> str | None:
    ...
```

### 3. 득점 처리 수정

`_award_score()`에서 점수를 올린 후 승리 여부를 확인한다.

- 승리자 있음: `rally_state="game_over"`
- 승리자 없음: 기존처럼 `rally_state="scored"`

### 4. 승리 화면 추가

`_draw_game_over()` 추가.

표시 내용:

- `P1 WINS` 또는 `P2 WINS`
- 최종 점수
- `RESTART` 버튼
- `Q / ESC to quit`

### 5. 마우스 클릭 처리

`cv2.setMouseCallback()`으로 버튼 클릭을 받는다.

버튼 클릭 시:

```python
self._reset_game()
```

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- `5:0`, `5:1`, `5:2`, `5:3`에서 승리 화면이 뜨는지 확인한다.
- `5:4`에서는 승리하지 않고 계속 진행되는지 확인한다.
- `6:4`에서 승리 화면이 뜨는지 확인한다.
- `RESTART` 버튼 클릭 시 `0:0`으로 돌아가는지 확인한다.
- `Q` 또는 `ESC` 종료는 기존처럼 동작하는지 확인한다.

## 구현 기록

- `score_to_win`을 `5`로 변경했다.
- `score_win_margin`을 `2`로 추가했다.
- `_get_winner()`로 듀스 포함 승리 판정을 분리했다.
- 점수 획득 후 승리 조건을 만족하면 `rally_state="game_over"`로 전환한다.
- `game_over` 상태에서는 공 물리를 멈춘다.
- `_draw_game_over()`로 승리 페이지와 `RESTART` 버튼을 표시한다.
- `cv2.setMouseCallback()`으로 `RESTART` 버튼 클릭을 처리한다.
- `_reset_game()`으로 점수, 공, 랠리, 손 속도 기록, 터치 카운트, 스프라이트 상태를 초기화한다.

## 검증 기록

- 설정 로딩 확인: `score_to_win=5`, `score_win_margin=2`
- `4:4`: 승자 없음
- `5:4`: 승자 없음
- `6:4`: `P1` 승리
- `3:5`: `P2` 승리
- `RESTART` 로직 단독 검증: `game_over -> playing`, 점수 `0:0`, 공 초기 위치 복귀
