# net_tunneling_fix_plan

## 문서 목적

공이 네트를 뚫고 넘어가는 현상의 원인과 해결책을 정리한다.

현재 확인한 원인은 크게 두 가지다.

- 손 충돌 후 공 위치가 네트 반대편으로 밀리는 문제
- 빠른 공이 얇은 네트 충돌 영역을 한 프레임에 건너뛰는 `tunneling` 문제

이 문서는 두 문제를 한 번에 크게 고치지 않고, 테스트 가능한 작은 단계로 나눠 해결하는 것을 목표로 한다.

## 현재 구조

현재 공 업데이트 순서는 다음과 같다.

```text
1. 중력 적용
2. 공 속도 제한
3. 공 위치 이동
4. 좌우 벽 충돌 처리
5. 천장/바닥 충돌 처리
6. 네트 충돌 처리
7. 손-공 충돌 처리
8. 공 속도 제한
```

문제는 `7. 손-공 충돌 처리`에서 공 위치가 강제로 이동한다는 점이다.

```python
ball.x = hand.center[0] + normal_x * (collision_distance + 1.0)
ball.y = hand.center[1] + normal_y * (collision_distance + 1.0)
```

현재 손 판정 반경이 커져서 `collision_distance`도 커졌다.

```text
ball.radius = 34
hand_hit_radius = 96
collision_distance = 130
```

따라서 손이 네트 근처에 있으면, 손 충돌 처리만으로 공이 네트 반대편으로 순간 이동할 수 있다.

## 문제 1. 손 충돌 후 네트 재검사가 없음

### 원인

네트 충돌은 손 충돌보다 먼저 실행된다.

```text
네트 충돌 처리
손-공 충돌 처리
```

손 충돌 이후 공 위치가 바뀌어도 그 프레임에서는 네트 충돌을 다시 검사하지 않는다.

이 때문에 공이 네트를 통과한 것처럼 보일 수 있다.

### 해결책 1-A. 손 충돌 후 네트 재검사

가장 작은 수정이다.

공과 손이 충돌한 후, 공 위치와 속도가 변경되면 `_handle_net_collision()`을 한 번 더 호출한다.

변경 전:

```text
네트 충돌
손 충돌
속도 제한
```

변경 후:

```text
네트 충돌
손 충돌
손 충돌이 있었으면 네트 충돌 재검사
속도 제한
```

### 구현 방향

`_handle_hand_ball_collisions()`가 충돌 발생 여부를 반환하도록 바꾼다.

예시:

```python
hand_collision_occurred = self._handle_hand_ball_collisions()
if hand_collision_occurred and self.rally_state == "playing":
    self._handle_net_collision()
```

주의:

- 손 충돌로 4터치 파울이 발생하면 `rally_state=scored`가 된다.
- 이 경우 네트 재검사를 하면 안 된다.

### 장점

- 수정 범위가 작다.
- 현재 구조를 크게 바꾸지 않는다.
- 손 판정 반경을 키운 뒤 생긴 네트 관통을 빠르게 줄일 수 있다.

### 한계

- 빠른 공이 네트를 한 프레임에 완전히 건너뛰는 문제는 완전히 해결하지 못한다.
- 그래도 현재 가장 자주 발생하는 관통 원인에는 효과가 클 가능성이 높다.

### 테스트 방법

1. 네트 근처에서 손으로 공을 친다.
2. 공이 네트 내부 또는 반대편으로 순간 이동하는지 본다.
3. 스트라이크처럼 빠른 공을 네트 근처에서 만들어본다.
4. 네트에 닿아야 할 공이 반사되는지 확인한다.

### 완료 기준

- 네트 근처 손 충돌 후 공이 네트를 뚫고 지나가는 빈도가 눈에 띄게 줄어든다.
- 4터치 파울, 바닥 득점, 벽 반사는 기존처럼 동작한다.

## 문제 2. 빠른 공에 대한 `swept collision`이 없음

### 원인

현재 네트 충돌은 현재 프레임의 공 중심만 기준으로 검사한다.

```python
nearest_x = min(max(ball.x, net_left), net_right)
nearest_y = min(max(ball.y, net_top), net_bottom)
```

즉, 이전 프레임 위치에서 현재 프레임 위치까지의 이동 경로를 보지 않는다.

