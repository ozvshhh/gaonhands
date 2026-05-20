# ver4 Phase 5 개발 기록

## 목표

- 두 플레이어의 손 입력을 화면 좌우 영역으로 나누어 표시한다.
- 아직 공과 손의 충돌은 구현하지 않는다.
- 다음 단계 손 속도 계산과 손-공 충돌을 위한 입력 기반을 만든다.

## 구현 내용

- `MediaPipeHandTracker`를 `ver4_volleyball`에 연결했다.
- 각 손을 `summarize_hand()`로 요약한다.
- 손 중심점의 x좌표를 기준으로 플레이어를 분류한다.
  - `player_split_x`보다 왼쪽이면 `P1`
  - `player_split_x`보다 오른쪽이면 `P2`
- 각 플레이어당 대표 손 1개만 사용한다.
- 화면에 손 대표점을 표시한다.
  - 손 중심점
  - 검지 끝점
  - 중심점-검지 연결선
  - 다음 충돌 판정에 사용할 `hand_hit_radius` 원
- HUD에 `P1`, `P2` 감지 상태를 표시한다.

## 설정 파일

수정 위치:

- `data/settings/ver4_volleyball.json`

추가 설정값:

- `max_num_hands`: 추적할 최대 손 개수
- `show_hand_debug`: 손 디버그 표시 여부
- `player_split_x`: P1/P2를 나누는 x좌표
- `hand_hit_radius`: 손 충돌 판정에 사용할 예정인 반경

## 테스트 방법

```bash
cd /Users/dlgkdms4660/DEV/gaonHand
source .venv/bin/activate
python scripts/run_ver4_volleyball.py
```

## 확인할 것

- 왼쪽 손이 `P1`로 표시되는지 확인한다.
- 오른쪽 손이 `P2`로 표시되는지 확인한다.
- 손 중심점 원이 손 위치를 대략 따라오는지 확인한다.
- HUD에 `hands P1=ON P2=ON` 상태가 맞게 표시되는지 확인한다.
- 공 물리와 네트 충돌이 이전처럼 계속 동작하는지 확인한다.

## 다음 단계

- Phase 6에서 손의 이전 위치와 현재 위치를 비교해 속도 벡터를 계산한다.
- 손 속도는 이후 토스/스트라이크 판정에 사용한다.
