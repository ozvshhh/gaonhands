# Phase 16 4연속 터치 실점 규칙

## 목표

- 한 플레이어가 공을 4번 연속 터치하면 상대가 득점한다.
- 공이 상대편 벽에 닿으면 연속 터치 카운트를 초기화한다.
- 바닥 득점과 동일한 리셋 흐름을 사용해서 게임 상태가 꼬이지 않게 한다.

## 구현 내용

### 1. 연속 터치 상태 추가

`Ver4VolleyballGame`에 아래 상태를 추가했다.

- `consecutive_touch_player`: 현재 연속 터치 중인 플레이어
- `consecutive_touch_count`: 해당 플레이어의 연속 터치 횟수

다른 플레이어가 공을 치면 연속 터치 카운트는 `1`로 다시 시작한다.

### 2. 4연속 터치 판정

손과 공이 충돌할 때마다 `_register_player_touch()`를 호출한다.

- 같은 플레이어가 다시 치면 `count += 1`
- 다른 플레이어가 치면 `player` 변경 후 `count = 1`
- `count >= 4`이면 상대 플레이어에게 점수를 준다

예시:

- `P1 -> P1 -> P1 -> P1`: `P2` 득점
- `P2 -> P2 -> P2 -> P2`: `P1` 득점
- `P1 -> P1 -> P2`: 카운트가 `P2:1`로 리셋

### 3. 득점 처리 공통화

기존 바닥 득점과 4연속 터치 득점이 같은 `_award_score()`를 사용하게 정리했다.

공통 처리:

- 점수 증가
- 다음 서브 플레이어 지정
- `rally_state=scored`
- 공 정지
- 점수 사운드 재생
- 피드백 표시
- 로그 출력

### 4. 상대편 벽 접촉 리셋

공이 마지막 터치 플레이어 기준 상대편 벽에 닿으면 연속 터치 카운트를 초기화한다.

- `P1`의 상대편 벽: 오른쪽 벽
- `P2`의 상대편 벽: 왼쪽 벽

예시:

- `P1 -> P1 -> 오른쪽 벽`: 카운트 초기화
- `P2 -> P2 -> 왼쪽 벽`: 카운트 초기화

### 5. 랠리 리셋

`_reset_rally()`에서 연속 터치 상태를 초기화한다.

```python
consecutive_touch_player = None
consecutive_touch_count = 0
```

## 로그

터치마다 아래 로그가 찍힌다.

```text
ver4:touch_streak player=P1 count=2
```

4연속 터치 실점 시 아래 로그가 찍힌다.

```text
ver4:score player=P2 reason=P1_4_consecutive_touches
```

상대편 벽 접촉으로 카운트가 초기화되면 아래 로그가 찍힌다.

```text
ver4:touch_streak_reset reason=opponent_wall player=P1 count=2 wall=right
```

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 한 플레이어가 1번 터치하면 계속 진행되는지 확인한다.
- 한 플레이어가 2번 연속 터치하면 계속 진행되는지 확인한다.
- 한 플레이어가 3번 연속 터치해도 계속 진행되는지 확인한다.
- 한 플레이어가 4번 연속 터치하면 상대 점수가 올라가는지 확인한다.
- 한 플레이어가 연속 터치 중 상대편 벽에 공을 맞히면 터치 카운트가 초기화되는지 확인한다.
- 상대가 중간에 치면 연속 터치 카운트가 리셋되는지 확인한다.
- 득점 후 공이 정상적으로 리셋되는지 확인한다.
