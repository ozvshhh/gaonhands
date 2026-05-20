# sound_asset_plan

## 목표

현재 비프음으로만 구성된 사운드를 무료 사운드 에셋으로 교체해서 게임 피드백을 더 풍성하게 만든다.

우선순위는 다음과 같다.

1. 플레이 판정이 명확하게 들릴 것
2. 빠른 템포를 방해하지 않을 것
3. 소리가 겹쳐도 지저분하지 않을 것
4. 무료 사용 가능 라이선스를 확인할 수 있을 것

## 현재 사운드 구조

현재 `SoundPlayer`는 코드에서 생성한 비프음을 사용한다.

파일:

- `src/gaon_hand/audio/sound_player.py`

현재 이벤트:

- `hit`
- `toss`
- `strike`
- `score`

현재 호출 위치:

- 일반 충돌: `hit`
- 토스 판정: `toss`
- 스트라이크 판정: `strike`
- 득점: `score`

## 추천 사운드 방향

게임은 손으로 공을 튕기는 빠른 2D 배구 게임이므로, 현실적인 배구 소리보다는 캐주얼 아케이드 사운드가 적합하다.

추천 톤:

- 짧고 명확한 효과음
- 너무 긴 잔향 없는 소리
- 캐릭터 이미지와 어울리는 밝고 귀여운 톤
- 스트라이크만 조금 강한 임팩트
- 점수와 승리는 멜로디감 있는 보상음

피해야 할 톤:

- 너무 현실적인 타격음
- 긴 음악형 효과음
- 저음이 과한 폭발음
- 매 충돌마다 재생하기 부담스러운 긴 사운드

## 필수 사운드 목록

### 1. `hit`

일반 손-공 충돌음.

용도:

- 토스도 아니고 스트라이크도 아닌 기본 터치

느낌:

- 짧은 팝
- 말랑한 공 튕김
- 너무 강하지 않은 클릭/퐁 소리

권장 길이:

- `0.05s ~ 0.15s`

권장 파일명:

```text
assets/sounds/ver4/hit.wav
```

### 2. `toss`

공을 위로 띄우는 토스 판정음.

용도:

- 손이 위쪽으로 움직이면서 공을 받았을 때

느낌:

- 위로 올라가는 느낌
- 밝은 상승음
- 짧은 `whoop`, `pluck up`, `bubble up`

권장 길이:

- `0.08s ~ 0.20s`

권장 파일명:

```text
assets/sounds/ver4/toss.wav
```

### 3. `strike`

강한 공격 판정음.

용도:

- 빠른 손 움직임으로 공을 상대 코트로 넘겼을 때

느낌:

- 강한 타격
- 짧은 스윙 + 임팩트
- 너무 무겁지 않은 아케이드 공격음

권장 길이:

- `0.10s ~ 0.25s`

권장 파일명:

```text
assets/sounds/ver4/strike.wav
```

### 4. `score`

득점음.

용도:

- 바닥 접촉 득점
- 4터치 파울 득점

느낌:

- 짧은 성공 멜로디
- 점수가 들어갔다는 보상감

권장 길이:

- `0.25s ~ 0.80s`

권장 파일명:

```text
assets/sounds/ver4/score.wav
```

### 5. `win`

승리음.

용도:

- `game_over` 진입 시 한 번 재생

느낌:

- 짧은 팡파르
- 귀여운 승리 멜로디
- 너무 길지 않게

권장 길이:

- `0.8s ~ 2.5s`

권장 파일명:

```text
assets/sounds/ver4/win.wav
```

## 확장 사운드 목록

### 6. `net`

공이 네트에 닿았을 때.

느낌:

- 짧은 둔탁한 튕김
- `bonk`
- 살짝 막히는 느낌

권장 파일명:

```text
assets/sounds/ver4/net.wav
```

### 7. `wall`

공이 좌우 벽이나 천장에 닿았을 때.

느낌:

- 가벼운 튕김
- 일반 `hit`보다 작게

권장 파일명:

```text
assets/sounds/ver4/wall.wav
```

### 8. `fault`

4터치 파울 발생.

느낌:

- 짧은 경고음
- 너무 불쾌하지 않게

권장 파일명:

```text
assets/sounds/ver4/fault.wav
```

### 9. `deuce`

듀스 상황 진입.

용도:

- `4:4`, `5:5`처럼 양쪽이 승리 조건 근처에서 동점이 되었을 때

느낌:

- 긴장감 있는 짧은 알림

권장 파일명:

```text
assets/sounds/ver4/deuce.wav
```

### 10. `match_point`

다음 득점으로 승리 가능한 상황.

용도:

- 한 플레이어가 `4점`이고 상대가 `3점 이하`
- 듀스 이후 1점 앞선 상황

느낌:

- 짧은 긴장감
- 알림음

권장 파일명:

