# ver4 Phase 11 개발 기록

## 목표

- 득점 후 공을 잠시 멈춘다.
- 일정 프레임 뒤 공을 시작 위치로 되돌려 다음 랠리를 시작한다.

## 구현 내용

- 랠리 상태를 추가했다.
  - `playing`: 정상 플레이 중
  - `scored`: 득점 후 리셋 대기 중
- 득점이 발생하면 공 속도를 `0`으로 멈춘다.
- `rally_reset_delay_frames` 동안 공 물리와 손 충돌을 멈춘다.
- 대기 시간이 끝나면 공을 시작 위치로 리셋한다.
- 다음 서브 방향은 득점한 플레이어 기준으로 정한다.
  - `P1` 득점 후 오른쪽 방향 서브
  - `P2` 득점 후 왼쪽 방향 서브
- 리셋 중 화면 중앙에 득점자와 다음 서브 플레이어를 표시한다.
- HUD에 랠리 상태, 리셋 타이머, 다음 서버를 표시한다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

추가 설정값:

- `rally_reset_delay_frames`: 득점 후 공을 리셋하기까지 기다릴 프레임 수

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 득점 후 공이 잠깐 멈추는지 확인한다.
- 중앙에 `P1 SCORE` 또는 `P2 SCORE`가 표시되는지 확인한다.
- 리셋 타이머가 끝나면 공이 시작 위치로 돌아가는지 확인한다.
- 리셋 중 손을 대도 공이 튀지 않는지 확인한다.
- 점수는 유지되는지 확인한다.

## 튜닝 기준

- 리셋이 너무 빠르면 `rally_reset_delay_frames`를 올린다.
- 리셋이 너무 느리면 `rally_reset_delay_frames`를 내린다.

## 다음 단계

- Phase 12에서 플레이용 UI와 디버그 UI를 분리한다.
- 점수판은 크게 유지하고, 디버그 정보는 화면을 덜 가리게 정리한다.
