# ver2_2D Phase A

## 구현 범위

- 카메라 화면을 그대로 배경으로 사용
- 손 추적 입력은 `index fingertip`
- 2D 타겟 영역과 충돌 판정
- 점수, 히트 수, `cooldown` 상태 표시
- 효과음 재생
- 기본 HUD 오버레이

## 실행 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver2_2d.py
```

## 기본 조작

- `Q` 또는 `Esc`: 종료
- `S`: 현재 프레임 저장

## 설정 파일

- `/Users/dlgkdms4660/DEV/gaonHand/data/settings/ver2_2d.json`

조절 가능한 값:

- `window_name`
- `max_num_hands`
- `cooldown_seconds`
- `show_hand_summaries`
- `target.x`
- `target.y`
- `target.width`
- `target.height`

## 현재 완료 기준

- 카메라 화면 위에 2D 타겟이 보임
- 손 추적 점이 표시됨
- 타겟 진입 시 점수와 사운드가 동작함
- `cooldown`이 유지됨

## 다음 단계

- PNG 이미지 타겟 도입
- 배경/UI 이미지 레이어 추가
- 다중 타겟 및 타이머 추가
