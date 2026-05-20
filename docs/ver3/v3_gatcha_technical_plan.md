# v3_gatcha 기술 설계

## 문서 목적

이 문서는 `v3_gatcha`를 구현할 때 사용할 라이브러리, 역할 분리, 게임 이벤트 루프 구조, 상태 전이 방식, 기술적 선택 이유를 자세히 정리한 문서다.

즉, "`무엇을 만들지`"보다 "`어떻게 만들지`"에 집중한 기술 기획서다.

## 결론 요약

`v3_gatcha`는 아래 조합으로 가는 것이 가장 적합하다.

- 손 추적: `MediaPipe`
- 카메라 입력/렌더링: `OpenCV`
- 수치 연산/거리 계산: `NumPy`
- 사운드 재생: 현재 프로젝트의 `SoundPlayer`
- 게임 상태 관리: 프로젝트 내부 모듈
- 이미지 렌더링: 현재 프로젝트의 `SpriteRenderer`

핵심 방향은 이렇다.

- 별도 게임 엔진은 사용하지 않는다
- `OpenCV` 프레임이 곧 게임 캔버스 역할을 한다
- 입력 -> 상태 갱신 -> 렌더링 -> 오디오 순서의 고정 루프를 사용한다

## 라이브러리 선택

### 1. `OpenCV`

역할:

- 웹캠 프레임 읽기
- 프레임 위에 게임 오브젝트 그리기
- HUD/디버그 텍스트 그리기
- 키 입력 처리
- 최종 화면 출력

선정 이유:

- 현재 프로젝트에서 이미 안정적으로 사용 중
- 카메라 기반 인터랙션과 가장 잘 맞음
- 2D 오버레이에 충분히 강력함
- 별도 렌더링 엔진보다 디버깅이 쉬움

`v3_gatcha`에서의 위치:

- 최종 렌더러
- 메인 루프 화면 출력 담당

### 2. `MediaPipe`

역할:

- 손 랜드마크 추적
- `thumb tip`, `index tip` 좌표 추출
- 손 제스처 기반 입력값 생성의 기반

선정 이유:

- 현재 코드에서 이미 사용 중
- 엄지/검지 거리 측정에 필요한 포인트가 안정적으로 제공됨
- pinch 입력 구현에 적합

`v3_gatcha`에서의 위치:

- 입력 추적 계층

### 3. `NumPy`

역할:

- 거리 계산
- 벡터 연산
- 위치/속도/이동량 계산
- 궤적 분석

선정 이유:

- `pinch distance`, `swipe velocity`, `stable detection`에 유용
- 프레임 단위 수치 계산을 간단히 처리 가능

`v3_gatcha`에서의 위치:

- 입력 분석 및 물리 근사 계산 계층

### 4. 현재 프로젝트의 `SoundPlayer`

역할:

- 집기 성공
- 드롭 실패
- 뽑기 성공
- 절단
- 경품 추첨

선정 이유:

- 이미 프로젝트에 존재
- 현재 수준의 간단한 효과음은 별도 오디오 엔진 없이 충분

`v3_gatcha`에서의 위치:

- 이벤트 반응 계층

### 5. 현재 프로젝트의 `SpriteRenderer`

역할:

- 캐릭터 PNG 렌더링
- 반쪽 이미지 렌더링
- 경품 아이콘 렌더링
- UI 이미지 렌더링

선정 이유:

- `ver2_2D Phase B`에서 이미 PNG 오버레이 경로를 만들었음
- `OpenCV` 프레임 위에 알파 PNG 합성이 가능함

`v3_gatcha`에서의 위치:

- 2D 렌더링 계층

## 사용하지 않는 라이브러리

### `Ursina`, `Panda3D`

사용하지 않는 이유:

- 현재 프로젝트의 목표가 2D 카메라 인터랙션 중심
- 3D 렌더링 경로가 macOS 환경에서 불안정했음
- `v3_gatcha`에 필수적인 요소가 아님

### 별도 물리 엔진

사용하지 않는 이유:

- 초기 버전은 완전한 물리 엔진이 필요 없음
- 집기/드롭/낙하 정도는 직접 계산으로 충분
- 복잡도를 줄이는 것이 우선

## 전체 구조

### 권장 모듈 구성

