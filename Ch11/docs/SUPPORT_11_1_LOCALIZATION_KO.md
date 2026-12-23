# Ch11 위치 추정 구현 지원 — 11.1

## 실제 경로와 역할

교육용 `/demo/cmd_vel` → `command_odometry_demo` → `/demo/odom`은 명령 적분이며 물리 관측이 아닙니다. Gazebo 모델 관측은 `/simulation/odom` → `sim_odometry` → `/odom/raw`, IMU는 `/imu/data_raw`를 사용하며 EKF가 `/odom`과 `odom → base_footprint`를 발행합니다. FSM은 오도메트리/TF를 중복 발행하지 않습니다. URDF와 robot_state_publisher가 나머지 로봇 TF를 담당합니다.

Gazebo 관측은 시뮬레이터 모델 상태이며 관절·접촉 기반 실물 leg odometry 추정기가 아닙니다. 센서 입력의 원래 stamp, 프레임, 유한값을 확인하며 명령 적분 값을 실제 이동거리로 사용하지 않습니다. 센서 입력이 끊겨도 EKF 예측이 남을 수 있으므로 raw 데이터 신선도와 실제 정지를 구분합니다. 공분산은 교육 설정이지 교정된 실물 센서 오차가 아닙니다.

## 실행과 복구

기본 명령은 [11.1 실습](LAB_11_1_GUIDE_KO.md), IMU/EKF는 [11.2](LAB_11_2_GUIDE_KO.md), [11.4](LAB_11_4_GUIDE_KO.md), 지도 저장은 [11.7](LAB_11_7_GUIDE_KO.md)를 따릅니다. 같은 장의 overlay와 ROS/Gazebo domain을 확인하고 TF 단일 소유자 및 raw 관측을 비교합니다. LiDAR 경고는 자동 제동이 아니며 물리 안전정지 또는 실물 위치 추정을 인증하지 않습니다. 과거 수정 직후 로컬 회귀 통과와 실제 환경 접근 BLOCKED 이력은 이후 범위 한정 실측과 구분합니다.

[검수 범위](../../BOOK_READER_VALIDATION_SCOPE_KO.md)
