# frame_optimization_plan

## 목표

`ver4` 배구 게임의 FPS를 안정화한다.

우선 목표:

- 기본 플레이 중 `20 FPS` 이상 유지
- 손 추적 지연감 감소
- 이미지 스프라이트를 켜도 플레이 가능한 수준 유지
- 최적화 옵션을 설정 파일에서 조절 가능하게 만들기

장기 목표:

- MacBook Air M2 기준 `24~30 FPS` 근처까지 개선
- 디버그/고화질/성능 모드를 분리

## 현재 구조

실행 파일:

```text
scripts/run_ver4_volleyball.py
```

핵심 코드:

```text
src/gaon_hand/game/ver4_volleyball.py
src/gaon_hand/tracking/hand_tracker.py
src/gaon_hand/camera/webcam.py
src/gaon_hand/render/sprites.py
data/settings/ver4_volleyball.json
```

현재 루프 흐름:

1. 카메라에서 원본 프레임 읽기
2. `MediaPipe`로 손 추적
3. 손 요약값 계산
4. 공 물리 업데이트
5. 코트, 점수판, 손 이미지, 공, 피드백, 승리 화면 렌더링
6. `cv2.imshow` 출력

## 병목 후보

### 1. 카메라 입력 해상도

현재 로그 기준 카메라 프레임은 `1920x1080`으로 들어오는 경우가 많다.

문제:

- `MediaPipe`가 큰 이미지를 그대로 처리한다.
- `frame.copy()`와 렌더링 비용이 커진다.
- 스프라이트 합성 ROI도 커질 가능성이 있다.

가장 효과가 큰 최적화 후보:

- 카메라 입력 해상도를 `1280x720` 또는 `960x540`으로 낮춘다.
- 게임 좌표계도 낮춘 해상도 기준으로 맞춘다.

### 2. MediaPipe 추론 비용

현재 `MediaPipeHandTracker` 설정:

```python
model_complexity=1
max_num_hands=2
min_detection_confidence=0.6
min_tracking_confidence=0.6
```

문제:

- `model_complexity=1`은 품질은 좋지만 무겁다.
- 매 프레임 추론하면 전체 FPS가 `MediaPipe` 속도에 묶인다.

최적화 후보:

- `model_complexity=0` 옵션 추가
- 추적용 다운스케일 프레임 사용
- 매 프레임 추론 대신 `N`프레임마다 추론하고 중간 프레임은 이전 손 위치 사용

주의:

- 추론 간격을 너무 키우면 손 반응성이 떨어진다.
- 배구 게임은 빠른 충돌 판정이 중요하므로 `skip` 방식은 마지막 단계에서만 적용한다.

### 3. 스프라이트 합성 비용

현재 `SpriteRenderer`는 resize 결과를 캐싱한다.

이미 적용된 최적화:

- 같은 이미지, 같은 크기, 같은 반전 조건이면 `cv2.resize()` 재사용
- SVG 내부 PNG는 최초 1회만 로드

남은 문제:

- 매 프레임 alpha blending이 `float32` 변환을 사용한다.
- 플레이어 2명에 대해 매 프레임 이미지 합성이 발생한다.
- 이미지 크기 `192x192`는 품질은 좋지만 비용이 있다.

최적화 후보:

- sprite 크기를 성능 모드에서 `160x160` 또는 `144x144`로 줄인다.
- `float32` 대신 `uint16` 또는 정수 기반 alpha blending 검토
- 손이 없을 때 스프라이트 렌더링 생략
- 상태가 `base`이고 손 이동량이 작을 때 이전 합성 결과 재사용은 복잡하므로 후순위

### 4. 렌더링 비용

현재 매 프레임 그리는 요소:

- 코트 배경 overlay
- 코트 라인
- 점수판
- 손 이미지
- 공
- 피드백 텍스트
- HUD
- 승리 화면

문제:

- `_draw_court()`에서 `overlay = frame.copy()`와 `cv2.addWeighted()`가 매 프레임 발생한다.
- 점수판과 코트는 대부분 정적 요소라 매 프레임 새로 계산할 필요가 작다.

최적화 후보:

