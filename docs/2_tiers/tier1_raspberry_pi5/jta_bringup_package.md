# 🤖 Raspberry Pi 5: `jta_camera` & `jta_bringup` 패키지화 및 부팅 자동 실행 기술 명세서

> **문서 버전**: v1.4.16  
> **점검일**: 2026-12-08  
> **대상 기기**: Raspberry Pi 5 (`<PI5_IP>:22`, 계정: `<PI_USER>`, 컨테이너: `distrobox humble`)  
> **작성자**: `ROS2_JW`

### 📋 문서 버전 관리 (Document Version Control)
| 문서 버전 | 개정&nbsp;일자 | 작성자 | 문서 상태 | 변경 및 개정 내역 |
| :---: | :---: | :---: | :---: | :--- |
| `v1.0.0` | 26&#8209;11&#8209;04 | ROS2_JW | Approved | • `jta_camera`, `jta_bringup` 패키지 모듈화 및 `systemd` Linger 무인 자동 기동 명세 제정 |
| `v1.4.1` | 26&#8209;11&#8209;16 | ROS2_JW | Approved | • `nav2.launch.py`, `nav2_params.yaml`, `auto_localizer.py` 통합 및 CycloneDDS·AMCL 실주행 튜닝 반영 |
| `v1.4.2` | 26&#8209;11&#8209;17 | ROS2_JW | Approved | • `patrol_node` 순찰 추가, AMCL 납치 복구(`recovery_alpha`) 및 `recoveries_server` 정정 |
| `v1.4.4` | 26&#8209;11&#8209;17 | ROS2_JW | Approved | • `nav2_params.yaml` `MPPIController` 전환 (`batch_size: 600`, `time_steps: 25`, `vx_min: -0.10`) |
| `v1.4.5` | 26&#8209;11&#8209;18 | ROS2_JW | Approved | • Pi 5 MPPI 실주행 검증, Costmap 좁은 틈 우회 완화(`robot_radius: 0.19`), `KeepoutFilter`/`SpeedFilter` 스캐폴딩 반영 |
| `v1.4.7` | 26&#8209;11&#8209;19 | ROS2_JW | Approved | • Nav2 `behavior_server` 정정(`simulate_ahead_time: 0.5`)·좁은공간 탈출 튜닝(`robot_radius: 0.145`, `inflation: 0.19`, `planner 2Hz`), `patrol_node` 최단거리·선택 WP(`enabled`)·Option B 내부취소 추적·3초확정 20초 추종(40초 쿨다운, IDLE 포함) 반영 |
| `v1.4.8` | 26&#8209;11&#8209;20 | ROS2_JW | Approved | • `speaker_node` 부팅 볼륨(`80%→95%`), `patrol_node` 지정순찰(`custom_order`)·추적 종료 `/tts/say` `"추적을 종료합니다."`·사람 감지 `1.7m(176px)` 통일 및 `FOLLOWING` 중 `/yolo/zone_enable=True` 유지 반영 |
| `v1.4.9` | 26&#8209;11&#8209;23 | ROS2_JW | Approved | • `nav2_params.yaml` `vision_scan`(`/vision/scan`) 바닥장애물 레이어, `patrol_node` `/gesture/cmd`·`10.5V` 저전압 `dock` 복귀, `1.2m(250px)/30초/50초` 통일 및 Pi 5 `jta-web-monitor.service`(`inner_webui_launch.sh`) 부팅 자동화 반영 |
| `v1.4.10` | 26&#8209;11&#8209;24 | ROS2_JW | Approved | • Pi 5 실기 부팅/내부 런처(`inner_*_launch.sh`)·`pi5_power_daemon.py`·`patrol_waypoints.yaml`(`dock`)·`detection_zones.json`·마스크(`keepout_mask.*`/`speed_mask.*`) 1:1 백업, `speaker_node` `~/music/song` 랜덤 선곡+인트로 TTS 및 `dobingda.mp3` Edge-TTS 안내 음성 대체 반영 |
| `v1.4.11` | 26&#8209;11&#8209;24 | ROS2_JW | Approved | • `nav2_params.yaml` `local_costmap` `vision_obstacle_layer` 분리, `MPPI` `CostCritic: 4.0`/`PathAlignCritic: 9.0`, `inflation_radius: 0.25`/`cost_scaling_factor: 7.0` 튜닝 반영 |
| `v1.4.12` | 26&#8209;11&#8209;24 | ROS2_JW | Approved | • `stop.sh` CycloneDDS+`/motor_power false`, `patrol_node` `atan2` 우측 라이다 사각 해소·`goal_seq` 경합 차단·저전압 가드·`SIGTERM` 안전정지·추종종료 `"stop"`, `auto_localizer`/`camera_node` `monotonic()` 안정화, `run_robot_autostart.sh` 선행 중복검사, `speaker_node` `UACDemoV10`·`8s` 타임아웃·`dobingda0.mp3 ➔ dobingda.mp3` 순차재생, `pi5_power_node` `/pi5/system_state`, `nav2_params` `raytrace 0.0`·`20Hz`·`base_footprint` 통일 반영 |
| `v1.4.15` | 26&#8209;12&#8209;07 | ROS2_JW | Approved | • Isaac Lab RL·ONNX 실기 검증 후 Nav2 `MPPIController` 선회 확정 및 의자 다리·바닥 바퀴(+3cm) 대응 `nav2_params.yaml` 튜닝(`local_costmap` `robot_radius: 0.165`/`inflation: 0.30`/`cost_scaling: 5.5`, `global_costmap` `robot_radius: 0.160`/`inflation: 0.24`/`cost_scaling: 8.0`, `MPPI` `CostCritic: 5.5`/`PathAlign: 7.0`/`PathFollow: 6.0`/`PreferForward: 3.5`/`wz_std: 0.5`) 반영 |
| **`v1.4.16`** | 26&#8209;12&#8209;08 | **ROS2_JW** | **Approved** | • `nav2_params.yaml` MPPI 3차 타이트 튜닝(`robot_radius: 0.145`, `inflation: 0.23`, `cost_scaling: 8.0`, `temperature: 0.45`, `CostCritic: 3.8`)·AMCL 경량화(`sigma_hit: 0.18`, `max_particles: 3000`, `max_beams: 90`), `patrol_node` `WP`+반응형 `FREE_ROAM` 듀얼 모드(`/scan`+`/vision/scan` 융합) 및 `auto_localizer` 시차 전진·yaw 공분산 수렴 개선 반영 |

