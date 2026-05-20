# Phase 15 손 추적 스프라이트 구현 기록

## 목표

- 손 위치를 따라다니는 이미지를 추가한다.
- 기존 손 충돌 판정은 유지한다.
- 이미지 로딩 실패 시 기존 원형 손 표시로 fallback한다.

## 구현 내용

### 1. 설정 추가

`data/settings/ver4_volleyball.json`에 `hand_sprite` 설정을 추가했다.

현재 매핑:

- `base`: `assets/images/volley/gaon_bass_transparent_high_fidelity.svg`
- `toss`: `assets/images/volley/gaon_toss_transparent_high_fidelity.svg`
- `hit`: `assets/images/volley/gaon_spike_transparent_high_fidelity.svg`
- `strike`: `assets/images/volley/gaon_spike_transparent_high_fidelity.svg`

주요 설정:

```json
{
  "hand_sprite": {
    "enabled": true,
    "show_collision_circle": false,
    "transparent_background": false,
    "background_threshold": 245,
    "base_image": "volley/gaon_bass_transparent_high_fidelity.svg",
    "toss_image": "volley/gaon_toss_transparent_high_fidelity.svg",
    "hit_image": "volley/gaon_spike_transparent_high_fidelity.svg",
    "strike_image": "volley/gaon_spike_transparent_high_fidelity.svg",
    "width": 150,
    "height": 150,
    "offset_x": 0,
    "offset_y": -10,
    "mirror_p1": true,
    "mirror_p2": false,
    "feedback_frames": 12
  }
}
```

### 2. 설정 로더 추가

`Ver4HandSpriteSettings`를 추가했다.

로드하는 값:

- 이미지 표시 여부
- 판정 원 표시 여부
- 상태별 이미지 경로
- 이미지 크기
- 이미지 offset
- P2 좌우 반전 여부
- 충돌 후 이미지 상태 유지 프레임

### 3. 이미지 로딩과 fallback

게임 시작 시 필요한 이미지를 미리 로드한다.

- 로드 성공: 손 스프라이트 렌더링
- 로드 실패: warning 로그 출력 후 기존 원형 표시 유지

### 4. 좌우 반전 지원

`SpriteRenderer`에 `mirror` 옵션을 추가했다.

- `P1`: `mirror_p1=true`일 때 좌우 반전 이미지
- `P2`: `mirror_p2=true`일 때 좌우 반전 이미지

반전 이미지는 캐시해서 매 프레임 새로 만들지 않는다.

### 5. 손 상태별 이미지 전환

기본 상태:

- `base`

실시간 손 움직임:

- `_is_toss(hand)`이면 `toss`
- `_is_strike(hand)`이면 `strike`

공 충돌 직후:

- `hit` 또는 `strike` 또는 `toss` 상태를 `feedback_frames` 동안 유지

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 손을 움직이면 `gaon_bass_transparent_high_fidelity.svg`가 따라오는지 확인한다.
- 위로 손을 올리면 `gaon_toss_transparent_high_fidelity.svg`로 바뀌는지 확인한다.
- 공을 일반 히트 또는 스트라이크로 치면 `gaon_spike_transparent_high_fidelity.svg`가 짧게 보이는지 확인한다.
- P2 이미지가 좌우 반전되어 보이는지 확인한다.
- 이미지가 화면 밖으로 나가도 오류가 나지 않는지 확인한다.
- 공 충돌 판정 원이 이미지 위에 계속 보이는지 확인한다.

## 튜닝 포인트

- 이미지가 너무 크면 `hand_sprite.width`, `hand_sprite.height`를 낮춘다.
- 이미지가 손보다 낮게 보이면 `hand_sprite.offset_y`를 더 작게 한다.
- 이미지가 손보다 높게 보이면 `hand_sprite.offset_y`를 크게 한다.
- 플레이모드에서 판정 원을 숨기려면 `show_collision_circle`을 `false`로 둔다.
- 디버그 모드에서는 `D`를 눌러 판정 원과 상세 정보를 다시 확인할 수 있다.
- 충돌 후 이미지 전환이 너무 짧으면 `feedback_frames`를 늘린다.

## 1차 문제 수정 기록

### 이미지 방향

- `mirror_p1`을 `true`로 설정했다.
- `mirror_p2`를 `false`로 설정했다.
- 현재는 P1 이미지만 좌우반전되고, P2는 원본 방향 그대로 표시된다.

### 투명 배경

기존 `gaon_bass.png`, `gaon_toss.png`, `gaon_spike.png`는 alpha 채널이 없는 `RGB PNG`였다.

현재 대응:

- `gaon_bass_transparent_high_fidelity.svg`
- `gaon_toss_transparent_high_fidelity.svg`
- `gaon_spike_transparent_high_fidelity.svg`
- `transparent_background=false`
- `background_threshold=245`

현재 SVG 파일은 내부에 투명 PNG를 base64로 포함하는 구조다. `SpriteRenderer`는 SVG 내부 PNG를 추출해서 alpha 채널을 유지한 채 렌더링한다.

주의:

- 현재 구현은 `data:image/png;base64`가 포함된 SVG를 지원한다.
- 순수 벡터 path만 있는 SVG를 직접 렌더링하려면 별도 변환 라이브러리 또는 PNG export가 필요하다.

### FPS 최적화

- 기존에는 매 프레임 `cv2.resize()`가 실행될 수 있었다.
- `SpriteRenderer`에 resize 캐시를 추가했다.
- 같은 이미지, 같은 크기, 같은 반전 옵션이면 resize 결과를 재사용한다.

추가 최적화 후보:

- 이미지 크기를 줄인다.
- 손 이미지 상태 전환을 줄인다.
- `show_collision_circle=false`로 원형 렌더링을 줄인다.
- 필요하면 스프라이트 렌더링을 1프레임 건너뛰는 옵션을 추가한다.
