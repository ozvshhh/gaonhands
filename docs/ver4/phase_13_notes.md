# ver4 Phase 13 개발 기록

## 목표

- 공 타격과 득점에 즉각적인 반응 피드백을 추가한다.
- 소리와 화면 텍스트로 현재 이벤트를 쉽게 구분하게 만든다.

## 구현 내용

- `SoundPlayer`를 확장했다.
  - `hit`
  - `toss`
  - `strike`
  - `score`
- 각 이벤트별로 다른 beep 톤을 재생한다.
- 사운드 장치 오류가 발생하면 기존 방식처럼 자동으로 사운드를 비활성화한다.
- 화면 피드백을 추가했다.
  - `HIT`
  - `TOSS`
  - `STRIKE`
  - `P1 SCORE`
  - `P2 SCORE`
- 피드백 텍스트는 일정 프레임 동안 표시된 뒤 사라진다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

추가 설정값:

- `enable_sound`: 사운드 재생 여부
- `feedback_frames`: 화면 피드백 표시 프레임 수

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 일반 충돌 시 `HIT` 피드백과 짧은 소리가 나는지 확인한다.
- 토스 시 `TOSS` 피드백과 다른 소리가 나는지 확인한다.
- 스트라이크 시 `STRIKE` 피드백과 더 강한 소리가 나는지 확인한다.
- 득점 시 `P1 SCORE` 또는 `P2 SCORE` 피드백과 득점음이 나는지 확인한다.
- 소리가 너무 거슬리면 `enable_sound`를 `false`로 바꾼다.

## 튜닝 기준

- 피드백이 너무 빨리 사라지면 `feedback_frames`를 올린다.
- 피드백이 너무 오래 남으면 `feedback_frames`를 내린다.

## 다음 단계

- Phase 14에서 전체 플레이 감각을 조정한다.
- 공 속도, 중력, 충돌 반경, 토스/스트라이크 기준을 실제 플레이 기준으로 튜닝한다.
