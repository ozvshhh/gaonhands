# Ursina Clear Color Probe

## 목적

`Ursina/Panda3D` 창에서 배경색이 왜 흰색으로 보이는지 확인한다.

이 테스트는 아래 두 값을 동시에 적용한다.

- `window.color`
- `camera.clear_color`

즉, 어느 쪽이 실제 배경색에 영향을 주는지 확인하기 위한 최소 실험이다.

## 실행 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/debug_ursina_clear_color.py
```

## 기대 결과

- 어두운 남색 배경
- 파란 큐브
- 흰색 안내 텍스트
- 8초 후 자동 종료

## 판정 기준

### 정상

- 배경이 어둡게 보인다

의미:
- 배경색 설정 자체는 먹는다
- `Phase 4`의 다른 요소가 흰 배경처럼 보이게 만들고 있을 가능성이 높다

### 비정상

- 배경이 여전히 흰색이다

의미:
- 현재 macOS 환경에서 `window.color` 또는 `camera.clear_color`가 기대대로 동작하지 않는 문제일 수 있다
- 이 경우 배경색 대신 화면 뒤쪽 큰 plane 또는 skybox 스타일 우회 방식이 필요할 수 있다