---

## 1. 개요 및 설계 목적

본 문서는 Raspberry Pi 5(Tier 1 AMR 로봇 플랫폼)에서 단독 실행되던 IMX219 CSI 카메라 스트리밍과 TurtleBot3 로봇 브링업을 **ROS 2 표준 패키지(`jta_camera`, `jta_bringup`)로 완전 모듈화/패키징**하고, **전원 부팅 시 하드웨어 연결 감지 후 Distrobox 컨테이너 내부에서 100% 무인 자동 실행(Autostart)**되도록 구축한 전체 엔지니어링 명세서입니다.

---

## 2. 시스템 아키텍처 및 하드웨어 파이프라인

```mermaid
flowchart LR
    %% 글로벌 테마 스타일링
    classDef hw fill:#1e293b,stroke:#64748b,stroke-width:2px,color:#f8fafc;
    classDef t1 fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#ecfdf5,font-weight:bold;
    classDef t2 fill:#312e81,stroke:#6366f1,stroke-width:2px,color:#e0e7ff;
    classDef t3 fill:#0c4a6e,stroke:#38bdf8,stroke-width:2px,color:#f0f9ff;

    subgraph Hardware ["🔌 Pi 5 하드웨어 I/O"]
        CAM["CSI 카메라 (IMX219)"]:::hw
        OCR["OpenCR 1.0 (/dev/ttyACM0)"]:::hw
        LDS["2D LiDAR (/dev/ttyUSB0)"]:::hw
    end

    subgraph Container ["📦 Distrobox humble (ROS 2)"]
        direction TB
        M_LAUNCH["<b>robot.launch.py</b><br>(Master Bringup)"]:::t1
        CAM_NODE["<b>camera_node</b><br>• C-LUT 화이트밸런스<br>• 640x480 @ 30fps Q90"]:::t1
        TB3_NODE["<b>turtlebot3_node</b><br>• /cmd_vel 모터 구동<br>• /odom, /tf 오도메트리"]:::t1
        LDS_NODE["<b>hlds_laser_publisher</b><br>• /scan (BEST_EFFORT)"]:::t1

        M_LAUNCH --> CAM_NODE
        M_LAUNCH --> TB3_NODE
        M_LAUNCH --> LDS_NODE
    end

    CAM --> CAM_NODE
    OCR --> TB3_NODE
    LDS --> LDS_NODE

    CAM_NODE ==>|"① 영상 압축 스트림"| JETSON["🟣 Jetson (Tier 2)<br>YOLO & VLM 추론"]:::t2
    TB3_NODE & LDS_NODE ==>|"② /scan, /odom"| LAPTOP["🔵 Laptop (Tier 3)<br>RViz2 3D 관제 & Nav2"]:::t3
```

