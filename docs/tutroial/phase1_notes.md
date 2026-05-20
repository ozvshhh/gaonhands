# Phase 1 실행 메모

## 기능

- 검지 끝점 추적
- 2D 사각형 타겟 표시
- 사각형 진입 시 `sounddevice` 기반 효과음 재생
- 사각형 진입 시 콘솔 로그 출력
- `q` 종료
- `s` 현재 프레임 저장

## 실행

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_phase1.py
```

## 현재 규칙

- 최대 6개 손의 검지 끝점을 추적
- 각 검지 끝점이 타겟 사각형 안으로 들어가는 순간만 이벤트 발생
- 사각형 안에 계속 머무르는 동안은 추가 이벤트가 발생하지 않음

## 설정 파일

- `data/settings/rectangle_game.json`

수정 가능한 값:

- `max_num_hands`
- `cooldown_seconds`
- `show_hand_summaries`
- `target.x`
- `target.y`
- `target.width`
- `target.height`
