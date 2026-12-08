# 📅 2026-12-07 일일 개발 일지: Isaac Lab RL 장애물 회피 실험 → Nav2 MPPI 선회 튜닝 & WebUI 수동 이동

- **작성일**: 2026-12-07 | **작성자**: `ROS2_JW` | **릴리즈**: `v1.4.15`
- **대상 티어**: Tier 1 (Pi 5 `:9999` WebUI · `jta_bringup` Nav2 MPPI) · Tier 3 (노트북 Isaac Lab `3.0.0` RL · ROS 2 ONNX 추론)

---

## 1. 오늘 완료한 핵심 작업

### 1.1 Isaac Lab `3.0.0` RL 장애물 회피 (`Jta-WaffleNav-Direct`) V2~V4-fix 실험
- **시각화 및 기본 정책 안정화**:
  - `~/isaac_lab_ws/run_play.sh`: `--num_envs 16 → 8`로 조정해 `viser` 재생 시인성 확보.
  - `~/isaac_lab_ws/waffle_rl/rsl_rl_ppo_cfg.py`: `init_std: 1.0 → 0.5`, `entropy_coef: 0.005 → 0.001` 튜닝 → 직진 떨림 해소 및 `Mean action std` `3.05 → 0.40` 수렴.
- **V2 (`2026-12-07_07-20-47`) & V3 (`2026-12-07_07-42-57`)**:
  - 실기 스펙(`max_linear_vel=0.16 m/s`, `max_angular_vel=0.90 rad/s`, `LDS-01` 5Hz `lidar_hold_steps=6`, 얇은 의자 다리 `r=0.025m`, `near_pen 0.28m`) 반영.
  - V2(`Mean reward +52.26~+55.30`), V3(`+30.46~+31.69`) 수렴. 실기 주행에서 목표 도달(`dist=0.201m`)을 확인했으나, **① 의자 다리 하단 바퀴(+3cm)의 2D LiDAR 사각지대 걸림**, **② 다리 밀집 구간 LiDAR 플리커링/떨림**, **③ 충돌 즉시 리셋 구조로 인한 후진 탈출 미학습** 한계 식별.
- **V4 (`2026-12-07_08-07-50`, 500 iter / 176s) → V4-fix (`2026-12-07_08-32-39`, 500 iter / 184.81s)**:
  - `waffle_nav_env_cfg.py`: `num_obstacles = 10`, 바닥 바퀴 반영 `collision_radii = (0.055x4, 0.060x4, 0.24x2)`, 후진 허용 `min_linear_vel = -0.10`.
  - V4는 `-3.0/step` 무한 접촉 패널티로 미수렴(`Mean reward -166.22`, `std 2.36`).
  - V4-fix(`in_contact -0.4/step`, 연속 접촉 `45스텝(1.5s)` 타임아웃 `-10.0` + 리셋, `ang_smooth -0.15`, `ang_pen -0.05`) 적용 후 **`Mean reward +19.28 ~ +23.35`**, **`Mean action std 0.23 ~ 0.24`**, `Mean episode length 219.08 ~ 246.20`으로 수렴 성공.

### 1.2 Standalone ROS 2 Humble ONNX 추론 노드 구축 & 실기 검증
- **단일 파일 ONNX 번들링**: `models/waffle_nav_policy.onnx` (`152,981 bytes`) 생성, `cv2.dnn.readNetFromONNX` 추론 및 `waffle_onnx_nav_node.py` 문법/스모크 테스트 통과.
- **실기 검증 및 아키텍처 선회(Pivot) 결정**:
  - 실기 테스트 중 전방 `0.174m` 장애물에서 `Turn-only shield` 발동 및 심실내 물리 환경(+3cm 바닥 바퀴 사각지대, 5Hz LiDAR 플리커링, Sim-to-Real 갭)으로 인해 순수 2D LiDAR 기반 RL 단일 제어의 실주행 신뢰성이 충분하지 않음을 확인.
  - 이에 따라 **RL 정책의 실기 프로덕션 적용은 중단**하고, 검증된 **Nav2 `MPPIController` + `Dual Costmap` 기반으로 선회하여 파라미터를 정밀 튜닝**하기로 결정.

### 1.3 의자 다리·바닥 바퀴(+3cm) 대응 Nav2 MPPI 튜닝 & Pi 5 배포
- [nav2_params.yaml](../../src/pi5/jta_bringup/config/nav2_params.yaml) 수정 및 `<PI_USER>@<PI5_IP>` (`src/` & `install/`) 반영:
  - **`local_costmap`**: `robot_radius: 0.145 → 0.165` (+2cm), `inflation_radius: 0.25 → 0.30`, `cost_scaling_factor: 7.0 → 5.5` (좁은 틈 통과는 유지하되 보이지 않는 +3cm 바닥 바퀴를 여유 있게 우회)
  - **`global_costmap`**: `robot_radius: 0.145 → 0.160`, `inflation_radius: 0.19 → 0.24`, `cost_scaling_factor: 15.0 → 8.0`
  - **`MPPIController` (`FollowPath`)**: `CostCritic.cost_weight: 4.0 → 5.5` (`near_goal_distance: 1.0 → 0.8`), `PathAlignCritic: 9.0 → 7.0`, `PathFollowCritic: 5.0 → 6.0`, `PreferForwardCritic: 5.0 → 3.5`, `wz_std: 0.4 → 0.5`

### 1.4 Pi 5 WebUI 수동 클릭 이동 기능 실기 배포
- [web_monitor_server.py](../../src/laptop/web/web_monitor_server.py): `POST /api/nav_xy`, `self.goal_pose_pub` (`/goal_pose`), `send_xy_goal()` 추가 (`python3 -m py_compile` 통과).
- [map.html](../../src/laptop/web/static/map.html): 상단 `📍 수동 이동모드` 토글(`toggleManualClickNav`), `sendManualXyGoal()`, 시안색 목표 마커, `pointerup` 클릭-드래그 구분 추가.
- `<PI_USER>@<PI5_IP>:~/jta_web/` 배포 및 `systemctl is-active jta-web-monitor` → `active` 확인.
