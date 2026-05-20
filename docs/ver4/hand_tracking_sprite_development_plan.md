# hand_tracking_sprite_development_plan

## 문서 목적

- `ver4` 배구 게임에 “손을 따라다니는 이미지”를 실제 코드 작업 단위로 쪼갠다.
- 기존 공 물리, 손 충돌, 토스/스트라이크 판정은 최대한 건드리지 않는다.
- 한 번에 여러 기능을 붙이지 않고, 테스트 가능한 작은 단계로 진행한다.

## 최종 목표

- 플레이어 손 위치에 캐릭터 이미지가 따라다닌다.
- 이미지는 충돌 판정과 분리된다.
- 기본 모드에서도 손 이미지와 판정 원을 볼 수 있다.
- `D` 디버그 모드에서는 손 중심, 속도 벡터, 현재 이미지 상태를 더 자세히 볼 수 있다.
- 손 상태에 따라 `base`, `toss`, `hit/strike` 이미지가 바뀐다.

## 현재 기준

현재 손 입력 구조:

- `MediaPipeHandTracker`가 손 landmark를 추적한다.
- `summarize_hand()`가 손 중심점과 검지 끝점을 만든다.
- `Ver4VolleyballGame._classify_player_hands()`가 손을 `P1`, `P2`로 나눈다.
- `PlayerHandState.center`가 충돌과 렌더링 기준점이다.
- 충돌 범위는 `hand_hit_radius` 원형이다.

현재 렌더링 구조:

- `run()` 루프에서 카메라 프레임 복사
- 공 물리 업데이트
- 코트 렌더링
- 점수판 렌더링
- 손 렌더링
- 공 렌더링
- 피드백 렌더링
- HUD 렌더링

## 구현 원칙

### 1. 충돌 판정과 이미지 표현 분리

이미지는 “보이는 손 캐릭터”일 뿐이다.

- 충돌 기준: `hand.center + hand_hit_radius`
- 이미지 기준: `hand.center + sprite offset`
- 이미지 크기 변경은 충돌 범위에 영향 없음

이렇게 해야 이미지 튜닝 중에도 게임 조작감이 깨지지 않는다.

### 2. 실패해도 게임이 실행되어야 함

이미지 로딩이 실패해도 프로그램이 죽으면 안 된다.

fallback:

- 이미지 로딩 성공: 이미지 표시
- 이미지 로딩 실패: 기존 손 판정 원만 표시

### 3. 설정값으로 튜닝 가능해야 함

이미지 위치와 크기는 코드 수정 없이 `JSON`으로 조정한다.

설정값 후보:

```json
{
  "hand_sprite": {
    "enabled": true,
    "show_collision_circle": true,
    "base_image": "volley/gaon_bass.png",
    "toss_image": "volley/gaon_toss.png",
    "hit_image": "volley/gaon_spike.png",
    "strike_image": "volley/gaon_spike.png",
    "width": 140,
    "height": 140,
    "offset_x": 0,
    "offset_y": 0,
    "mirror_p2": true
  }
}
```

## 개발 단계

## Phase 15-1. 설정 구조 추가

### 목표

손 이미지 표시 설정을 `data/settings/ver4_volleyball.json`에서 읽을 수 있게 만든다.

### 작업 파일

- `data/settings/ver4_volleyball.json`
- `src/gaon_hand/config/settings.py`

### 작업 내용

- `Ver4HandSpriteSettings` dataclass 추가
- `Ver4VolleyballSettings`에 `hand_sprite` 필드 추가
- `load_ver4_volleyball_settings()`에서 `hand_sprite` 설정 로드
- 기본값을 안전하게 지정
- 이미지 상태 이름은 `base`, `toss`, `hit`, `strike`로 통일

### 완료 기준

- 기존 실행 명령이 그대로 동작한다.
- `hand_sprite.enabled` 값을 `true/false`로 바꿔도 설정 로딩 오류가 없다.