- 정적 코트 overlay를 캐싱한다.
- 점수판은 점수 변경 시에만 캐시 갱신한다.
- 기본 모드에서는 debug HUD를 완전히 끈다.
- 텍스트 렌더링 수를 줄인다.

### 5. 사운드 재생

현재 `sounddevice`로 이벤트마다 `sd.play()`를 호출한다.

문제 가능성:

- 아주 짧은 간격으로 `net`, `wall`, `hit`이 겹치면 오디오 호출 비용과 끊김이 생길 수 있다.

이미 적용된 완화:

- `net`, `wall`에 cooldown 적용

추가 후보:

- 사운드 이벤트를 큐에 넣고 같은 프레임에는 하나만 재생
- `hit`도 짧은 cooldown 적용 검토

## 최적화 개발 단계

### Phase O1. FPS 계측 강화

목표:

- 어느 단계가 느린지 숫자로 확인한다.

작업:

- 루프 구간별 시간 측정 추가
- 측정 구간:
  - `camera_read`
  - `tracking`
  - `hand_summary`
  - `physics`
  - `render`
  - `imshow_wait`
- `show_debug_hud=true`일 때만 표시
- 120프레임마다 평균 로그 출력

완료 기준:

- 실행 로그에서 어떤 구간이 FPS를 가장 많이 잡아먹는지 확인 가능

예상 효과:

- 직접 FPS 개선은 없지만 이후 수정 방향이 명확해진다.

### Phase O2. 카메라 해상도 설정 추가

목표:

- 입력 해상도를 낮춰 전체 처리량을 줄인다.

작업:

- `data/settings/ver4_volleyball.json`에 카메라 설정 추가

예시:

```json
{
  "camera": {
    "width": 1280,
    "height": 720,
    "fps": 30
  }
}
```

- `WebcamStream.open()`에서 `cv2.CAP_PROP_FRAME_WIDTH`, `cv2.CAP_PROP_FRAME_HEIGHT`, `cv2.CAP_PROP_FPS` 적용
- 실제 적용된 해상도를 로그로 출력

완료 기준:

- 실행 시 프레임 shape가 `720x1280` 근처로 들어온다.
- 손 추적과 게임 좌표가 정상 작동한다.

예상 효과:

- 가장 큰 FPS 개선 가능성
- 렌더링과 MediaPipe 비용 동시 감소

리스크:

- 기존 좌표 설정값이 `1920x1080` 기준이면 코트 위치가 어긋날 수 있다.
- 필요하면 코트/플레이어 split 설정도 `1280x720` 기준으로 재튜닝해야 한다.

### Phase O3. MediaPipe 경량 모드 추가

목표:

- 손 추적 비용을 줄인다.

작업:

- `MediaPipeHandTracker`에 설정값 주입
- `model_complexity`를 설정 가능하게 변경
- 기본 성능 모드에서는 `model_complexity=0`
- confidence 값도 설정으로 분리

예시:

```json
{
  "tracking": {
    "model_complexity": 0,
    "min_detection_confidence": 0.55,
    "min_tracking_confidence": 0.55
  }
}
```

완료 기준:

- `model_complexity=0`으로 실행 가능
- 손 판정이 크게 불안정해지지 않음

예상 효과:

- MediaPipe 추론 시간 감소

리스크:

- 빠른 손 움직임에서 검출이 불안정해질 수 있다.

### Phase O4. 추적용 다운스케일 프레임 도입

목표:

- 화면 출력은 유지하되 손 추적만 작은 프레임으로 수행한다.

작업:

- `tracking_scale` 설정 추가
- 예: `tracking_scale=0.5`
- MediaPipe에는 축소 프레임 전달
- landmark 좌표를 원본 프레임 좌표로 다시 변환

완료 기준:

- 출력 화면은 기존 크기 유지
- 손 좌표와 충돌 판정이 원본 화면에서 맞음

예상 효과:

- 카메라 출력 해상도를 유지하고 싶을 때 유용

리스크:

- 좌표 변환 실수 시 손 판정 위치가 틀어진다.
- Phase O2보다 구현 리스크가 높다.

권장:

