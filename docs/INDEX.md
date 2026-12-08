# 📚 ros2_JTA 중앙 기술 문서 포털 (Documentation Hub)

> **환영합니다!** 이 문서는 `ros2_JTA` 3-Tier 분산 자율주행 로봇 시스템의 모든 아키텍처 명세서, 기기별 하드웨어/소프트웨어 분석서, 일일 개발 일지 및 취업/면접 포트폴리오를 한눈에 탐색할 수 있는 **중앙 내비게이션 포털**입니다.  
> **엔지니어**: `ROS2_JW` | **점검일**: 2026-12-08

### 📋 문서 버전 관리 (Document Version Control)
| 문서 버전 | 개정&nbsp;일자 | 작성자 | 문서 상태 | 변경 및 개정 내역 |
| :---: | :---: | :---: | :---: | :--- |
| `v1.0.0` | 26&#8209;11&#8209;05 | ROS2_JW | Approved | • `docs/` 4대 티어(1_master, 2_tiers, 3_daily_review, 4_career) 중앙 포털 최초 신설 |
| `v1.4.1` | 26&#8209;11&#8209;16 | ROS2_JW | Approved | • CycloneDDS Unicast Peer, Lichtblick 관제, WebUI Nav2/SLAM 통합 일지 및 점검일 전수 동기화 |
| `v1.4.2` | 26&#8209;11&#8209;17 | ROS2_JW | Approved | • `patrol_node` 다중 웨이포인트 순찰, WebUI `/map` 3열 가두리·전압바, `foxglove-bridge.service` 자동 기동 및 AMCL 복구 반영 |
| `v1.4.3` | 26&#8209;11&#8209;17 | ROS2_JW | Approved | • `vlm_service_node.py` Option A(이벤트 우선 + 경량 추론) 튜닝 및 전체 문서 체계 전수 정합성 동기화 |
| `v1.4.4` | 26&#8209;11&#8209;17 | ROS2_JW | Approved | • Nav2 로컬 컨트롤러 `MPPIController` 전환 (`nav2_params.yaml` Pi 5 경량 튜닝) 반영 |
| `v1.4.5` | 26&#8209;11&#8209;18 | ROS2_JW | Approved | • MPPI 실주행 검증, Costmap 좁은 틈 우회 완화 튜닝, Keepout/Speed 마스크, WebUI `/map` 태블릿 관제 고도화 반영 |
| `v1.4.6` | 26&#8209;11&#8209;18 | ROS2_JW | Approved | • WebUI `/` 기본 실시간 맵 전환·`WP`/`위험구간` 2-Tab·대시보드 3단 VLM 채팅창(TTS 연동) 및 Jetson VLM `640×480` 순수 시각 우선 반영 |
| `v1.4.7` | 26&#8209;11&#8209;19 | ROS2_JW | Approved | • Nav2 `behavior_server` 정정·좁은공간 탈출 튜닝, AMCL 맵 정리·확장, 최단거리/선택 WP/3초확정 음성·20초 추종(40초 쿨다운, IDLE 포함), WebUI `LOCALIZING`·배지 교정, 전 문서 `Approved`/`26-xx-xx` 표준화 |
| `v1.4.8` | 26&#8209;11&#8209;20 | ROS2_JW | Approved | • WebUI 원본 JPEG 패스스루 + `<canvas>` YOLO 오버레이, `IS_PI5_LOCAL` Pi 5(`:9999`) 이전, 지정순찰(`custom_order`)·부팅 볼륨(`80%→95%`)·`1.7m` 통일 반영 |
| `v1.4.9` | 26&#8209;11&#8209;23 | ROS2_JW | Approved | • 상시 바닥장애물(`/vision/scan`), ArUco 카드(`0~10`)+한손(✋/👍) Nav2·자동순찰 제어, `10.5V` 저전압 `dock` 복귀, `OpenCR OFF` UI 교정 및 `1.2m/30s/50s` 통일 |
| `v1.4.10` | 26&#8209;11&#8209;24 | ROS2_JW | Approved | • Pi 5·Jetson 실기 스크립트/설정/마스크 1:1 백업 & `launch_yolo11n.sh` 배포 동기화, `speaker_node.py` 랜덤 부팅곡(`~/music/song`)+인트로 TTS 및 `dobingda.mp3` Edge-TTS 안내 음성 대체 |
| `v1.4.11` | 26&#8209;11&#8209;24 | ROS2_JW | Approved | • Nav2 `local_costmap` `vision_obstacle_layer` 분리, `MPPI` `CostCritic: 4.0`/`PathAlign: 9.0`, `floor_obstacle_node` `beam_hold_sec=0.0`·`lateral_padding_m=0.03` 및 `process_specification.md` 신설 |
| `v1.4.12` | 26&#8209;11&#8209;24 | ROS2_JW | Approved | • 3-Tier 안전 핫픽스(`stop.sh` CycloneDDS·`patrol_node` 우측 라이다/`goal_seq`/저전압·WebUI `/api/estop`·`run_robot_autostart.sh`), VLM Pure On-Demand·오프라인 `/tailwind.js`·실측 텔레메트리(`/pi5/system_state`·`/jetson/system_state`)·바닥감도 완화(`confirm=4f`, `raytrace 0.0`)·사람 카운트다운 HUD·`dobingda0.mp3 ➔ dobingda.mp3` 순차재생 및 하네스 `78 PASS` 전 문서 동기화 |
| `v1.4.13` | 26&#8209;11&#8209;26 | ROS2_JW | Approved | • `/map` 좌표창 상단 바닥 장애물 실시간 감도 슬라이더(기본 `사용 안 함(OFF)`, `/api/floor/config` ↔ `/vision/floor_config`) 및 Pi 5 WebUI 브릿지 기반 독립 텔레그램 봇 데몬(`jta-telegram-bot.service`, `/api/snapshot`) 실기 배포·검증 완료 |
| `v1.4.15` | 26&#8209;12&#8209;07 | ROS2_JW | Approved | • Isaac Lab RL·ONNX 실기 검증 후 실환경 제약으로 Nav2 MPPI 선회 확정, 의자 다리·바닥 바퀴(+3cm) 대응 `nav2_params.yaml` MPPI/Costmap 튜닝 및 WebUI `/map` 수동 클릭 이동(`📍 수동 이동모드`, `/api/nav_xy`) 실기 배포 |
| **`v1.4.16`** | 26&#8209;12&#8209;08 | **ROS2_JW** | **Approved** | • Nav2 MPPI 3차 타이트 튜닝(`robot_radius: 0.145`, `temperature: 0.45`, `CostCritic: 3.8`), `patrol_node` 반응형 `FREE_ROAM`+`WP` 듀얼모드(`/vision/scan` 융합), WebUI 모드 토글·Teleop 인터락(`409`) 및 `auto_localizer` 시차/AMCL 수렴 개선 실기 검증 |

