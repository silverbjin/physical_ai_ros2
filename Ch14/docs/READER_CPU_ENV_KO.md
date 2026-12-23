# Ch14 독자 CPU 환경 준비

Ubuntu 24.04 x86_64, ROS 2 Jazzy 및 Python 3.12 기준이다. 아래 명령은 독자용 main을 이미 복제한 상태에서 실행한다. 기존 CI의 CPU lock과 설치 계약을 재사용하되 새 독자 OS의 실행 성공을 보증하지 않는다. 다른 장의 venv나 시스템 Python에 pip 설치하지 않는다.

## 1. ROS 및 격리 환경
각 블록에서 오류가 나면 다음 블록으로 진행하지 않는다. ROS 설치는 [Ch01](../../Ch01/README.md)을 선행한다.

~~~bash
cd "$HOME/physical_ai_ros2/Ch14"
source /opt/ros/jazzy/setup.bash
python3 --version
uname -m
sudo apt update
sudo apt install -y python3-venv python3-pip python3-colcon-common-extensions ros-jazzy-cv-bridge ros-jazzy-vision-msgs
~~~

ROS apt 모듈을 상속하므로 먼저 시스템 Python의 기존 의존성 상태를 기록한다. 이미 venv가 활성화되어 있다면 새 터미널에서 시작한다.

~~~bash
/usr/bin/python3 -m pip check
~~~

오류가 있다면 출력과 종료 코드를 기록하고 원인을 구분한다. 시스템 패키지를 무조건 pip로 수정하지 않는다. 아래 CPU lock 자체에 오류가 생기면 반드시 중단한다.

CPU 추론용 신규 venv를 생성한다. 14.8용 별도 RL 환경에는 아래 CH14_VENV 값을 $HOME/ch14-reader-rl-venv로 지정하여 같은 CPU 설치를 수행한 뒤 3절을 적용한다.

~~~bash
: "${CH14_VENV:=$HOME/ch14-reader-cpu-venv}"
export CH14_VENV
if [ ! -e "$CH14_VENV" ]; then
  python3 -m venv --system-site-packages "$CH14_VENV" || return 1 2>/dev/null || exit 1
fi
test -x "$CH14_VENV/bin/python" && source "$CH14_VENV/bin/activate" || { return 1 2>/dev/null || exit 1; }
export PYTHONNOUSERSITE=1
export OMP_NUM_THREADS=1
export MPLBACKEND=Agg
export PYTHONPATH="$PWD/ros2_ws/src/ch14_ai_common:${PYTHONPATH:-}"
~~~

이미 생성한 환경은 덮어쓰지 않고 활성화 후 버전 및 pip check를 확인한다.

## 2. 고정 CPU wheel 설치

~~~bash
WHEELHOUSE="$(mktemp -d "$HOME/ch14-wheelhouse.XXXXXX")"
grep -E '^torch(vision)?==' requirements/cpu.lock.txt > "$WHEELHOUSE/torch.lock"
python -m pip download --require-hashes --no-deps --only-binary=:all: --index-url https://download.pytorch.org/whl/cpu -d "$WHEELHOUSE" -r "$WHEELHOUSE/torch.lock" &&
python -m pip download --require-hashes --no-deps --only-binary=:all: --index-url https://pypi.org/simple --find-links "$WHEELHOUSE" -d "$WHEELHOUSE" -r requirements/cpu.lock.txt &&
python -m pip install --no-compile --ignore-installed --no-deps --no-index --find-links "$WHEELHOUSE" --require-hashes -r requirements/cpu.lock.txt
~~~

해시 불일치 또는 다운로드·설치 실패 시 중단한다. lock을 임의로 재생성하지 않는다. 사전 바이트코드 컴파일을 생략한 동일 lock 설치 방식은 실제 WSL2 격리 환경에서 검증했다. 첫 import 시 필요한 모듈은 정상적으로 로드된다.

~~~bash
python -m pip check
python scripts/check_cpu_lock.py --lock requirements/cpu.lock.txt
~~~