- O2가 충분하면 O4는 하지 않는다.

### Phase O5. 정적 렌더링 캐시

목표:

- 매 프레임 반복되는 코트 렌더링 비용을 줄인다.

작업:

- 코트 라인과 반투명 영역을 frame 크기별로 캐시
- 설정 또는 프레임 크기가 바뀌면 캐시 재생성
- `_draw_court()`에서 매번 `frame.copy()`하지 않도록 구조 변경

완료 기준:

- 코트 표시가 동일하게 보임
- render 구간 시간이 감소

예상 효과:

- 중간 정도의 렌더링 비용 감소

리스크:

- 카메라 화면 위에 코트 overlay를 합성하는 구조라 완전한 캐싱은 제한적이다.
- 그래도 라인/마스크 계산을 줄일 수 있다.

### Phase O6. 스프라이트 성능 모드

목표:

- 손 캐릭터 이미지 때문에 FPS가 낮아지는 문제를 완화한다.

작업:

- 설정에 `performance_sprite_size` 또는 기존 `width`, `height` 튜닝
- 성능 모드 프리셋:
  - `width=160`
  - `height=160`
- alpha blending 최적화 검토
- 손이 화면 밖에 가까우면 조기 return 유지

완료 기준:

- 캐릭터를 켜도 FPS 하락이 줄어듦
- 이미지가 너무 작아져 플레이 감각을 해치지 않음

예상 효과:

- 캐릭터 이미지가 원인일 때 효과 큼

### Phase O7. 사운드 이벤트 정리

목표:

- 사운드 호출이 잦은 상황에서도 프레임이 흔들리지 않게 한다.

작업:

- `hit`, `net`, `wall` 사운드 cooldown 조정
- 같은 프레임에 여러 사운드가 발생하면 우선순위 높은 사운드만 재생
- 우선순위:
  - `win`
  - `score`, `fault`, `deuce`, `match_point`
  - `strike`, `toss`
  - `hit`
  - `net`, `wall`

완료 기준:

- 빠른 랠리에서 소리가 과하게 겹치지 않음
- FPS가 사운드 이벤트에 크게 흔들리지 않음

### Phase O8. 옵션 프리셋 추가

목표:

- 플레이/디버그/고화질 모드를 쉽게 전환한다.

프리셋:

```text
performance
balanced
quality
debug
```

권장 기본값:

- `balanced`

각 모드:

- `performance`: 낮은 해상도, 작은 스프라이트, debug off
- `balanced`: 1280x720, sprite 160~192, sound on
- `quality`: 높은 해상도, 큰 스프라이트
- `debug`: HUD와 계측 표시 on

완료 기준:

- 설정 하나만 바꾸면 성능 모드 전환 가능

## 우선순위

가장 먼저 할 작업:

1. Phase O1. FPS 계측 강화
2. Phase O2. 카메라 해상도 설정 추가
3. Phase O3. MediaPipe 경량 모드 추가

이유:

- O1로 병목을 확인한다.
- O2는 가장 효과가 클 가능성이 높고 구현 리스크가 낮다.
- O3는 MediaPipe 비용을 직접 줄인다.

후순위:

4. Phase O6. 스프라이트 성능 모드
5. Phase O5. 정적 렌더링 캐시
6. Phase O7. 사운드 이벤트 정리
7. Phase O8. 옵션 프리셋 추가

## 권장 첫 패치 범위

첫 패치는 너무 크게 하지 않는다.

권장 구현:

- 구간별 시간 측정 추가
- 평균 FPS/구간별 ms 로그 출력
- 설정에 카메라 해상도 추가
- `WebcamStream`에 해상도 적용

첫 패치에서 하지 말 것:

- 추적 다운스케일 좌표 변환
- 렌더링 캐시 대규모 구조 변경
- 이벤트 루프 리팩터링

## 테스트 방법

### 기본 테스트

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

확인:

- 손 추적이 정상인지
- 공 충돌 위치가 어긋나지 않는지
- FPS가 이전보다 나아졌는지
- 사운드가 정상인지

### 설정 비교 테스트

테스트 1:

```text
camera 1920x1080
```

테스트 2:

```text
camera 1280x720
```

테스트 3:

```text
camera 960x540
```

비교 항목:

- 평균 FPS
- 손 반응성
- 충돌 정확도
- 화면 품질

## 성공 기준

1차 성공:

- FPS가 체감 가능하게 상승
- 공/손 충돌 판정이 유지됨
- 게임 속도가 끊기지 않음

2차 성공:

- `balanced` 기본 설정에서 안정적으로 플레이 가능
- `debug`를 켰을 때 병목 구간 확인 가능

실패 기준:

- FPS는 올랐지만 손 판정이 크게 밀림
- 공 충돌 위치가 화면과 어긋남
- 설정이 복잡해져 튜닝이 어려워짐

## 현재 추천 결론

지금은 `3D`가 아니라 `OpenCV 2D` 구조이므로, 가장 현실적인 최적화는 렌더링 트릭보다 입력 해상도와 `MediaPipe` 비용을 줄이는 것이다.

따라서 다음 개발은 `Phase O1 + O2`를 먼저 진행하는 것이 좋다.

## 구현 기록

### 2026-05-05 Phase O1 + O2 적용

적용 범위:

- 구간별 성능 계측 추가
- 카메라 해상도/FPS 설정 추가
- 기본 게임 설정을 `1280x720` 기준으로 조정

변경 파일:

```text
src/gaon_hand/game/ver4_volleyball.py
src/gaon_hand/camera/webcam.py
src/gaon_hand/config/settings.py
data/settings/ver4_volleyball.json
```

성능 계측 구간:

```text
camera_read
tracking
hand_summary
physics
render
imshow_wait
frame_total
```

로그 예시:

```text
ver4:perf avg_ms camera=... tracking=... summary=... physics=... render=... imshow=... total=...
```

로그 주기:

- 120프레임마다 평균값 출력

디버그 HUD:

- `show_debug_hud=true` 또는 실행 중 `d` 키를 누르면 최근 평균 성능 수치가 화면에 표시된다.

카메라 설정:

```json
{
  "camera": {
    "width": 1280,
    "height": 720,
    "fps": 30
  }
}
```

좌표 조정:

- 기존 `1920x1080` 기준 좌표를 `1280x720` 기준으로 축소했다.
- `player_split_x`: `960` -> `640`
- `hand_hit_radius`: `96` -> `64`
- sprite size: `192x192` -> `128x128`
- court/ball 좌표와 속도도 같은 비율로 조정했다.

주의:

- 카메라가 요청 해상도를 무시하면 실제 해상도는 로그의 `ver4:camera_opened`에서 확인해야 한다.
- 만약 실제 해상도가 `1280x720`이 아니면 코트 위치가 어긋날 수 있다.
- 이 경우 `data/settings/ver4_volleyball.json`의 `camera`, `court`, `ball`, `player_split_x`를 같은 기준으로 다시 맞춰야 한다.

### 2026-05-05 Phase O3 적용

적용 범위:

- `MediaPipeHandTracker`의 추적 품질/성능 옵션을 설정 파일로 분리
- 기본 추적 모드를 경량화

변경 파일:

```text
src/gaon_hand/tracking/hand_tracker.py
src/gaon_hand/config/settings.py
src/gaon_hand/game/ver4_volleyball.py
data/settings/ver4_volleyball.json
```

추가 설정:

```json
{
  "tracking": {
    "model_complexity": 0,
    "min_detection_confidence": 0.55,
    "min_tracking_confidence": 0.55
  }
}
```

의도:

- `model_complexity=0`으로 손 추적 추론 비용을 낮춘다.
- confidence 값을 `0.55`로 낮춰 검출 실패 빈도를 줄인다.
- 손 추적이 흔들리면 설정만 바꿔 되돌릴 수 있다.

튜닝 가이드:

- 손 인식이 불안정하면 `min_detection_confidence`, `min_tracking_confidence`를 `0.6`으로 올린다.
- 손 모양 품질이 부족하면 `model_complexity`를 `1`로 되돌린다.
- FPS가 여전히 부족하면 다음 단계는 `tracking_scale` 기반 다운스케일 추적이다.
