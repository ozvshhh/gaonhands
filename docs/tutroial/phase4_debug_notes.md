# Phase 4 디버그 메모

## 현재 상황 해석

- `Phase 1`은 정상 동작함
- 따라서 `MediaPipe`, `OpenCV`, 웹캠 권한, 기본 손 추적 파이프라인은 살아있다고 볼 수 있음
- `Phase 4`에서 문제 가능성이 큰 부분은 아래 두 가지임
  - `Ursina`와 `OpenCV`를 같이 쓰는 실행 순서
  - 3D 창이 뜬 뒤 `cv2.VideoCapture()`를 다시 여는 시점

즉, 현재는 손 추적 자체보다 `3D 런타임 통합` 쪽을 의심하는 게 맞음

## 우선 결론

지금 로그상 치명적인 파이썬 예외로 죽은 것이 아니라, 카메라 오픈 구간에서 사용자가 `Ctrl+C`로 중단한 상태에 가깝다.

마지막 핵심 구간:

```text
with self.camera.open():
  ...
self._capture = cv2.VideoCapture(self.camera_index)
KeyboardInterrupt
```

이건 보통 아래 의미다.

- 프로그램은 3D 초기화까지 어느 정도 진행함
- 카메라를 여는 단계에서 대기 중이었음
- 사용자가 중단함

## 디버깅 목표

아래를 분리해서 확인해야 한다.

1. `Ursina` 창만 뜨는가
2. `Phase 4`에서 카메라를 열 수 있는가
3. 카메라 프레임이 실제로 들어오는가
4. 손 좌표가 3D 좌표로 매핑되는가
5. 큐브 충돌 이벤트가 발생하는가

## 추천 디버깅 순서

## 1단계. 카메라 오픈 시점 확인

가장 먼저 확인할 것:

- `Phase 4`를 실행했을 때 멈춘 것처럼 보여도 바로 `Ctrl+C`를 누르지 말고 5초에서 10초 정도 기다려본다.

이유:

- `Ursina`와 `MediaPipe` 초기화 뒤 카메라 오픈이 순간적으로 늦을 수 있음
- 실제로는 죽은 게 아니라 대기 상태일 가능성이 있음

## 2단계. 창이 먼저 뜨는지 확인

확인 질문:

- 3D 창이 실제로 화면에 떴는가
- 파란 큐브가 보였는가

판단:

- 창과 큐브가 보이면 `Ursina` 초기화는 성공
- 이 경우 문제는 카메라 또는 업데이트 루프 쪽

## 3단계. 카메라 단독 재확인

이미 `Phase 1`이 된다고 했으므로 카메라 자체는 열리는 상태다.
그래도 비교를 위해 아래를 다시 실행한다.

```bash
python scripts/run_phase1.py
```

체크:

- 손 추적 정상
- 카메라 프레임 정상

의미:

- 이게 되면 `Phase 4` 문제는 카메라 권한 문제가 아니라 통합 구조 문제일 가능성이 큼

## 4단계. 실행 순서 의심

현재 `Phase 4`는 대략 이런 순서다.

1. `Ursina` 앱 생성
2. 3D 오브젝트 생성
3. `with self.camera.open():`
4. `app.run()`

이 구조에서는 `Ursina` 쪽 그래픽 초기화 뒤 `OpenCV`가 카메라를 여는 과정에서 충돌 또는 지연이 생길 수 있다.

따라서 다음과 같은 가설을 세울 수 있다.

- 가설 A: 카메라를 먼저 열면 정상
- 가설 B: `Ursina`를 먼저 열면 카메라 오픈이 지연되거나 막힘

이건 가장 유력한 디버그 포인트다.

## 5단계. 로그를 더 촘촘히 넣어서 확인

추천 로그 포인트:

- `CubeCollisionGame.__init__()` 시작/끝
- `run()` 시작 직후
- `Ursina` 앱 생성 직후
- `with self.camera.open()` 진입 직전
- `self.camera.open()` 성공 직후
- 첫 `tick()` 호출 직후
- 첫 손 감지 성공 시점

