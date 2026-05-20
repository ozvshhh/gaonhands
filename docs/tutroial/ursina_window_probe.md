# Ursina Window Probe

## 목적

`Phase 4` 전체 실행 전에, `Ursina/Panda3D` 창 생성 자체가 안정적인지 먼저 확인한다.

이 테스트는 아래 항목을 전부 제외한다.

- `OpenCV`
- 웹캠 오픈
- `MediaPipe`
- 손 추적
- 게임 엔진
- 충돌 판정

즉, 순수하게 "`Ursina` 창이 잘 뜨는가"만 확인하는 최소 테스트다.

## 실행 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/debug_ursina_window.py
```

## 기대 결과

- 어두운 배경의 작은 테스트 창이 뜬다
- 가운데 파란 큐브가 회전한다
- 5초 뒤 자동 종료된다
- 터미널에 아래와 비슷한 로그가 찍힌다

```text
window_probe:start
window_probe:create_app:start
window_probe:create_app:done
window_probe:window_configured
window_probe:entities_created
window_probe:app_run:start
window_probe:tick elapsed=0s
...
window_probe:auto_quit elapsed=5s
window_probe:app_run:done
```

## 판정 기준

### 정상

- 창이 뜬다
- 큐브가 보인다
- 5초 뒤 자동 종료된다

이 경우:
- `Ursina` 창 생성 자체는 정상이다
- 문제는 `Phase 4` 통합 흐름에 있을 가능성이 높다

### 비정상

- 창이 뜨지 않는다
- 창 생성 중 종료된다
- 흰 화면만 보인다
- `KeyboardInterrupt`, `segmentation fault`, `makeOutput()` 관련 오류가 난다

이 경우:
- `Phase 4` 이전에 `Ursina/Panda3D` 창 생성 환경 자체가 불안정한 상태다
- 이후에는 `Phase 4`가 아니라 `Ursina` 최소 재현 기준으로 디버깅해야 한다

## 다음 단계

1. 이 테스트가 정상인지 확인
2. 정상이라면 `Phase 4`에서 어떤 초기화 조합이 창 생성을 깨는지 다시 좁힌다
3. 비정상이라면 `Ursina` 최소 재현 기준으로 엔진 레벨 문제를 먼저 본다
