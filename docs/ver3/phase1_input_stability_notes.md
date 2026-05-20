# Phase 1 Input Stability Notes

## 이번 단계 목표

- 손이 잠깐 사라져도 즉시 드롭되지 않게 한다
- 너무 짧은 pinch는 grab으로 인정하지 않는다
- 집은 손의 label이 흔들리면 가까운 손으로 ownership을 재할당한다

## 추가된 설정값

파일: `/Users/dlgkdms4660/DEV/gaonHand/data/settings/ver3_gatcha.json`

- `grab_min_pinch_frames`
- `hand_missing_drop_frames`

## 기대 동작

- `pinch`가 최소 프레임 이상 유지돼야 grab 가능
- 손이 1~3프레임 정도 흔들려도 바로 drop되지 않음
- 집은 동안 label이 흔들리면 `ownership_reassigned` 로그가 찍히며 유지될 수 있음

## 확인할 로그

- `v3_gatcha:grab`
- `v3_gatcha:hand_missing_grace`
- `v3_gatcha:ownership_reassigned`
- `v3_gatcha:drop`