### 테스트

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python -m compileall src scripts
```

## Phase 15-2. 이미지 로더 추가

### 목표

손 이미지 파일을 시작 시 한 번만 로드한다.

### 작업 파일

- `src/gaon_hand/game/ver4_volleyball.py`

### 작업 내용

- `cv2.imread(path, cv2.IMREAD_UNCHANGED)` 사용
- `base_image`, `toss_image`, `hit_image`, `strike_image` 로드
- `P2`용 mirror 이미지가 필요하면 `cv2.flip(image, 1)`로 미리 생성
- 로드 실패 시 `LOGGER.warning()` 출력
- 로드 실패해도 게임은 계속 실행

### 이미지 매핑

- 기본 상태: `assets/images/volley/gaon_bass.png`
- 토스 상태: `assets/images/volley/gaon_toss.png`
- 일반 히트 상태: `assets/images/volley/gaon_spike.png`
- 스트라이크 상태: `assets/images/volley/gaon_spike.png`

현재 실제 파일명은 `gaon_spike.png`다. 기획상 `gaon_strike`로 부를 수 있지만, 구현에서는 존재하는 파일명인 `gaon_spike.png`를 사용한다.

### 완료 기준

- 정상 이미지가 있으면 로드된다.
- 이미지 경로를 일부러 틀려도 게임이 죽지 않는다.
- 이미지 로드는 매 프레임 반복하지 않는다.

### 테스트

- 정상 이미지 경로로 실행
- 잘못된 이미지 경로로 실행
- 둘 다 창이 떠야 한다.

## Phase 15-3. PNG alpha 합성 함수 작성

### 목표

투명 배경 PNG를 카메라 프레임 위에 자연스럽게 합성한다.

### 작업 파일

- `src/gaon_hand/game/ver4_volleyball.py`

### 작업 내용

함수 후보:

```python
def _overlay_sprite(
    self,
    frame,
    sprite,
    center: tuple[int, int],
    width: int,
    height: int,
) -> None:
    ...