---

## 🗺️ 전체 문서 디렉토리 맵

```mermaid
flowchart LR
    %% 글로벌 테마 스타일링
    classDef hub fill:#0f172a,stroke:#38bdf8,stroke-width:2px,color:#f8fafc,font-weight:bold;
    classDef m1 fill:#1e1b4b,stroke:#818cf8,stroke-width:2px,color:#e0e7ff;
    classDef t2 fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#ecfdf5;
    classDef d3 fill:#701a75,stroke:#f472b6,stroke-width:2px,color:#fdf2f8;
    classDef c4 fill:#78350f,stroke:#fbbf24,stroke-width:2px,color:#fffbeb;

    Hub["📚 docs 중앙 포털"]:::hub
    
    Hub ==> M["🌟 1_master (통합 뷰)"]:::m1
    M --> M1["master_specification.md (종합 명세)"]:::m1
    M --> M2["process_specification.md (실행 프로세스 명세)"]:::m1
    M --> M3["architecture_roadmap_v2.md (차기 로드맵)"]:::m1
    
    Hub ==> T["🤖 2_tiers (기기별 상세)"]:::t2
    T --> T1["tier1_raspberry_pi5 (센서/모터/전원)"]:::t2
    T --> T2_N["tier2_jetson_orin_nano (엣지 AI/VLM)"]:::t2
    T --> T3["tier3_control_laptop (WebUI/관제)"]:::t2
    
    Hub ==> D["📅 3_daily_review (일일 일지)"]:::d3
    D --> D1["날짜별 마일스톤 & 트러블슈팅 로그"]:::d3
    
    Hub ==> C["💼 4_career (포트폴리오)"]:::c4
    C --> C1["robotics_interview_guide.md (면접 대비)"]:::c4
```