---

## 3. ROS 2 패키지 구조 및 상세 소스 코드 분석

### 3.1 패키지 디렉토리 구조
패키지 경로: `~/ros2_ws/src/`

```text
ros2_ws/src/
├── jta_camera/                         # CSI 카메라 전용 초저지연 ROS 2 패키지
│   ├── package.xml
│   ├── setup.cfg
│   ├── setup.py                        # camera_node 엔트리포인트 등록
│   ├── resource/jta_camera
│   ├── jta_camera/
│   │   ├── __init__.py
│   │   └── camera_node.py              # V4L2 RAW + C-LUT 화이트밸런스 스트리머
│   └── launch/
│       └── camera.launch.py            # 파라미터 제어 및 respawn=True 탑재
│
└── jta_bringup/                        # 원터치 마스터 브링업 패키지
    ├── package.xml                     # 의존성: turtlebot3_bringup, jta_camera
    ├── setup.cfg
    ├── setup.py
    ├── resource/jta_bringup
    └── launch/
        └── robot.launch.py             # 모터 + 라이다 + 카메라 일체형 통합 런처
```

---

### 3.2 핵심 소스 코드 분석

#### (1) `jta_camera/camera_node.py` (초저지연 CSI 드라이버)
* **하드웨어 180도 플립 & 동적 엔티티 탐색**: OpenCV 소프트웨어 회전(`cv2.rotate`) 대신 `v4l2-ctl` subdev 하드웨어 레지스터를 직접 반전(`hflip=1, vflip=1`)하여 **CPU 연산 부하 0% 달성**. `get_imx219_info()`로 하드코딩(`imx219 10-0010`) 없이 재부팅마다 변하는 미디어 장치/엔티티명을 동적 탐색합니다.
* **초고속 C-LUT 화이트밸런스 & 안정화 (`v1.4.12`)**: 라즈베리파이 5 RP1 칩의 RAW8(BA81) 비트맵을 직수신하고 고정 변환 룩업테이블(LUT)을 적용하여 ~3ms 이내 BGR 변환 완료. `time.monotonic()` 프레임 페이싱, `rclpy.spin_once(self, timeout_sec=0.0)` 논블로킹 스핀 및 종료 시 `proc.wait(timeout=2.0)` + `kill()`을 적용했습니다.
* **JPEG Quality 90 압축 스트리밍**: 640×480 JPEG(Q90) · 15 FPS 단일 스트림으로 Wi-Fi 대역폭을 ~3.5Mbps 수준으로 유지해 100Mbps 공유기 환경에서도 안정 송출.

#### (2) `jta_camera/launch/camera.launch.py`
카메라 장치 일시 순단 시 자동 복구되도록 `respawn` 보호 장치 탑재:
```python
camera_node = Node(
    package='jta_camera',
    executable='camera_node',
    name='camera_publisher_node',
    output='screen',
    parameters=[{
        'width': LaunchConfiguration('width'),
        'height': LaunchConfiguration('height'),
        'jpeg_quality': LaunchConfiguration('jpeg_quality'),
        'flip_h': 1,
        'flip_v': 1,
    }],
    respawn=True,         # 카메라 프로세스 크래시 시 자동 부활
    respawn_delay=2.0
)
```