```text
assets/sounds/ver4/match_point.wav
```

### 11. `restart`

승리 화면에서 다시하기 버튼 클릭.

느낌:

- UI 확인음
- 밝은 리셋음

권장 파일명:

```text
assets/sounds/ver4/restart.wav
```

## 우선 구현 순서

### Phase S1. 파일 기반 사운드 로더

목표:

- 기존 비프음을 유지하되, 파일이 있으면 파일을 우선 사용한다.

작업:

- `assets/sounds/ver4/` 디렉토리 추가
- `SoundPlayer`에서 `.wav` 파일 로드 지원
- 파일이 없으면 기존 비프음 fallback
- 사운드별 볼륨 설정 추가

완료 기준:

- `hit.wav`만 넣어도 `hit`은 파일 사운드로 재생되고, 나머지는 기존 비프음으로 재생된다.

### Phase S2. 필수 5종 적용

목표:

- 핵심 플레이 경험을 비프음에서 에셋 사운드로 교체한다.

작업:

- `hit.wav`
- `toss.wav`
- `strike.wav`
- `score.wav`
- `win.wav`

완료 기준:

- 기본 충돌, 토스, 스트라이크, 득점, 승리 화면에서 각각 다른 소리가 난다.

### Phase S3. 확장 이벤트 연결

목표:

- 더 풍부한 게임 피드백을 추가한다.

작업:

- 네트 충돌 시 `net`
- 벽 충돌 시 `wall`
- 4터치 파울 시 `fault`
- 듀스 진입 시 `deuce`
- 매치포인트 진입 시 `match_point`
- 다시하기 클릭 시 `restart`

완료 기준:

- 각 게임 상황이 소리만 들어도 구분된다.

### Phase S4. 믹싱 튜닝

목표:

- 사운드가 겹쳐도 시끄럽지 않게 한다.

작업:

- 이벤트별 볼륨 조절
- 너무 자주 나는 사운드에는 cooldown 적용
- `hit`, `wall`, `net`은 짧고 작게 유지
- `score`, `win`은 명확하게 크게 유지

완료 기준:

- 빠른 랠리에서도 소리가 과하게 겹치지 않는다.

## 권장 파일 포맷

우선 권장:

- `.wav`
- `mono` 또는 `stereo`
- `44100Hz`
- `16-bit PCM`

가능하면 피할 것:

- 너무 긴 `.mp3`
- 큰 용량의 고음질 원본 파일
- 배경음악처럼 길게 이어지는 파일

이유:

- 현재 `sounddevice` 기반 재생 구조와 맞추기 쉽다.
- 짧은 효과음은 `.wav`가 디버깅하기 쉽다.
- 지연시간을 줄이기 쉽다.

## 볼륨 기준

초기 권장값:

```text
hit: 0.45
toss: 0.50
strike: 0.65
score: 0.70
win: 0.75
net: 0.45
wall: 0.35
fault: 0.65
deuce: 0.60
match_point: 0.60
restart: 0.50
```

## 에셋 수집 기준

각 사운드는 아래 조건을 만족하는 것이 좋다.

- 라이선스가 무료 사용 가능해야 한다.
- 상업적 사용 가능 여부가 명확해야 한다.
- 저작자 표기 필요 여부가 명확해야 한다.
- 파일명과 출처 URL을 기록할 수 있어야 한다.
- 가능하면 `CC0` 또는 자체 무료 라이선스가 명확한 곳을 우선 사용한다.

## 추천 무료 에셋 출처

아래는 확인 가능한 무료 사운드 에셋 출처다.

### Kenney

- `Interface Sounds`: 100개 파일, `Creative Commons CC0`
- `UI Audio`: 50개 파일, `Creative Commons CC0`
- `Impact Sounds`: 130개 파일, `Creative Commons CC0`

용도:

- `hit`
- `toss`
- `score`
- `restart`
- `fault`

링크:

- https://kenney.nl/assets/interface-sounds
- https://kenney.nl/assets/ui-audio
- https://kenney.nl/assets/impact-sounds

### OpenGameArt

- `CC0 Sound Effects` 모음
- CC0 사운드만 골라 쓰기 좋다.

용도:

- `strike`
- `net`
- `wall`
- `fault`

링크:

- https://opengameart.org/content/cc0-sound-effects

### Pixabay

- 무료 사운드 효과 검색 가능
- 파일별 라이선스 확인이 필요하다.

용도:

- `win`
- `score`
- `deuce`
- `match_point`

링크:

- https://pixabay.com/sound-effects/

주의:

- Pixabay는 파일별 라이선스와 사용 조건을 다운로드 시점에 확인해야 한다.
- 게임에 넣기 전 출처 URL을 기록하는 것을 권장한다.

## 에셋 기록 양식

에셋을 가져오면 아래처럼 기록한다.

