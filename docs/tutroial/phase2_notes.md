# Phase 2 안정화 메모

## 추가된 항목

- `cooldown` 기반 진입 이벤트 안정화
- 타겟 사각형 설정 분리
- 다중 포인트 `enter/stay/exit` 상태 관리
- 점수와 총 히트 수 분리
- 디버그 정보 확장

## 설정 파일

- `data/settings/rectangle_game.json`

주요 설정:

- `max_num_hands`
- `cooldown_seconds`
- `show_hand_summaries`
- `target.x`
- `target.y`
- `target.width`
- `target.height`

## 이벤트 의미

- `entered_indices`
  - 바깥에서 안으로 새로 들어온 포인트
- `inside_indices`
  - 현재 타겟 안에 있는 포인트
- `stayed_indices`
  - 이전 프레임에도 안에 있었고 현재도 안에 있는 포인트
- `exited_indices`
  - 이전 프레임에는 안에 있었지만 현재는 밖으로 나온 포인트
- `cooldown_blocked_indices`
  - 안으로 들어왔지만 cooldown 때문에 이번 프레임에는 무시된 포인트

## 현재 안정화 방식

- `enter` 이벤트만 점수와 사운드에 반영
- 같은 포인트가 빠르게 경계선을 넘나들어도 `cooldown_seconds` 동안 재트리거 차단
- 화면에 `Inside`, `Stay`, `Cooldown` 개수를 표시

## 실행

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_phase1.py
```
