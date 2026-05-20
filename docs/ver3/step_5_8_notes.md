# v3_gatcha Step 5-8 Notes

## 이번 단계 목표

- `gaoni.png`를 화면에 고정 표시한다
- `pinch start`가 캐릭터 영역 안에서 발생하면 집기 상태로 진입한다
- 집은 동안 캐릭터가 `pinch center`를 따라 이동한다
- `pinch release` 또는 손 추적 상실 시 캐릭터를 놓는다

## 실행

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver3_gatcha.py
```

## 현재 화면에서 확인할 것

- `gaoni` 캐릭터 PNG가 화면에 보이는지
- 캐릭터 위에서 `pinch` 하면 `plush_state=grabbed`로 바뀌는지
- 잡은 상태에서 손을 움직이면 캐릭터가 따라오는지
- 손가락을 벌리면 캐릭터가 현재 위치에 놓이는지

## 현재 의도된 제한

- 아직 낙하 없음
- 아직 성공 영역 없음
- 아직 절단 제스처 없음
- 아직 경품 추첨 없음

## 다음 단계

- Step 9~13
  - 드롭 후 낙하
  - 안정 위치 판정
  - 성공 영역
  - 성공 상태 고정