#### (3) `jta_bringup/launch/robot.launch.py` (원터치 마스터 런처)
기존 TurtleBot3 Waffle의 Bringup 런치와 방금 구축한 `jta_camera`를 하나의 런치 파일로 통합:
```python
def generate_launch_description():
    tb3_bringup_dir = get_package_share_directory('turtlebot3_bringup')
    jta_camera_dir = get_package_share_directory('jta_camera')

    env_tb3_model = SetEnvironmentVariable('TURTLEBOT3_MODEL', 'waffle')
    env_lds_model = SetEnvironmentVariable('LDS_MODEL', 'LDS-01')

    # 1. 터틀봇3 기본 브링업 (OpenCR 모터/오도메트리 + 라이다 + 로봇 TF)
    tb3_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(tb3_bringup_dir, 'launch', 'robot.launch.py'))
    )

    # 2. JTA 초저지연 CSI 카메라 브링업
    camera_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(jta_camera_dir, 'launch', 'camera.launch.py')),
        launch_arguments={'width': '640', 'height': '480', 'jpeg_quality': '90', 'target_fps': '15'}.items()
    )

    return LaunchDescription([env_tb3_model, env_lds_model, tb3_launch, camera_launch])
```

---

## 4. 부팅 시 자동 실행(Autostart) 매커니즘 및 안정성 보호

하드웨어 I/O가 물리적으로 연결되기도 전에 ROS 노드가 성급히 기동되어 크래시 나는 문제를 방지하기 위해 **선제적 하드웨어 폴링 및 3단계 안전 시퀀스**를 적용했습니다.

```mermaid
sequenceDiagram
    participant Power as 전원 ON (PD 배터리)
    participant Host as Pi 5 호스트 OS (Ubuntu)
    participant HW as OpenCR (/dev/ttyACM0)
    participant Distro as Distrobox humble
    participant Master as jta_bringup (robot.launch.py)

    Power ->> Host: 부팅 시작
    Host ->> Host: cron @reboot 트리거 (~/run_robot_autostart.sh)
    Note over Host: 10초 대기 (OS 커널 및 네트워크 초기화)
    loop OpenCR 연결 확인 (최대 15초 폴링)
        Host ->> HW: /dev/ttyACM0 존재 여부 체크
    end
    Host ->> Host: 기존 실행 프로세스 중복 검사
    Host ->> Distro: distrobox enter humble -- bash -c 'ros2 launch ...'
    Distro ->> Master: CycloneDDS Unicast 환경 로드 후 백그라운드 런치
    Master -->> Host: ~/robot_autostart.log 에 실시간 기록
```

### 4.1 핵심 자동 실행 스크립트 (`~/run_robot_autostart.sh` ➔ `inner_robot_launch.sh`)

* **레포 1:1 백업본**: [`src/pi5/scripts/run_robot_autostart.sh`](../../../src/pi5/scripts/run_robot_autostart.sh), [`src/pi5/scripts/inner_robot_launch.sh`](../../../src/pi5/scripts/inner_robot_launch.sh), [`src/pi5/scripts/inner_nav2_launch.sh`](../../../src/pi5/scripts/inner_nav2_launch.sh), [`src/pi5/scripts/inner_slam_launch.sh`](../../../src/pi5/scripts/inner_slam_launch.sh), [`src/pi5/utils/pi5_power_daemon.py`](../../../src/pi5/utils/pi5_power_daemon.py)

```bash
#!/bin/bash
# [Raspberry Pi 5] 부팅 시 Distrobox humble 및 robot.launch.py 자동 실행 스크립트
export USER=<PI_USER>
export HOME=~
export XDG_RUNTIME_DIR=/run/user/1000
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

sleep 5

# 0. 선행 중복 실행 체크 (v1.4.12: 플래그 삭제 및 fuser -k 이전 최상단 배치)
RUNNING=$(pgrep -f "robot.launch.py|turtlebot3_ros|hlds_laser_publisher" 2>/dev/null)
if [ -n "$RUNNING" ]; then
    echo "[autostart] Robot node is already running." >> ~/robot_autostart.log
    exit 0
fi

rm -f /dev/shm/pi5_boot_ceremony_done /tmp/pi5_boot_ceremony_done > /dev/null 2>&1

# 1. OpenCR 디바이스 연결 확인 (최대 15초 대기)
COUNT=0
while [ ! -e /dev/ttyACM0 ] && [ $COUNT -lt 15 ]; do
    sleep 1
    COUNT=$((COUNT + 1))
done

# 2. 호스트 백그라운드 전원 감시 데몬 기동 (/dev/shm/pi5_power.json 1초 갱신)
if ! pgrep -f "pi5_power_daemon.py" > /dev/null; then
    nohup /usr/bin/python3 ~/pi5_power_daemon.py > /dev/null 2>&1 &
fi

# 3. 포트 Pre-Clean 후 Distrobox 내부 런처 호출
fuser -k /dev/ttyACM0 /dev/ttyUSB0 /dev/video0 > /dev/null 2>&1
sleep 1

nohup distrobox enter humble -- ~/inner_robot_launch.sh > ~/robot_autostart.log 2>&1 &
echo "[autostart] Successfully initiated robot.launch.py at $(date)" >> ~/robot_autostart.log
```