공이 충분히 빠르면 다음 상황이 가능하다.

```text
이전 프레임: 네트 왼쪽
현재 프레임: 네트 오른쪽
현재 위치 기준으로는 네트와 겹치지 않음
결과: 네트 통과
```

이 현상을 `tunneling`이라고 본다.

### 해결책 2-A. 이전 공 위치 저장

공 이동 전 위치를 저장한다.

```python
previous_ball_x = ball.x
previous_ball_y = ball.y
```

이후 네트 충돌에서 현재 위치뿐 아니라 이전 위치도 함께 사용한다.

### 해결책 2-B. 네트 세로면 통과 검사

공 중심이 이전 프레임과 현재 프레임 사이에서 네트 x 범위를 지나갔는지 검사한다.

핵심 조건:

- 공이 네트 높이 범위 안에 있다.
- 공의 이동 선분이 네트의 좌우 충돌 범위를 가로질렀다.
- 공이 네트 상단보다 아래쪽으로 지나갔다.

예시 개념:

```text
net_left - ball.radius <= x <= net_right + ball.radius
net_top <= y + ball.radius <= net_bottom
```

`P1 -> P2` 방향이면 오른쪽으로 이동하는 공이다.

```python
if previous_x + radius <= net_left and current_x + radius >= net_left:
    # 왼쪽에서 네트에 충돌
```

`P2 -> P1` 방향이면 왼쪽으로 이동하는 공이다.

```python
if previous_x - radius >= net_right and current_x - radius <= net_right:
    # 오른쪽에서 네트에 충돌
```

### 해결책 2-C. 충돌 시 위치 보정

네트 통과가 감지되면 공을 네트 바깥으로 되돌린다.

왼쪽에서 오른쪽으로 이동 중이면:

```python
ball.x = net_left - ball.radius
ball.vx = -abs(ball.vx) * wall_bounce
```

오른쪽에서 왼쪽으로 이동 중이면:

```python
ball.x = net_right + ball.radius
ball.vx = abs(ball.vx) * wall_bounce
```

### 해결책 2-D. 네트 상단 통과 검사

공이 네트 위쪽 모서리를 빠르게 스치면 세로면이 아니라 상단면 충돌로 처리해야 한다.

네트 상단 주변에서는 다음 기준을 둔다.

- 공이 `net_top` 근처에 있음
- 공의 아래쪽이 `net_top`을 통과함
- 공의 x 위치가 네트 폭 근처에 있음

충돌 시:

```python
ball.y = net_top - ball.radius
ball.vy = -abs(ball.vy) * ceiling_bounce
```

### 장점

- 빠른 공이 얇은 네트를 건너뛰는 문제를 직접 해결한다.
- 손 판정 반경이나 공 속도를 더 올려도 안정성이 좋아진다.

### 한계

- 구현 난이도가 해결책 1보다 높다.
- 잘못 구현하면 공이 네트 근처에서 부자연스럽게 튀거나 끼일 수 있다.
- 디버그 로그와 단계별 테스트가 필요하다.

## 개발 단계 제안

### Phase A. 손 충돌 후 네트 재검사

목표:

- 손 충돌로 공이 네트 반대편에 밀리는 문제를 먼저 줄인다.

작업:

- `_handle_hand_ball_collisions()`가 `bool`을 반환하게 변경
- 충돌 발생 시 `_update_ball()`에서 `_handle_net_collision()` 재호출
- 4터치 파울 발생 시에는 재호출하지 않음
- 로그 추가

로그 예시:

```text
ver4:net_recheck_after_hand_collision player=P1
```

테스트:

- 네트 바로 옆에서 공을 손으로 쳐본다.
- 관통 빈도가 줄었는지 확인한다.

완료 기준:

- 손 충돌 직후 네트 관통이 줄어든다.
- 기존 득점/4터치 파울이 깨지지 않는다.

구현 기록:

- `_handle_hand_ball_collisions()`가 충돌 발생 여부를 `bool`로 반환하게 변경했다.
- 손 충돌이 있었고 `rally_state == "playing"`이면 `_handle_net_collision()`을 한 번 더 호출한다.
- 4터치 파울처럼 손 충돌 직후 득점 상태가 되면 네트 재검사를 건너뛴다.
- 재검사 시 `ver4:net_recheck_after_hand_collision` 로그를 남긴다.