예시 로그 메시지:

```python
LOGGER.info("phase4 boot start")
LOGGER.info("ursina initialized")
LOGGER.info("opening camera")
LOGGER.info("camera opened")
LOGGER.info("first frame received")
LOGGER.info("first hand detected")
```

이렇게 하면 어디서 멈추는지 바로 보인다.

## 6단계. 카메라를 먼저 열도록 바꿔서 비교

가장 추천하는 실제 디버그 방법:

- `Phase 4`에서 카메라를 먼저 열고
- 첫 프레임을 한 장 읽은 뒤
- 그 다음 `Ursina` 씬을 시작하도록 바꿔본다

이유:

- 문제 지점을 더 명확하게 분리할 수 있음
- `cv2.VideoCapture()`가 정말 막히는지, 아니면 3D 초기화 후에만 막히는지 확인 가능

## 7단계. 최소 3D 테스트로 축소

다음 단계로 더 확실히 분리할 수 있다.

### 테스트 A

`Ursina` 창만 띄우고 카메라는 사용하지 않음

확인:

- 창이 안정적으로 뜨는가
- 큐브가 보이는가

### 테스트 B

카메라는 열지만 `MediaPipe` 없이 단순 `cv2.VideoCapture()`만 시도

확인:

- `Ursina + OpenCV` 조합 자체 문제인지 확인 가능

### 테스트 C

카메라와 `MediaPipe`까지만 돌리고 `Ursina`는 끔

확인:

- 기존 `Phase 1`과 동일 기준 비교

이렇게 하면 어느 계층에서 문제가 생기는지 명확해진다.

## 8단계. 3D 매핑은 나중에 본다

지금 단계에서는 `z` 매핑이나 충돌 수치 튜닝보다 먼저 아래를 확인해야 한다.

1. 창이 뜨는가
2. 카메라가 열리는가
3. 프레임이 들어오는가
4. 손이 감지되는가

그 다음에야:

- 손 구체 위치가 자연스러운가
- 큐브에 닿는가
- 충돌 이벤트가 발생하는가

순서가 중요하다.

## 추천 체크리스트

`Phase 4` 실행 시 아래를 순서대로 체크:

- 3D 창이 뜨는가
- 큐브가 보이는가
- 프로그램이 즉시 죽는가, 아니면 대기하는가
- 카메라를 여는 직전 로그가 찍히는가
- 카메라를 연 뒤 로그가 찍히는가
- 첫 프레임 로그가 찍히는가
- 첫 손 감지 로그가 찍히는가
- 손 구체가 보이는가
- 큐브 색이 바뀌는가
- 터미널에 `target_enter` 로그가 찍히는가

## 가장 가능성 높은 원인

현재 상황만 보면 우선순위는 이렇다.

1. `Ursina` 초기화 후 `cv2.VideoCapture()` 호출 순서 문제
2. 카메라 오픈이 느린데 너무 빨리 중단한 경우
3. `Ursina + OpenCV` 조합에서 macOS 쪽 리소스 초기화 지연

카메라 권한 문제 가능성은 `Phase 1`이 잘 되므로 상대적으로 낮다.

## 추천 다음 조치

가장 실용적인 다음 작업:

1. `Phase 4`에 부트 로그 추가
2. 카메라를 먼저 여는 방식으로 실행 순서 변경
3. 필요하면 `Ursina only` / `Ursina + camera only` 최소 테스트 스크립트 추가

이 순서로 가면 어디서 막히는지 빠르게 좁힐 수 있다.

## 현재 추가된 디버그 로그

이제 `Phase 4` 실행 시 아래 로그들이 순서대로 보여야 한다.

