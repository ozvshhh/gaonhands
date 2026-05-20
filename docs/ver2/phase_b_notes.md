# ver2_2D Phase B

## 구현 범위

- `gaoni.png`를 실제 타겟 이미지로 사용
- 카메라 화면 위에 PNG를 직접 합성
- 충돌 판정은 기존 `bounding box` 유지
- 손 포인트, 점수, `cooldown`, 효과음 유지

## 사용 리소스

- `/Users/dlgkdms4660/DEV/gaonHand/assets/images/characters/gaoni.png`

## 실행 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver2_2d.py
```

## 현재 구조

- 배경: 웹캠 화면
- 타겟: `gaoni.png`
- 입력: 검지 끝점
- 충돌: 타겟 영역 진입
- 반응: 점수 증가 + 효과음 + HUD 갱신

## 다음 단계

- 다중 PNG 타겟 지원
- 타겟별 점수 규칙
- 등장/이동 패턴
- 캐릭터 상태 이미지 분리
