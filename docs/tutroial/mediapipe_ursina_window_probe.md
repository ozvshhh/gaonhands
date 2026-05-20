# MediaPipe + Ursina Window Probe

## 목적

`Phase 4`의 흰 화면 원인이 `Ursina` 자체가 아니라 `MediaPipe` 초기화와 `Ursina` 창 생성의 조합인지 확인한다.

이 테스트는 아래 특징을 가진다.

- `MediaPipeHandTracker`는 실제로 생성한다
- `Ursina` 창도 실제로 생성한다
- 하지만 `OpenCV` 웹캠 오픈, 손 추적 루프, 게임 엔진, HUD 갱신은 제외한다

즉, "`MediaPipe`만 미리 초기화한 상태에서 `Ursina` 최소 큐브 창이 정상 렌더링되는가"를 본다.

## 실행 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
PYTHONPATH=src python scripts/debug_mediapipe_ursina_window.py
```

## 기대 결과

- 어두운 배경
- 파란 큐브 1개
- 5초 후 자동 종료

## 판정 기준

### 정상

- 파란 큐브가 정상 표시됨

의미:
- `MediaPipe` 초기화 자체는 `Ursina` 렌더링을 깨지 않음
- 그 경우 `Phase 4` 내부의 다른 요소가 범인

### 비정상

- 흰 화면
- 큐브 미표시
- 창 생성 불안정

의미:
- `MediaPipe` 초기화와 `Ursina` 렌더링이 macOS에서 충돌할 가능성이 큼
- 이 경우 `Phase 4`는 tracker 생성 시점 또는 프로세스 분리 전략을 고려해야 함