---

## 1. 🌟 전체 시스템 통합 뷰 (`docs/1_master/`)

전체 로봇 시스템의 거시적 구조와 향후 고도화 목표를 확인할 때 가장 먼저 열람하는 문서입니다:

* **[master_specification.md](1_master/master_specification.md)**  
  3-Tier 시스템(Pi 5 + Jetson + Laptop)의 통신 토폴로지, 토픽 계약, 하드웨어 스펙, 시리얼 포트, 트러블슈팅 및 면접 대비 질의응답을 총망라한 **단일 진실 공급원(Single Source of Truth) 통합 명세서**. (작성자: `ROS2_JW`, 인쇄/PDF 지원)
* **[process_specification.md](1_master/process_specification.md)**  
  부팅 시퀀스, Host OS·컨테이너·ROS 2 경계별 전체 실행 프로세스 카탈로그, 5대 데이터 파이프라인, 토픽/QoS 계약, `patrol_node` 상태 머신 및 학습 점검 체크포인트를 정리한 **실행 프로세스 명세서**. (작성자: `ROS2_JW`)
* **[architecture_roadmap_v2.md](1_master/architecture_roadmap_v2.md)**  
  Pi 5 전원 완전 분리, Pi 5 로컬 폐쇄 루프(Nav2 + SLAM), 경사로 단차 낙상 방지(Keep-out Zone), 20평 컴퓨터실 3cm 의자 다리 회피 등 **순수 차기 고도화 계획 및 연구 과제**. (작성자: `ROS2_JW`)

---

## 2. 🤖 3-Tier 기기별 심층 기술 분석서 (`docs/2_tiers/`)

현재 100% 구현되어 실전 가동 중인 기기별 하드웨어·소프트웨어 전문 명세서입니다:

### 🍓 Tier 1: 센서 & 구동계 ([`docs/2_tiers/tier1_raspberry_pi5/`](2_tiers/tier1_raspberry_pi5/))
* **[hardware_and_power.md](2_tiers/tier1_raspberry_pi5/hardware_and_power.md)**: Pi 5 스펙, CSI 카메라 저지연 파이프라인(640x480 Q90 15 FPS), 5.2V 5A 전원 구성 및 `10.5V` 저전압 `dock` 복귀.
* **[opencr_and_motor.md](2_tiers/tier1_raspberry_pi5/opencr_and_motor.md)**: OpenCR 1.0 펌웨어, 모터 PID 제어, 1Mbps 시리얼 CDC ACM 통신, `10.5V` 복귀 & `OpenCR OFF` 단절 감시.
* **[jta_bringup_package.md](2_tiers/tier1_raspberry_pi5/jta_bringup_package.md)**: `jta_bringup` 통합 패키지, `MPPI` + `vision_obstacle_layer`(`raytrace 0.0~1.8m`), `patrol_node`(`atan2`/`goal_seq`/지정순찰·`1.2m/30s/50s` 추종·ArUco·`10.5V` `dock`), `pi5_power_node`(`/pi5/system_state`), `stop.sh`(CycloneDDS) 및 무인 부팅(`Linger`).

### ⚡ Tier 2: 엣지 AI 브레인 ([`docs/2_tiers/tier2_jetson_orin_nano/`](2_tiers/tier2_jetson_orin_nano/))
* **[hardware_and_docker.md](2_tiers/tier2_jetson_orin_nano/hardware_and_docker.md)**: Jetson Orin Nano 스펙, TUI 모드, 16GB NVMe Swap, `mediapipe==0.10.18` 격리 설치 및 Docker 환경.
* **[yolo11n_package.md](2_tiers/tier2_jetson_orin_nano/yolo11n_package.md)**: `yolo11n` ROS 2 패키지(`yolo11s.pt/640/0.60` 실기 표준, 0.1ms JSON, `/jetson/system_state`), `launch_yolo11n.sh` 통합 자동 기동 및 `network-failover.service`.
* **[vlm_tts_service.md](2_tiers/tier2_jetson_orin_nano/vlm_tts_service.md)**: Qwen2-VL 4-bit Pure On-Demand(`VRAM 1.42GB`, Lazy JPEG, `640×480`·`40 tokens`), `1.2m` 근접 트리거, 상시 바닥장애물(`floor_obstacle_node`, `confirm=4f`) & ArUco/한손 제어(`gesture_node`).