```text
src/gaon_hand/
├─ game/
│  ├─ ver3_gatcha.py
│  ├─ gatcha_engine.py
│  ├─ gatcha_state.py
│  ├─ pinch.py
│  ├─ grab.py
│  ├─ drop.py
│  ├─ slash.py
│  ├─ reward.py
│  └─ reward_table.py
├─ render/
│  ├─ sprites.py
│  ├─ overlay.py
│  └─ effects.py
├─ analysis/
│  ├─ pinch_metrics.py
│  └─ motion_metrics.py
├─ tracking/
├─ audio/
└─ config/
```

## 게임 이벤트 루프 설계

### 기본 원칙

게임 이벤트 루프는 반드시 아래 순서를 고정한다.

1. 프레임 입력
2. 손 추적
3. 입력 해석
4. 게임 상태 갱신
5. 이벤트 생성
6. 사운드 처리
7. 렌더링
8. 종료 입력 처리

이 순서가 흔들리면 상태 전환과 오디오가 꼬일 가능성이 높다.

## 추천 메인 루프 구조

```text
while running:
    1. camera.read()
    2. tracker.track(frame)
    3. extract thumb/index positions
    4. compute pinch state / pinch distance / pinch center
    5. update game engine
    6. collect events
    7. play sound if needed
    8. render frame overlays
    9. cv2.imshow()
    10. keyboard input check
```

## 각 단계 상세

### 1. 프레임 입력 단계

입력:

- webcam frame

출력:

- 현재 프레임 이미지

책임:

- 카메라에서 최신 프레임 읽기
- 필요 시 좌우 반전 유지

### 2. 손 추적 단계

입력:

- 현재 프레임

출력:

- 손 랜드마크
- 손 라벨

책임:

- `MediaPipe`를 통해 손 좌표 추적
- 손이 없을 경우 빈 입력으로 처리

### 3. 입력 해석 단계

입력:

- `thumb tip`
- `index tip`

출력:

- `pinch_distance`
- `pinch_center`
- `pinch_started`
- `pinch_holding`
- `pinch_released`

책임:

- 손가락 거리 계산
- 이전 프레임과 비교한 입력 상태 전이 판정
- 스무딩 및 히스테리시스 적용

### 4. 게임 상태 갱신 단계

입력:

- 현재 입력 상태
- 이전 게임 상태

출력:

- 갱신된 게임 상태

책임:

- 캐릭터를 잡을 수 있는지 판정
- 잡은 상태인지 유지
- 드롭 상태인지 판정
- 성공 영역에 들어갔는지 확인
- 절단 가능 상태인지 확인
- 추첨 상태 전이 진행

### 5. 이벤트 생성 단계

입력:

- 이전 상태
- 현재 상태

출력:

- 이벤트 목록

예시 이벤트:

- `pinch_start`
- `pinch_release`
- `grab_success`
- `drop`
- `drop_fail`
- `placement_success`
- `slash_success`
- `reward_revealed`

책임:

- 상태 전이를 외부 반응 가능한 이벤트로 변환

### 6. 사운드 처리 단계

입력:

- 이벤트 목록

출력:

- 효과음 재생

책임:

- 이벤트 종류에 따라 적절한 사운드 재생
- 동일 이벤트 반복 재생 방지

### 7. 렌더링 단계

입력:

- 현재 프레임
- 현재 게임 상태
- 현재 이벤트 상태

출력:

- 최종 오버레이 프레임

책임:

- 캐릭터 이미지 렌더링
- 손 포인트 렌더링
- 상태 HUD 렌더링
- 성공 영역 렌더링
- 절단 효과 렌더링
- 보상 패널 렌더링

### 8. 종료 입력 처리 단계

입력:

- 키 입력

출력:

- 루프 종료 여부

책임:

- `Q`, `Esc` 종료
- 필요 시 디버그 키 추가

## 상태 전이 방식

### 상태 머신 중심 설계 추천

`v3_gatcha`는 단순 플래그 여러 개보다 상태 머신이 적합하다.

권장 상위 상태:

- `ready`
- `target_available`
- `target_grabbed`
- `target_falling`
- `target_stable`
- `success`
- `slash_wait`
- `reward_reveal`
- `round_end`

### 하위 입력 상태

- `pinch_idle`
- `pinch_start`
- `pinch_hold`
- `pinch_release`

### 오브젝트 상태

- `idle`
- `grabbed`
- `falling`
- `stable`
- `success_locked`
- `slashed`

## 입력 처리 세부 설계

### pinch 계산

필요 값:

- `thumb tip`
- `index tip`
- 두 점 사이 유클리드 거리

추천 계산:

```text
pinch_distance = distance(thumb_tip, index_tip)
pinch_center = midpoint(thumb_tip, index_tip)
```