검증:

- `ver4_volleyball.py` 컴파일 통과
- 손 충돌 함수가 충돌 시 `True`를 반환하는지 단독 확인

### Phase B. 네트 관통 재현 로그 추가

목표:

- 실제로 `tunneling`이 발생하는지 로그로 확인한다.

작업:

- 공 이동 전 위치 저장
- 이전 x와 현재 x가 네트 영역을 가로질렀는지 기록
- 네트 충돌이 발생하지 않았는데 네트 x를 통과한 경우 warning 로그 출력

로그 예시:

```text
ver4:net_tunnel_suspected prev=(920.0, 610.0) curr=(990.0, 615.0) v=(58.0, 3.0)
```

테스트:

- 빠른 스트라이크로 네트 근처를 통과시킨다.
- 로그가 찍히는지 확인한다.

완료 기준:

- 실제 관통 상황을 로그로 추적할 수 있다.

### Phase C. 세로면 `swept collision` 구현

목표:

- 빠른 공이 네트 좌우면을 한 프레임에 건너뛰지 못하게 한다.

작업:

- `_handle_net_collision(previous_ball_position=None)` 형태로 확장
- 이전 위치가 있으면 세로면 통과 검사 실행
- 통과 감지 시 위치와 속도 보정
- 기존 현재 위치 기반 충돌은 유지

테스트:

- 빠른 스트라이크를 네트에 맞혀본다.
- 네트 관통 없이 좌우로 튕기는지 확인한다.

완료 기준:

- 빠른 수평 이동 공이 네트를 통과하지 않는다.
- 네트 위로 넘기는 공은 정상적으로 넘어간다.

구현 기록:

- 공 이동 전 `previous_ball_position`을 저장한다.
- `_handle_net_collision(previous_ball_position=...)` 형태로 확장했다.
- 이전 위치와 현재 위치 사이에서 공의 좌우 edge가 네트 면을 가로질렀는지 검사한다.
- `P1 -> P2` 방향은 네트 왼쪽 면, `P2 -> P1` 방향은 네트 오른쪽 면 기준으로 보정한다.
- 관통이 감지되면 공을 네트 바깥으로 되돌리고 x속도를 반사한다.
- 충돌 시 `ver4:net_swept_collision` 로그를 남긴다.

검증:

- `ver4_volleyball.py` 컴파일 통과
- 왼쪽에서 오른쪽으로 빠르게 통과하는 케이스에서 `x=918.0`, `vx=-56.8`로 보정 확인
- 오른쪽에서 왼쪽으로 빠르게 통과하는 케이스에서 `x=1002.0`, `vx=56.8`로 보정 확인

### Phase D. 상단면 `swept collision` 구현

목표:

- 네트 위쪽 모서리 근처에서 빠르게 스치는 공을 안정적으로 처리한다.

작업:

- 이전 위치와 현재 위치 기준으로 공의 아래쪽이 `net_top`을 통과했는지 검사
- 네트 x 범위 근처에서만 상단 충돌 적용
- 충돌 시 공을 네트 위로 보정하고 y속도를 반사

테스트:

- 공이 네트 꼭대기를 스치게 쳐본다.
- 위로 튕기는지, 이상하게 끼지 않는지 확인한다.

완료 기준:

- 네트 꼭대기 부근 충돌이 납득 가능한 수준으로 동작한다.

## 권장 구현 순서

1. Phase A부터 구현한다.
2. 실제 플레이 테스트로 관통 빈도를 확인한다.
3. 관통이 아직 남으면 Phase B 로그를 추가한다.
4. 로그로 `tunneling`이 확인되면 Phase C를 구현한다.
5. 네트 상단 문제가 남을 때만 Phase D를 구현한다.

## 현재 추천

바로 `swept collision`까지 들어가기보다, 먼저 Phase A를 구현하는 것을 추천한다.

이유:

- 최근 손 판정 반경을 `96`으로 키운 뒤 문제가 더 잘 보일 가능성이 높다.
- 현재 구조상 손 충돌 후 공 위치 이동이 가장 직접적인 관통 원인이다.
- Phase A는 수정 범위가 작고 되돌리기도 쉽다.

Phase A 이후에도 관통이 남으면, 그때 Phase B와 Phase C로 넘어가는 것이 안전하다.
