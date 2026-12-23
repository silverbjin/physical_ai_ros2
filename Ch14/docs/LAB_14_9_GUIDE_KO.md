# LAB 14.9 — CPU headless 통합 확인
목표: 모델 변환, ROS 실행, 물리 피드백, 배포 환경의 성공 범위를 구분하고 자기 PC에서 재현한다. A(인지)와 B(강화학습 제어)는 독립 프로젝트이며 연결된 자율조작 제품이 아니다.
```mermaid
flowchart LR
 P[정확한 source SHA] --> D[환경 doctor]
 D --> B[깨끗한 CPU 설치/빌드]
 B --> A[선택 A: Gazebo RGB-D]
 B --> R[선택 B: 동일 G07 actor]
 R --> M[MuJoCo / Gazebo]
 A --> E[실제 evidence]
 M --> E
 E --> O[Owner review / PASS or HOLD]
```
## 사전 조건
WSL2 Ubuntu24.04 x86_64, Python3.12, Docker Engine 또는 Docker Desktop WSL integration 한 가지, Linux 파일시스템, 충분한 공간, 네트워크/권리 확인. Docker headless 인수 후보이며 WSLg GUI·native ROS 설치 검증은 별도다. 선택 GPU/TensorRT는 미실행, 14-5 구현 없음. 실제 HW 금지. 원래 14.9 체크리스트의 비상정지 시 토크0은 실물 HW 검수이며 이 도서의 위치 hold 검수로 대체하거나 PASS 표시하지 않는다.
## 실행 방법
독자용 main의 현재 깨끗한 checkout에서 실제 HEAD를 기록하고 기존 SHA·clean checkout 검사 계약을 사용합니다. 과거 개발 SHA를 입력할 필요가 없습니다.

~~~bash
cd "$HOME/physical_ai_ros2" &&
test "$(git branch --show-current)" = main &&
CH14_READER_RELEASE_SHA="$(git rev-parse HEAD)" &&
printf '%s\n' "$CH14_READER_RELEASE_SHA" &&
bash Ch14/scripts/verify_ch14.sh --source-sha "$CH14_READER_RELEASE_SHA" --profile cpu --headless --check build
~~~
SHA 불일치 또는 dirty checkout이면 실행하지 않는다. 위 로컬 main 경로를 사용하며 원격 bootstrap이나 개발 저장소를 취득하지 않는다. build는 6개 package clean install-space 검수이며 실제 센서 실행을 의미하지 않는다. 실제 A는 --check perception --acknowledge-assets (AGPL과 3D asset 사용 조건 확인 후); B는 --check mujoco 또는 gazebo --reuse "$HOME/ch14-assets/ch14-g07-original.zip" --enable-sim-control. all은 세 실제 경로와 build를 각각 1회 순차 수행하며 두 승인 옵션과 원본 ZIP 필수. --gui는 지원하지 않으며 조용히 headless로 변경하지 않는다. --check build는 CPU install-only. 14.1~14.8의 개별 manual command는 기존 가이드의 범위를 참조한다. run_lab.sh 14.n --guide는 가이드 조회, 실행 성공이 아님. 자동 실행은 14.4, 14.8, 14.9에 한정.
## 증거·판정
G07 원본 ZIP SHA256 c8defc1a154c3d0ec92ddd3a7fbd70f8d3b012dc21d375acde9f5c5f9be9641d. [공식 자산 취득 안내](READER_ASSET_ACQUISITION_KO.md)의 독자용 고정 Release에서 취득하며 해시 오류 또는 미확보 시 BLOCKED; 재학습 없음. 출력 evidence.tar.gz와 .sha256을 제출한다. 0은 요청한 경로만 성공, 2는 BLOCKED, 130 취소, 기타 실패. owner-result의 WSL2_OWNER_REVIEW_REQUIRED는 사용자 L3 자동 PASS가 아니다. 소스/스크립트 SHA, 실제 로그, 결과, 해시를 검토한 뒤 승인한다. GUI 품질은 별도 기록. 
## CPU 벤치마크

CPU 추론·동기/비동기 지연 비교는 [14.6 성능 모니터링](LAB_14_6_GUIDE_KO.md)의 실제 A/B/C 비교 명령과 결과 파일을 이용한다. 14.9의 빌드·인지·두 물리 엔진 확인은 이 벤치마크와 별개이다. 기존 CI 수치는 해당 실행 환경의 관측값이며 독자 PC의 보장 성능이 아니다.

## 학습 과제
1. G01 원본과 변환 모델이 같은 오검출을 내는 이유를 설명한다.
2. 20ms 제어 주기와 추론 P95·max를 구분하고 Gazebo의 headerless Float64 수신 비교 한계를 설명한다.
3. 모델 미확보·잘못된 SHA·비활성 제어에서 어떤 단계가 중단되는지 확인한다.
4. G05 heartbeat와 ROS age, G06 replay와 실제 가상 센서, G08 smoke policy와 보행 품질을 비교한다.
## 인수 범위
현재 G09 OWNER_L3_SCOPED_PASS (Linux 독립 4경로 및 WSL2 실제 --check all 성공). [검수 범위와 한계](../../BOOK_READER_VALIDATION_SCOPE_KO.md) 및 [라이선스](../../LICENSE_POLICY_KO.md)를 따릅니다. 실제 GUI·의미 탐지 실패·외부 자산의 제한은 그대로 유지합니다.

## 기존 검수 범위
기존 고정 소스에서 headless Docker 네 경로 및 WSL2 사용자 L3 범위 한정 검수가 이루어졌다(82/82 해시, 4/4 경로). 독자 후보의 새로운 실행 성공은 아니다. GUI·실물·GPU 및 전체 자율조작은 별도 범위이다.


> 자산 취득: [독자 취득 가이드](READER_ASSET_ACQUISITION_KO.md)를 우선한다. 정확한 G07 원본 및 승인된 영구 취득 경로가 없으면 중단. Ch12 신규 smoke는 G07 대체물이 아니다.