### pinch 히스테리시스

필요 이유:

- 손 떨림 때문에 시작/해제가 자주 튀는 현상 방지

예시 구조:

- `pinch_start_threshold`
- `pinch_release_threshold`

즉:

- 시작은 더 좁아야 발생
- 해제는 더 넓어져야 발생

### swipe / slash 판정

필요 값:

- 최근 `N` 프레임의 포인트 기록
- 방향 벡터
- 속도
- 이동 거리

추천 방식:

- 최근 궤적 길이 계산
- x축 또는 y축 방향성 우세 여부
- 최소 속도 이상일 때만 slash 인정

## 렌더링 설계

### 렌더 순서

권장 순서:

1. 웹캠 프레임
2. 성공 영역 / 드롭 영역
3. 캐릭터 PNG
4. 손 포인트 / pinch center
5. 절단선/효과선
6. HUD
7. 결과 패널

### 이미지 처리 방식

권장 방식:

- 알파 PNG 사용
- `SpriteRenderer`로 합성
- 초기에는 `bounding box` 충돌 유지

### 디버그 표시

초기 개발 동안 유지 권장:

- `thumb tip`
- `index tip`
- `pinch distance`
- `pinch state`
- 캐릭터 상태
- 성공 영역 상태
- slash 인식 여부

## 물리/이동 설계

### 초기 버전

초기 버전은 완전한 물리 엔진 없이 아래만 구현한다.

- 잡은 동안: 손을 따라감
- 놓은 뒤: 아래 방향으로 이동
- 바닥 또는 목표 영역에 닿으면 정지

즉, `가짜 물리`로 충분하다.

### 나중에 확장 가능한 항목

- 가속도 기반 낙하
- 튕김
- 회전
- 좌우 흔들림

## 보상 시스템 설계

### 초기 버전

- 단순 난수 기반 추첨
- 결과는 문자열 또는 이미지 아이콘으로 노출

예시:

```text
common_coin
rare_star
gaoni_special
miss
```

### 확장 버전

- 확률 테이블 분리
- 희귀도별 색상
- 결과별 사운드/연출 분기

## 필요한 설정값

다음 항목은 반드시 설정 파일로 뺄 것을 권장한다.

- `pinch_start_threshold`
- `pinch_release_threshold`
- `grab_radius`
- `drop_fail_distance`
- `fall_speed`
- `stable_frames_required`
- `success_zone_rect`
- `slash_min_distance`
- `slash_min_velocity`
- `reward_table`

## 추천 파일 분리

### `pinch.py`

책임:

- pinch 상태 계산
- 거리 계산
- 히스테리시스 처리

### `grab.py`

책임:

- 오브젝트 집기 가능 여부
- 집기 상태 유지

### `drop.py`

책임:

- 드롭 조건
- 낙하 처리
- 안정 판정

### `slash.py`

책임:

- 스와이프 궤적 분석
- 절단 판정

### `reward.py`

책임:

- 결과 추첨
- 보상 패널 데이터 생성

## 개발 시 주의점

### 1. 한 번에 모든 시스템을 붙이지 않는다

권장 순서:

- pinch만
- grab/drop만
- success만
- slash만
- reward만

### 2. 이벤트와 렌더링을 분리한다

중요 이유:

- 사운드 재생과 상태 갱신이 렌더링에 묶이면 디버깅이 어려워짐

### 3. 입력 스무딩은 과하게 걸지 않는다

이유:

- pinch와 slash는 반응성이 중요함
- 지나친 smoothing은 조작감을 망칠 수 있음

## 추천 구현 순서

1. `pinch.py`
2. `gatcha_state.py`
3. `grab_engine.py`
4. `drop.py`
5. `ver3_gatcha.py` 메인 루프
6. `slash.py`
7. `reward.py`

## 결론

`v3_gatcha`는 별도 게임 엔진 없이도 충분히 구현 가능하다.

가장 적합한 기술 조합은:

- `MediaPipe` for hand tracking
- `OpenCV` for game loop and rendering
- `NumPy` for math
- 현재 프로젝트의 오디오/스프라이트 모듈 재사용

이 구조의 핵심은 `OpenCV 프레임이 곧 게임 화면`이라는 점이다.

즉, 이벤트 루프를 명확히 정의하고 상태 머신을 중심으로 구현하면, `grab -> drop -> success -> slash -> reward` 흐름을 충분히 안정적으로 만들 수 있다.