두 검사를 구분한다. 첫 명령은 상속된 시스템 패키지까지 포함한다. 기존 WSL2 검수에서 시스템 Python과 venv 양쪽에 동일한 pynacl 1.5.0의 cffi 누락 경고(RC1)가 관측되었다. 이를 전체 pip check PASS로 표시하지 않는다. **동일한 기존 경고만 있고** CPU lock의 45개 버전·활성 직접 의존성 검사 및 다음 실제 ABI smoke가 PASS일 때만 CPU 기본 실습 범위로 진행할 수 있다. 새로운 오류, lock 검사 오류 또는 ABI 실패가 있으면 해결한 후 진행한다.

~~~bash
python -c 'import torch, numpy, onnx, onnxruntime, cv2, ultralytics; print(torch.__version__, numpy.__version__, onnxruntime.get_available_providers()); assert "CPUExecutionProvider" in onnxruntime.get_available_providers()'
~~~

ROS Jazzy underlay가 활성화된 셸에서, 다른 실행과 겹치지 않는 유효한 ROS Domain을 사용해 실제 ABI·ONNX smoke를 실행한다. 아래 137은 격리 예시이며 다른 작업과 충돌하면 사용하지 않는다.

~~~bash
SMOKE_OUT="$(mktemp -d "$HOME/ch14-abi-smoke.XXXXXX")"
ROS_DOMAIN_ID=137 ROS_LOCALHOST_ONLY=1 python scripts/g00_cpu_smoke.py "$SMOKE_OUT"
cat "$SMOKE_OUT/smoke.json"
~~~

RC0 및 status=PASS, CPUExecutionProvider, bgr8·16UC1·32FC1 왕복, 미학습 ONNX 수치 동등성을 확인한다. 이는 실제 학습 정책, YOLO 의미 정확도, DDS 종단간 또는 전체 ROS/Gazebo 실행 검수가 아니다. 기존 CI용 출력의 고정 limitation 문자열보다 실제 os 필드와 실행 환경을 함께 확인한다.

## 3. 절별 추가 준비

- 14.3 OpenVINO: 해당 가이드의 openvino.lock.txt 설치와 pip check를 수행한다.
- 14.4~14.6 ROS: 해당 가이드의 패키지 및 overlay 준비를 적용한다. 새 터미널마다 Jazzy underlay, 해당 venv, 해당 workspace overlay를 같은 순서로 활성화한다.
- 14.7 및 14.9: 해당 절 Docker 경로 사용. Docker 설치와 실행권한은 선행 조건이며 native venv와 별개다.
- 14.8: 별도 RL venv에서 CPU lock 설치 후 아래를 실행한다. 실제 원본 G07은 [자산 취득](READER_ASSET_ACQUISITION_KO.md)에서 검증한다.

~~~bash
RL_WHEELHOUSE="$(mktemp -d "$HOME/ch14-rl-wheelhouse.XXXXXX")"
python -m pip download --require-hashes --no-deps --only-binary=:all: --index-url https://pypi.org/simple -d "$RL_WHEELHOUSE" -r requirements/rl.lock.txt &&
python -m pip install --no-compile --no-deps --no-index --find-links "$RL_WHEELHOUSE" --require-hashes -r requirements/rl.lock.txt
python -m pip check
python scripts/check_cpu_lock.py --lock requirements/cpu.lock.txt &&
python scripts/check_cpu_lock.py --lock requirements/rl.lock.txt &&
python -c 'import mujoco, gymnasium, stable_baselines3; print(mujoco.__version__, gymnasium.__version__, stable_baselines3.__version__)'
~~~

별도 RL venv의 추가 14개 wheel과 CPU 45개 버전·직접 의존성 검사 및 실제 import를 확인했다. 상속된 시스템 pip check 경고는 2절과 같은 기준으로 분리하며 새로운 오류는 해결 후 진행한다.

14.8의 vendor 패키지 설치는 해당 가이드의 로컬 복사본 명령을 사용한다. 새 학습이 G07 원본 취득의 대안은 아니다.

## 4. 확인 및 종료

실행 결과와 종료 코드는 각 절의 완료 조건으로 확인한다. 기존 격리 WSL2에서 45개 wheel 설치·직접 의존성 및 G00 ABI smoke를 실제 확인했다. 다른 독자 PC에서 동일한 설치와 각 실습의 실제 결과를 확인한다. 기존 CI 수치를 현재 PC의 성능으로 간주하지 않는다. 실행 노드를 정상 종료한 후 deactivate 한다.

[14장 목차](../README.md) · [기술 검수 해설](../../BOOK_READER_TECHNICAL_NOTES_KO.md)