```text
event: strike
file: assets/sounds/ver4/strike.wav
source: https://...
license: CC0
author: Kenney
edited: normalize -3dB, trimmed to 0.18s
```

추후 `docs/ver4/sound_asset_credits.md`로 분리해도 된다.

## 적용 후 설정 예시

추후 `data/settings/ver4_volleyball.json`에 아래 설정을 추가할 수 있다.

```json
{
  "sound_assets": {
    "enabled": true,
    "directory": "ver4",
    "fallback_to_beep": true,
    "volume": {
      "hit": 0.45,
      "toss": 0.50,
      "strike": 0.65,
      "score": 0.70,
      "win": 0.75,
      "net": 0.45,
      "wall": 0.35,
      "fault": 0.65,
      "deuce": 0.60,
      "match_point": 0.60,
      "restart": 0.50
    }
  }
}
```

## 내가 에셋을 직접 적용하는 경우

네트워크 다운로드 권한이 허용되면 다음 방식으로 진행할 수 있다.

1. `Kenney`의 CC0 사운드 팩을 다운로드한다.
2. 필요한 파일만 `assets/sounds/ver4/`로 복사한다.
3. 파일명을 프로젝트 이벤트 이름에 맞춘다.
4. `SoundPlayer`가 파일을 우선 로드하도록 수정한다.
5. 라이선스/출처 문서를 작성한다.

단, 외부 에셋은 다운로드 시점의 라이선스 확인이 필요하다.

## 사용자에게 필요한 준비물

직접 에셋을 구해올 경우 아래 파일명으로 넣으면 된다.

```text
assets/sounds/ver4/hit.wav
assets/sounds/ver4/toss.wav
assets/sounds/ver4/strike.wav
assets/sounds/ver4/score.wav
assets/sounds/ver4/win.wav
assets/sounds/ver4/net.wav
assets/sounds/ver4/wall.wav
assets/sounds/ver4/fault.wav
assets/sounds/ver4/deuce.wav
assets/sounds/ver4/match_point.wav
assets/sounds/ver4/restart.wav
```

처음에는 필수 5종만 있어도 된다.

```text
hit.wav
toss.wav
strike.wav
score.wav
win.wav
```

## 최종 권장

처음부터 모든 사운드를 넣지 말고, 아래 순서로 진행한다.

1. `hit`, `toss`, `strike`, `score`, `win` 5개만 먼저 적용
2. 플레이하면서 소리 길이와 볼륨 확인
3. `net`, `wall`, `fault` 추가
4. 마지막에 `deuce`, `match_point`, `restart` 추가

이렇게 해야 소리가 많아져도 어떤 사운드가 거슬리는지 쉽게 찾을 수 있다.

## 구현 기록

### 2026-05-05 적용

외부 무료 에셋 다운로드 대신 프로젝트 안에서 직접 생성한 원본 WAV 효과음을 우선 적용했다.

이유:

- 외부 에셋 라이선스 확인/출처 기록 부담을 줄인다.
- 네트워크 없이 바로 재생 테스트가 가능하다.
- 마음에 안 드는 소리만 나중에 무료 에셋으로 교체하면 된다.

생성 스크립트:

```text
scripts/generate_ver4_sounds.py
```

생성 위치:

```text
assets/sounds/ver4/
```

생성된 파일:

```text
hit.wav
toss.wav
strike.wav
score.wav
win.wav
net.wav
wall.wav
fault.wav
deuce.wav
match_point.wav
restart.wav
```

코드 적용:

- `SoundPlayer`가 `assets/sounds/ver4/{event}.wav`를 먼저 로드한다.
- 파일이 없으면 기존 코드 생성 비프음으로 fallback한다.
- 기존 `hit`, `toss`, `strike`, `score` 이벤트는 자동으로 WAV 사운드를 사용한다.
- 승리 시 `win` 사운드를 재생한다.
- 다시하기 시 `restart` 사운드를 재생한다.

### 2026-05-05 추가 적용

확장 사운드를 게임 이벤트에 추가 연결했다.

추가 연결:

- `net`
- `wall`
- `fault`
- `deuce`
- `match_point`

적용 기준:

- 공이 네트에 닿으면 `net`을 재생한다.
- 공이 좌우 벽 또는 천장에 닿으면 `wall`을 재생한다.
- 4터치 파울로 실점하면 `fault`를 재생한다.
- 점수 후 듀스 상태가 되면 `deuce`를 재생한다.
- 점수 후 매치포인트 상태가 되면 `match_point`를 재생한다.
- `net`, `wall`은 짧은 시간 반복 재생을 막기 위해 cooldown을 적용한다.

현재 미적용:

- 바닥 득점과 동시에 별도 바닥 충돌음은 재생하지 않는다. 득점음과 겹치면 소리가 지저분해지기 때문이다.