```

필요 처리:

- sprite resize
- 화면 밖으로 나간 영역 crop
- alpha 채널이 있으면 alpha blend
- alpha 채널이 없으면 일반 이미지 복사

### 완료 기준

- 이미지가 투명 배경으로 표시된다.
- 손이 화면 가장자리로 가도 오류가 나지 않는다.
- 공과 코트 렌더링이 깨지지 않는다.

### 테스트

- 손을 화면 중앙에 둔다.
- 손을 화면 좌우 끝으로 이동한다.
- 손을 화면 위아래 끝으로 이동한다.

## Phase 15-4. 기본 이미지 손 추적 표시

### 목표

손 중심점에 `base_image`가 따라다니게 한다.

### 작업 파일

- `src/gaon_hand/game/ver4_volleyball.py`

### 작업 내용

- `_draw_player_hands()`에서 원형 판정 표시 전에 sprite 표시
- `hand.center`에 `offset_x`, `offset_y` 적용
- `hand_sprite.enabled`가 `false`면 기존 원형 표시만 유지
- `show_collision_circle`이 `true`면 이미지 위에 판정 원 표시

### 렌더링 순서

1. 코트
2. 점수판
3. 손 이미지
4. 손 판정 원
5. 공
6. 피드백
7. HUD

### 완료 기준

- 손을 움직이면 이미지가 따라온다.
- 공은 이미지 위에 보인다.
- 기존 손 충돌 판정은 변하지 않는다.

### 테스트

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

확인할 것:

- P1 손에 이미지가 따라오는지
- P2 손에 이미지가 따라오는지
- 이미지가 너무 크거나 작지 않은지
- 판정 원과 이미지 위치가 납득 가능한지

## Phase 15-5. 플레이어별 방향 처리

### 목표

`P1`, `P2`가 서로 마주보는 느낌을 만든다.

### 작업 내용

- `mirror_p2=true`이면 `P2` 이미지를 좌우 반전한다.
- 필요하면 `P1`과 `P2`의 offset을 따로 둘 수 있게 확장한다.

확장 설정 후보:

```json
{
  "hand_sprite": {
    "p1_offset_x": 0,
    "p1_offset_y": 0,
    "p2_offset_x": 0,
    "p2_offset_y": 0
  }
}
```

### 완료 기준

- P1, P2 이미지 방향이 시각적으로 자연스럽다.
- 반전 여부를 설정값으로 바꿀 수 있다.

## Phase 15-6. 손 상태 기반 이미지 전환

### 목표

손 움직임에 따라 이미지가 바뀌게 한다.

### 상태 후보

- `base`: 일반 대기 또는 느린 움직임
- `hit`: 공과 접촉했지만 토스/스트라이크가 아닌 기본 타격
- `toss`: 위로 들어올리는 움직임
- `strike`: 빠른 좌우 공격 움직임

### 이미지 매핑

- `base`: `gaon_bass.png`
- `toss`: `gaon_toss.png`
- `hit`: `gaon_spike.png`
- `strike`: `gaon_spike.png`

### 판정 기준

기존 함수 재사용:

- `_is_toss(hand)`
- `_is_strike(hand)`

선택 순서:

1. 최근 충돌 타입이 `hit`이면 `hit_image`
2. `_is_strike(hand)`이면 `strike_image`
3. `_is_toss(hand)`이면 `toss_image`
4. 아니면 `base_image`

실시간 손 상태만으로 이미지를 고를 때는 `hit` 상태를 알기 어렵다. 그래서 `hit` 이미지는 실제 공 충돌 직후 짧은 프레임 동안 유지하는 방식이 적합하다.

추천 추가 상태:

- `sprite_feedback_frames`: 충돌 후 이미지 상태를 유지할 프레임 수
- `last_sprite_state_by_player`: 플레이어별 최근 이미지 상태
- `sprite_state_timer_by_player`: 플레이어별 상태 유지 타이머

### 완료 기준

- 손을 빠르게 휘두르면 공격 이미지가 보인다.
- 손을 위로 들어올리면 토스 이미지가 보인다.
- 공을 일반 히트로 치면 짧게 `hit_image`가 보인다.
- 일반 움직임에서는 `base_image`가 보인다.

## Phase 15-7. 디버그 표시 보강

### 목표

이미지 위치와 판정 원이 맞는지 쉽게 확인한다.

### 작업 내용

`D` 디버그 모드에서 표시:

- sprite center
- hand center
- sprite image key
- offset
- image size

### 완료 기준

- 이미지가 어긋났을 때 어떤 설정값을 바꿔야 하는지 바로 알 수 있다.

## Phase 15-8. 튜닝 패스

### 목표

이미지 크기, 위치, 판정 원 표시를 실제 플레이 감각에 맞춘다.

### 튜닝 항목

- `hand_sprite.width`
- `hand_sprite.height`
- `hand_sprite.offset_x`
- `hand_sprite.offset_y`
- `hand_hit_radius`
- `show_collision_circle`

### 완료 기준

- 손 이미지가 공을 치는 캐릭터처럼 보인다.
- 실제 충돌 시점과 화면상 이미지 위치가 크게 어긋나지 않는다.
- 기본 모드 화면이 너무 복잡하지 않다.

## 예상 리스크와 대응

### 리스크 1. FPS 저하

원인:

- 매 프레임 이미지 resize
- alpha blend 비용

대응:

- 설정 크기로 resize한 이미지를 캐싱한다.
- P2 반전 이미지도 시작 시 미리 생성한다.

### 리스크 2. 이미지가 공을 가림

대응:

- 공을 손 이미지보다 나중에 그린다.
- 판정 원은 얇게 유지한다.

### 리스크 3. 이미지 위치와 충돌 위치가 다름

대응:

- offset 설정값을 둔다.
- 디버그 모드에서 손 중심점과 sprite center를 같이 표시한다.

### 리스크 4. 이미지 파일 경로 문제

대응:

- `assets/images` 기준 상대경로로 관리한다.
- 로딩 실패 시 warning 로그만 남기고 원형 표시로 fallback한다.

## 권장 첫 구현 범위

첫 개발에서는 아래까지만 구현한다.

- Phase 15-1. 설정 구조 추가
- Phase 15-2. 이미지 로더 추가
- Phase 15-3. PNG alpha 합성 함수 작성
- Phase 15-4. 기본 이미지 손 추적 표시

상태별 이미지 전환은 첫 구현이 안정적으로 작동한 뒤 붙인다.

## 실행 명령

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 최종 완료 기준

- 손에 이미지가 따라다닌다.
- 이미지가 없어도 게임은 실행된다.
- 손 충돌 판정은 기존과 동일하게 유지된다.
- `D` 디버그 모드로 이미지 위치와 판정 범위를 확인할 수 있다.
