# v3_gatcha Step 9-13 Notes

## 이번 단계 목표

- 드롭 후 캐릭터가 아래로 떨어진다
- 바닥선과 성공 영역을 표시한다
- 성공 영역에서 일정 프레임 안정적으로 멈추면 성공 상태로 고정한다

## 실행

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver3_gatcha.py
```

## 현재 화면에서 확인할 것

- pinch 해제 후 `gaoni`가 아래로 떨어지는지
- 하단의 `SUCCESS ZONE` 사각형이 보이는지
- 캐릭터가 영역 안에서 멈추면 `plush_state=success`로 바뀌는지
- 성공 후 다시 grab되지 않는지

## 주요 설정값

파일: `/Users/dlgkdms4660/DEV/gaonHand/data/settings/ver3_gatcha.json`

- `floor_y`
- `fall_speed`
- `success_zone`
- `stable_frames_required`
- `stable_movement_threshold`