### 💻 Tier 3: 통합 관제 & HMI ([`docs/2_tiers/tier3_control_laptop/`](2_tiers/tier3_control_laptop/))
* **[host_and_rviz2.md](2_tiers/tier3_control_laptop/host_and_rviz2.md)**: i7-12700H 노트북 스펙, 무소음 iGPU 관제(`ros2basic_nonNV.sh`), Lichtblick(`:8765`) & Pi 5 WebUI 호스팅 전환.
* **[web_services.md](2_tiers/tier3_control_laptop/web_services.md)**: Pi 5 WebUI(`:9999`, 오프라인 `/tailwind.js`, `/api/estop`, `Condition` MJPEG, `<canvas>`+사람 카운트다운 HUD, 실측 텔레메트리, SLAM `tf2`), Git 뷰어(`:5555`), 문서 뷰어(`:7777`), Git 데몬(`:9418`).
* **[hud_monitor_viewer.md](2_tiers/tier3_control_laptop/hud_monitor_viewer.md)**: 초경량 OpenCV 네이티브 HUD 뷰어(`yolo_monitor_viewer.py`), 18650 배터리 전압/게이지 및 라이다 실시간 오버레이.

---

## 3. 📝 일일 개발 일지 (`docs/3_daily_review/`)

매일 수행한 실제 작업 내역, 트러블슈팅 과정 및 검증 결과가 일자별로 투명하게 기록된 일지 모음입니다:

* **[2026-12-08 일지](3_daily_review/2026-12-08_MPPI튜닝_자유주행듀얼모드_AMCL위치찾기개선.md)**: Nav2 MPPI 3차 타이트 튜닝(`robot_radius: 0.145`, `temperature: 0.45`), `patrol_node` `WP`+반응형 `FREE_ROAM` 듀얼 모드(`/scan`+`/vision/scan` 융합), WebUI 모드 토글·Teleop 잠금 인터락(`409`) 및 `auto_localizer` 시차(parallax)·AMCL 수렴 개선 실기 완료 (`v1.4.16`).
* **[2026-12-07 일지](3_daily_review/2026-12-07_IsaacLab_RL장애물회피_ONNX추론_WebUI수동이동.md)**: Isaac Lab `3.0.0` RL(`Jta-WaffleNav-Direct`) V2~V4-fix·ONNX 실기 검증 후 Nav2 MPPI 선회 확정, 의자 다리·+3cm 바닥 바퀴 대응 `nav2_params.yaml` 튜닝 및 Pi 5 WebUI 수동 클릭 이동(`/api/nav_xy`) 실기 배포 (`v1.4.15`).
* **[2026-11-30 일지](3_daily_review/2026-11-30_텔레그램클립_주행취소API_공개동기화보안강화.md)**: 텔레그램 `/clip` 현장 영상 녹화, `POST /api/nav_cancel` · 대시보드 UI 정리 현장 검증 및 `sync_github_public.py` 보안 마스킹 강화 후 `github-public` `v1.4.13` 푸시 완료.
* **[2026-11-26 일지](3_daily_review/2026-11-26_바닥감지실시간슬라이더_텔레그램봇브릿지.md)**: `/map` 바닥 장애물 실시간 감도 슬라이더(기본 `사용 안 함(OFF)`, `/api/floor/config` ↔ `/vision/floor_config`) 및 Pi 5 WebUI 브릿지 기반 독립 텔레그램 봇 데몬 실기 배포·검증 (`v1.4.13`).
* **[2026-11-24 일지](3_daily_review/2026-11-24_실기스크립트백업_랜덤부팅세레머니_음원개선.md)**: Pi 5·Jetson 실기 백업 & 랜덤 부팅 세레머니(`v1.4.10`), Dual Costmap `vision_obstacle_layer`(`v1.4.11`), 3-Tier 안전 핫픽스·VLM Pure On-Demand·오프라인 `/tailwind.js`·실측 텔레메트리·바닥감도 완화(`confirm=4f`)·사람 카운트다운 HUD·`dobingda0.mp3 ➔ dobingda.mp3` 순차재생(`v1.4.12`).
* **[2026-11-23 일지](3_daily_review/2026-11-23_바닥장애물_ArUco제스처_저전압복귀.md)**: 상시 바닥 장애물 감지(`/vision/scan`) 튜닝, ArUco 숫자 카드(`ID 0~10`) + 한 손(✋/👍) Nav2·자동순찰 제어, OpenCR `10.5V` 저전압 `dock` 복귀, 단절 UI 교정 및 `1.2m/30s/50s` 통일 (`v1.4.9`).
* **[2026-11-20 일지](3_daily_review/2026-11-20_WebUI패스스루Pi5이전및순찰추종고도화.md)**: WebUI 원본 JPEG 패스스루 + `<canvas>` YOLO 오버레이, Pi 5(`:9999`) 로컬 이전, 지정순찰(`custom_order`)·부팅 볼륨(`80%→95%`)·`1.7m` 통일 (`v1.4.8`).
* **[2026-11-19 일지](3_daily_review/2026-11-19_Nav2타이트튜닝및순찰고도화.md)**: Nav2 `behavior_server` 정정·좁은공간 탈출 튜닝(`robot_radius 0.145`), `my_map_261113.pgm` 정리·우측 확장, 최단거리/선택 WP/3초확정 음성·20초 사람추종(40초 쿨다운, IDLE 포함), WebUI `LOCALIZING`·배지 교정 및 전 문서 `Approved`/`26-xx-xx` 표준화.
* **[2026-11-18 일지](3_daily_review/2026-11-18_MPPI실주행검증.md)**: `MPPIController` Pi 5 실주행 부하 검증(CPU 37.1%), `sync_to_robot.sh` 보강, Nav2 Costmap 우회 완화·`KeepoutFilter`/`SpeedFilter`, WebUI `/` 기본맵·2-Tab·`/api/map/hazard_zones`·`/api/nav_goal`·`/api/nav_cancel`·대시보드 3단 VLM 채팅창(TTS) 및 Jetson VLM `640×480` 고도화.
* **[2026-11-17 일지](3_daily_review/2026-11-17_다중웨이포인트순찰및AMCL복구.md)**: 다중 웨이포인트 순찰(`patrol_node`), `speaker_node` `dmix`/`stop`, WebUI `/map` 3열 가두리·전압바, `foxglove-bridge.service` 자동 기동, AMCL 복구, VLM Option A 및 Nav2 `MPPIController` 전환.
* **[2026-11-16 일지 (2차)](3_daily_review/2026-11-16_CycloneDDS전환및Nav2WebUI통합.md)**: CycloneDDS Unicast Peer 3-Tier 전면 전환(`config/cyclonedds.xml`), `jta_bringup` Nav2 & `auto_localizer` 통합, `:9999` WebUI PIN 인증 기반 Nav2/SLAM 상호 인터락 제어 및 Lichtblick `map` 고정.
* **[2026-11-16 일지 (1차)](3_daily_review/2026-11-16_Lichtblick관제및라이다복구.md)**: RViz2 대체 `Lichtblick v1.30.0 + foxglove_bridge` 구축(`config/lichtblick_nav2_slam.json`), `/tf_static` 재구독 해결 및 LDS-01 `1.617m` 하드웨어 락업 USB 리셋 복구(`unique_cnt: 266`).
* **[2026-11-13 일지 (오후)](3_daily_review/2026-11-13_SLAM맵핑및Nav2자율주행실증.md)**: 신규 SLAM 지도(`my_map_261113`) 생성, FastDDS Discovery Server(`<PI5_IP>:11811`) 3-Tier 영구 전환, Nav2 자율주행 실증 및 안전 마진(`robot_radius: 0.24`) 튜닝.
* **[2026-11-13 일지 (오전)](3_daily_review/2026-11-13_카메라FPS최적화및젯슨MAXN.md)**: Pi 5 카메라 15 FPS 최적화 및 열 쓰로틀링 해제, Jetson Orin Nano Super MAXN_SUPER 풀파워 승격.
* **[2026-11-12 일지](3_daily_review/2026-11-12_라이다VLM센서퓨전.md)**: 라이다-YOLO-VLM 3대 센서 퓨전(1.5m 사람 접근 실측 경보), VLM 상시 연속 가동 루프(4~6초), 0초 즉답 캐싱(2ms), 20초 쿨다운 디바운스 및 2분 인터벌 브리핑 구축.
* **[2026-11-11 일지](3_daily_review/2026-11-11_VLM단문브리핑실증.md)**: 3-Tier 무인 브리핑 풀 루프 실증, 간결한 단문 요약(사물+개수) 프롬프트 개편, 2-Tier 비전 그라운딩 좌표 노이즈 방탄 필터 구축.
* **[2026-11-10 일지](3_daily_review/2026-11-10_FastDDS_SHM및원클릭SLAM계획.md)**: FastDDS SHM 하이브리드 트랜스포트 선언, Jetson Orin Nano VLM 4-bit NF4 경량화(VRAM 1.42GB) 실증, Pi 5 선희 성우(Edge-TTS) 탑재, AGENTS.md 제0조(Hard Brake Rule) 신설.
* **[2026-11-09 일지](3_daily_review/2026-11-09_전원검증및SLAM지도생성.md)**: Pi 5 벅 컨버터(5.2V 5A) 실측(0x0), OpenCR 모터 부팅 폭주 방지 가드레일, 2D SLAM 실측 점유 지도 획득 및 정중앙 대칭 정렬, 오프라인 RViz2 맵 뷰어 구축, Pi 5 로컬 Nav2 풀 스택 구축.
* **[2026-11-06 일지](3_daily_review/2026-11-06_WebUI개선및VLM양자화규약.md)**: WebUI 4:3 뷰포트 & YOLO 바운딩박스 정밀 오버레이, Jetson Orin Nano VLM 4-bit 양자화 VRAM 다이어트 규약 수립.
* **[2026-11-05 일지](3_daily_review/2026-11-05_관제웹UI구축.md)**: WebUI 반응형 관제 고도화, 바운딩박스 복원, 다이어그램 테마 리팩토링 및 시스템 통합 리네이밍.
* **[2026-11-04 일지](3_daily_review/2026-11-04_VLM음성및전원.md)**: VLM-TTS 음성 브리핑 실증, 오토스타트 복구 및 하드웨어 전원 진단.
* **[2026-11-03 일지](3_daily_review/2026-11-03_비전VLM구축.md)**: 비전 파이프라인 초경량화 및 젯슨 엣지 AI/VLM 환경 구축.

---

## 4. 💼 취업 & 기술 면접 가이드 (`docs/4_career/`)

로보틱스 및 분산 시스템 엔지니어 포지션 대비를 위한 실무 심층 인터뷰 자료입니다:

* **[ros2_jta_portfolio_report.md](4_career/ros2_jta_portfolio_report.md)**: GitHub·PDF 제출용 포트폴리오 기술 보고서 (3-Tier 아키텍처, 정량 성과표, Case Study 5선, YouTube/사진 슬롯). (작성자: `ROS2_JW`)
* **[robotics_interview_guide.md](4_career/robotics_interview_guide.md)**: ROS 2 QoS, CycloneDDS Unicast Peer, 분산 시스템 하드웨어 락, 시리얼 통신 등 실전 기술 면접 예상 질문 & 100점 모범 답변집. (작성자: `ROS2_JW`)


---

> 💡 **웹 뷰어 지원**: 본 문서들은 브라우저(`http://<LAPTOP_IP>:7777`)에서 아름다운 마크다운 테마와 다이어그램(Mermaid)으로 실시간 렌더링되어 열람할 수 있습니다.