### 4.2 Crontab 등록
```bash
@reboot ~/run_robot_autostart.sh
```

### 4.3 Pi 5 독립 WebUI (`:9999`) 시스템 데몬 (`jta-web-monitor.service`)
* **시스템 유닛**: `/etc/systemd/system/jta-web-monitor.service` (레포 백업: [`src/pi5/scripts/jta-web-monitor.service`](../../../src/pi5/scripts/jta-web-monitor.service), `WantedBy=multi-user.target`, `User=<PI_USER>`, `After=user@1000.service`, `Restart=always`, `RestartSec=5`)
  * `ExecStartPre` 및 `ExecStopPost`로 기존 `:9999` / `web_monitor_server.py` 잔류 프로세스를 선제·사후 정리하여 `systemctl restart` 시 포트 바인딩 충돌을 차단합니다.
* **컨테이너 내부 런처**: `~/inner_webui_launch.sh` (레포 백업: [`src/pi5/scripts/inner_webui_launch.sh`](../../../src/pi5/scripts/inner_webui_launch.sh))
  * Distrobox `humble` 내부에서 ROS 2 Humble 및 CycloneDDS Unicast 환경(`config/cyclonedds.xml`)을 로드한 뒤 `~/jta_web/web_monitor_server.py`(`0.0.0.0:9999`)를 기동합니다.
* **운영 검증**: `enabled`/`active`, `0.0.0.0:9999 LISTEN`, `GET /api/health` ➔ `ALL_GREEN` 확인 (코드 수정 후에는 `scripts/sync_to_robot.sh pi5`로 `~/jta_web/` 동기화 및 서비스 재시작).

### 4.4 Pi 5 현장 설정 & Costmap 필터 마스크 1:1 백업
* **순찰/탐지 설정**: [`patrol_waypoints.yaml`](../../../src/pi5/jta_bringup/config/patrol_waypoints.yaml) (`dock` 충전소 좌표 포함, `WP1~WP7`), [`detection_zones.json`](../../../src/pi5/jta_bringup/config/detection_zones.json) (사람 탐지 구역 2개)
* **Costmap 필터 마스크**: [`maps/keepout_mask.{pgm,yaml}`](../../../maps/keepout_mask.yaml), [`maps/speed_mask.{pgm,yaml}`](../../../maps/speed_mask.yaml) (`nav2.launch.py` 기본 로드)

---

## 5. 실전 운영 및 유지보수 가이드

### 5.1 실시간 로그 모니터링
```bash
# Pi 5 터미널에서 실행 로그 확인
tail -f ~/robot_autostart.log
```

### 5.2 프로세스 상태 확인
```bash
ps aux | grep -E "turtlebot3|camera_node|laser"
```
* **정상 기동 시 동작 노드**:
  1. `turtlebot3_ros` (OpenCR 통신, `/dev/ttyACM0`)
  2. `hlds_laser_publisher` (LDS-01 2D 라이다)
  3. `camera_node` (IMX219 640x480 압축 영상 스트리밍)

### 5.3 수동 비상 정지 및 수동 기동
* **비상 정지 (`stop.sh`, `v1.4.12` 호스트/컨테이너 겸용 CycloneDDS E-Stop)**:
  * `ROS_DOMAIN_ID=30`, `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`, `CYCLONEDDS_URI=file://~/cyclonedds.xml` 자동 로드 및 `0.35s` DDS 매칭 대기 후 `/motor_power false` · `/patrol/set_enabled false` · `/navigate_to_pose/_action/cancel_goal` · `/cmd_vel 0.0` ×5 ×2회를 실행합니다.
  ```bash
  ~/stop.sh
  pkill -f robot.launch.py
  ```
  * **수동 재시작**:
  ```bash
  ~/run_robot_autostart.sh
  # 또는 CLI 대화형 실행
  rosgo
  ```

