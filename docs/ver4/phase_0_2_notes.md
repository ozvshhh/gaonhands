# ver4 Phase 0-2 Notes

## 구현 범위

- `ver4` 전용 실행 스크립트 추가
- 웹캠 프레임 위에 배구 코트 표시
- 정지 상태의 공 표시
- 설정 파일 기반으로 코트/공 위치 조정

## 실행

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 설정 파일

파일: `/Users/dlgkdms4660/DEV/gaonHand/data/settings/ver4_volleyball.json`

주요 값:

- `court.floor_y`
- `court.ceiling_y`
- `court.net_x`
- `court.net_top_y`
- `court.net_width`
- `court.wall_padding`
- `ball.radius`
- `ball.start_x`
- `ball.start_y`

## 현재 의도된 제한

- 아직 공 물리는 없음
- 아직 손 추적은 없음
- 아직 충돌/득점은 없음

## 확인할 것

- 카메라 화면이 정상 표시되는지
- 코트 경계가 화면에 맞는지
- 네트 위치가 적절한지
- 공 위치와 크기가 적절한지