```text
phase4:init:start
phase4:init:settings_loaded
phase4:init:webcam_stream_created
phase4:init:mediapipe_tracker_created
phase4:init:sound_player_created
phase4:init:done
phase4:run:start
phase4:run:logging_configured
phase4:run:creating_ursina_app
phase4:run:ursina_app_created
phase4:run:camera_configured
phase4:run:scene_background_created
phase4:run:cube_created
phase4:run:hand_markers_created
phase4:run:hud_created
phase4:run:opening_camera
phase4:run:camera_opened
phase4:run:runtime_controller_created
phase4:run:app_run_start
phase4:tick:first_frame_received
phase4:tick:first_hand_detected
phase4:tick:first_3d_point
phase4:tick:first_target_enter
```

## 디버그 실행 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_phase4.py
```

## 내가 확인하고 싶은 로그

다시 실행한 뒤 아래 중 어디까지 나오는지 그대로 보내주면 된다.

- `phase4:run:opening_camera` 까지만 나오고 멈춤
- `phase4:run:camera_opened` 까지는 나오는데 이후 멈춤
- `phase4:tick:first_frame_received` 까지는 나오는데 손 감지가 안 됨
- `phase4:tick:first_hand_detected` 까지는 나오는데 큐브 충돌이 안 남

이렇게 끊기는 지점을 알면 다음 수정 방향을 바로 정할 수 있다.

## 추가 최소 재현 테스트

### 테스트 1. OpenCV 카메라만 열기

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/debug_camera_open.py
```

정상 기대:

- `capture object created`
- `isOpened=True`
- `read_ok=True`

### 테스트 2. Ursina import 후 카메라 열기

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/debug_ursina_then_camera.py
```

판단 기준:

- 테스트 1은 되는데 테스트 2가 멈추면
  - `ursina` import 또는 그 하위 의존성과 카메라 오픈 조합 문제일 가능성이 큼
- 둘 다 되면
  - `Phase 4` 본 코드의 실행 순서나 추가 초기화 로직을 더 봐야 함

### 테스트 3. MediaPipe Hands 생성 후 카메라 열기

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
PYTHONPATH=src python scripts/debug_mediapipe_then_camera.py
```

### 테스트 4. MediaPipe Hands 생성 후 Ursina import, 그 다음 카메라 열기

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
PYTHONPATH=src python scripts/debug_mediapipe_ursina_then_camera.py
```

판단 기준:

- 테스트 3에서 멈추면
  - `MediaPipe Hands` 생성 상태와 카메라 오픈 조합 문제 가능성이 큼
- 테스트 3은 되는데 테스트 4에서 멈추면
  - `MediaPipe -> Ursina -> camera` 순서 조합 문제가 유력함

### 테스트 5. 실제 Phase 4 스택 생성 후 카메라 열기

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/debug_phase4_stack_then_camera.py
```

### 테스트 6. 실제 Phase 4 스택 생성 후 Ursina import, 그 다음 카메라 열기

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/debug_phase4_stack_ursina_then_camera.py
```

판단 기준:

- 테스트 5에서 멈추면
  - `CubeCollisionGame` 생성 과정에 포함된 스택 중 하나가 카메라 오픈과 충돌하는 것
- 테스트 5는 되는데 테스트 6에서 멈추면
  - `실제 Phase 4 객체 상태 + ursina import` 조합이 문제

## 현재까지 확인된 원인

디버그 결과, 아래 현상이 재현되었다.

- `CubeCollisionGame` 생성 후 바로 카메라 오픈: 멈춤
- `ursina`를 먼저 import 한 뒤 `CubeCollisionGame` 생성 후 카메라 오픈: 정상

즉, 현재 macOS 환경에서는 `Phase 4`에서 `Ursina/Panda3D` 관련 import가 `CubeCollisionGame` 생성보다 먼저 일어나야 카메라 오픈이 정상 동작하는 순서 의존성이 있다.

그래서 현재 코드는 `run_phase4()`에서 `ursina`를 먼저 import 하도록 수정했다.