---

## 6. Nav2 통합 런치 · `patrol_node` · 오디오 & 실측 전원 감시 (`v1.4.7 ~ v1.4.16`)

* **분리 기동 정책**: `robot.launch.py`의 `enable_nav2` 기본값은 `False`로 유지하고, 필요 시 `:9999` WebUI(PIN 또는 👍 엄지척)나 `ros2 launch jta_bringup nav2.launch.py`로 독립 기동합니다.
* **전역 초기 위치 추정 (`jta_bringup/auto_localizer.py`)**:
  * 기동 시 `/reinitialize_global_localization` 호출 후 `/request_nomotion_update` 5회 선행 필터링을 수행합니다.
  * `enable_spin:=True` 시 `0.40 rad/s`로 회전(5Hz LDS-01 스캔 왜곡 방지)하며 1.2초 간격으로 `nomotion_update`를 보조 호출하고, 1차 회전(8s) 미수렴 시 `/scan` 정면 안전거리(`>= 0.55m`) 확인 후 2초 짧은 전진(`0.10 m/s`)으로 **시차(parallax)**를 확보합니다. `cov_xy <= 0.06` & `cov_yaw <= 0.08`(최소 `5.0s` 보장, 최대 `25.0s`) 달성 또는 `SIGTERM`/`SIGINT`(`SignalHandlerOptions.NO`) 수신 시 즉시 정지(`/cmd_vel 0.0` × 5 + `rclpy.spin_once` 및 `0.25s` DDS 플러시 대기)합니다.
* **실주행 Costmap / MPPI / 바닥장애물 튜닝 (`config/nav2_params.yaml`)**:
  * **AMCL**: `max_particles: 3000`, `max_beams: 90`, `z_hit: 0.9`, `z_rand: 0.1`, `sigma_hit: 0.18`, `update_min_d: 0.08`, `update_min_a: 0.05`, `recovery_alpha_fast: 0.1`, `recovery_alpha_slow: 0.001`(Pi 5 경량화 및 주행 중 위치 이탈 시 자동 복구).
  * **로컬 컨트롤러 (`MPPIController`)**: `motion_model: "DiffDrive"`, `batch_size: 600`, `time_steps: 25`, `model_dt: 0.1`, `temperature: 0.45`, `vx_max: 0.16`, `vx_min: -0.10`(후진 탈출), `wz_max: 0.9`, `wz_std: 0.5`, Critics 8종 (`CostCritic: 3.8`, `near_goal_distance: 0.8`, `PathAlignCritic: 6.0`, `PathFollowCritic: 6.0`, `PathAngleCritic: 2.5`, `PreferForwardCritic: 4.2`로 좁은 구간 주저함 해소 및 코너 자연 회전 확보).
  * **`local_costmap` / `global_costmap`**: `local_costmap`은 `obstacle_layer`(`/scan`)와 **`vision_obstacle_layer` (`/vision/scan`, `combination_method: 1`, `obstacle 0.20~1.50m`, `raytrace 0.0~1.8m`)** 분리 및 `resolution: 0.025`, `robot_radius: 0.145`, `inflation_radius: 0.23`, `cost_scaling_factor: 8.0`; `global_costmap`은 `resolution: 0.05`, `robot_radius: 0.160`, `inflation_radius: 0.24`, `cost_scaling_factor: 8.0`, `KeepoutFilter`/`SpeedFilter` (`/keepout_filter_mask`, `/speed_filter_mask`) 결합.
  * **`behavior_server` & `waypoint_follower`**: 전 모듈 `robot_base_frame: base_footprint` 통일(Galactic 레거시 `bt_navigator` 키 제거), `behavior_server`(`nav2_behaviors/Spin|BackUp|Wait`, `simulate_ahead_time: 0.5`), `waypoint_follower.loop_rate: 20`(기존 200Hz 대비 Pi 5 CPU 절감).
