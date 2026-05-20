# v3_gatcha Step 1-4

## 구현 범위

- 엄지 포인트 표시
- 검지 포인트 표시
- 손가락 거리 표시
- pinch 상태 판정
- pinch 중심점 표시

## 실행 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver3_gatcha.py
```

## 확인 포인트

- 엄지와 검지 포인트가 각각 다른 색으로 보이는지
- 두 포인트 사이 선이 그려지는지
- 거리 값이 HUD에 표시되는지
- 손가락을 오므리면 `pinch=ON`
- 벌리면 `pinch=OFF`
- `pinch center`가 손가락 사이에 보이는지

## 설정 파일

- `/Users/dlgkdms4660/DEV/gaonHand/data/settings/ver3_gatcha.json`

조절 가능한 값:

- `pinch_start_threshold`
- `pinch_release_threshold`
- `max_num_hands`
- `show_tracking`