* **다중·지정 순찰 / 반응형 자유주행(`FREE_ROAM`) / ArUco 제어 (`jta_bringup/patrol_node.py`, `config/patrol_waypoints.yaml`)**:
  * `nav2.launch.py`에서 `enable_patrol:=True`, `patrol_auto_start:=False`(IDLE 대기)로 기동되며, `drive_mode`(`WP` | `FREE_ROAM`, `/patrol/set_drive_mode`, `/patrol/drive_mode`) 전환을 지원합니다.
  * **`FREE_ROAM` (20Hz)**: 웨이포인트 없이도 `/scan` + Jetson `/vision/scan`(`15.04Hz`, `BEST_EFFORT`)을 정면 `±35°` 2nd-min으로 융합해 `0.38~0.75m` 사전 감속 연속 커브 회피·측면 `0.38m` 벽 밀어내기·`0.24m` 후진·`0.17m` 비상정지를 수행하며, 기존 AMCL·사람 3초 추종(`FREE_ROAM` 자동 복귀)·`/gesture/cmd`·`10.5V` `dock` 복귀를 그대로 유지합니다.
  * **라이다·상태 경합·종료 가드 (`v1.4.12`)**: `_scan_cb()` `math.atan2(math.sin(a), math.cos(a))` 정규화로 LDS-01 우측 전방(`335~359°`) 사각 해소, `goal_seq`/`kind` 추적으로 `DOCK_RETURN`/`GOTO_WP` `single_goal_active` 덮어쓰기·응답 경합 차단, `low_volt_returning`/`single_goal_active` 중 사람 추종 진입 차단, `SignalHandlerOptions.NO` + `SIGTERM`/`SIGINT` 안전 정지 보장.
  * **사람 근접 추종**: 탐지구역 내 `1.2m(bh >= 250px)` 사람 `3.0초` 연속 감지 확정 시 `30초` 비주얼 서보잉 추종(종료 시 `"추적을 종료합니다."` TTS + `/play/sound "stop"` 발행, 확정 시점 기준 `50초` 쿨다운).
  * **ArUco 명령 연동 (`/gesture/cmd`)**: `ESTOP` 수신 시 Goal 취소·정지·TTS, `GOTO_WP` 수신 시 등록 WP 1~10 단일 이동·도착 TTS.
  * **저전압 자동 복귀 (`dock`)**: `/battery_state` `9.0V < V <= 10.5V` `5.0초` 연속 지속 시 1회 래치 후 `patrol.dock` 좌표로 자율 복귀(`DOCK_RETURN` / `DOCKED` + TTS, `11.5V` 회복 시 래치 해제).
* **부팅 세레머니 & 사람 감지 음원 (`speaker_node.py`, `v1.4.10 ~ v1.4.12`)**:
  * **오디오 안정화**: `amixer -c UACDemoV10`(폴백 `-c 0`) 카드명 지정, `proc_lock` 기반 원자적 오디오 프로세스 교체, Edge-TTS `asyncio.wait_for(..., timeout=8.0)`, `finally` 종료 정리.
  * **랜덤 선곡 + 인트로 TTS**: `/dev/shm/pi5_boot_ceremony_done` 부재 시 `~/music/song` 내 `.mp3`/`.wav` 중 1곡을 무작위 선곡(폴백 없음) ➔ `80%` 볼륨 *"노래 한 곡 듣고 가시죠."* Edge-TTS ➔ `1.0초` 대기 ➔ 완곡 재생(`"stop"` 즉시 스킵) ➔ `95%` *"시스템을 동작합니다."* 발화.
  * **`dobingda` 순차 재생**: 사람 근접 `/play/sound "dobingda"` 수신 시 **`dobingda0.mp3`**(`ko-KR-SunHiNeural` 4단 안내 멘트) 완곡 후 **`dobingda.mp3`**를 순차 재생하며, 추종 종료 등으로 `"stop"` 신호 수신 시 즉시 취소합니다.
* **실측 전원·열 상태 발행 (`pi5_power_node.py`, `v1.4.12`)**:
  * `/pi5/battery_state`와 함께 1Hz 주기 `/pi5/system_state`(`std_msgs/String` JSON)로 `vcgencmd get_throttled` 실측 16진수 값 및 한국어 디코딩 상태를 발행해 WebUI에 즉시 노출합니다(실기 검증에서 `5.18V` 정상 전압 하 `84.0°C` 열 쓰로틀링 `0xe0006` 즉시 포착).
