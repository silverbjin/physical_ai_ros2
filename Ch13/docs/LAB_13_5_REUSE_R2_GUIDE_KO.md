# SUPPORT 13.5 — 최소 연결 검증

> **실습 범위:** 독립 필수 실습이 아닌 지원 자료이다. 고정 소스 및 환경의 최소 연결 검증이며 새 독자 환경에서의 성공을 보증하지 않는다.

현재 독자용 main의 소스·격리 venv·Jazzy를 사용하는 선택 연결 검증이다. Ch05–12 빌드는 필요 없다. 먼저 [13.5 공개 플랫폼 준비](SUPPORT_13_5_REUSE_KO.md)의 준비 1·3·4를 완료한다. 준비 4를 시작하기 전에 CH13_REUSE_VENV를 $HOME/ch13_reuse_iit_d010212_venv로 export하고 같은 값을 유지한다. 이 자료는 독립 필수 실습이 아니다.

## 실행 흐름

1. 엔진이 실행 중이지 않은 상태에서 `build_r2.sh`로 새 두 패키지만 빌드한다.
2. `audit_r2_install.py`로 실제 설치 byte·보완 코드·원본 자산을 확인한다.
3. 새 UUID evidence를 지정해 `run_r2_probe.py`를 실행한다. --launch를 지정하면 설치 launch가 ingress/gateway/platform을 시작하고 부모가 회수를 확인한다.
4. 원본home 유지→명시arm→짧은전진→0명령·정착→회전→0명령·정착→작은팔joint1목표·원복→raw손실·고장유지→정상회수를 확인한다.
5. 실행 종료 뒤 `verify_r2_probe.py`로 보존한500Hz정지창을 독립 판별한다. 실행 중 build/test/분석을 병행하지 않는다.

Ubuntu-24.04 WSL shell의 현재 경로 예:

```bash
cd "$HOME/physical_ai_ros2"
reuse_repo="$(git rev-parse --show-toplevel)"
export CH13_REUSE_BUILD="$HOME/ch13_reuse_r2_build"
export CH13_REUSE_VENV="$HOME/ch13_reuse_iit_d010212_venv"
bash "$reuse_repo/Ch13/scripts/prepare_reuse_interfaces.sh"
bash "$reuse_repo/Ch13/scripts/reuse_13_5/build_r2.sh"
reuse_run=$(python3 -c 'import uuid; print(uuid.uuid4())')
reuse_evidence="$reuse_repo/Ch13/evidence/section_13_5_reuse/$reuse_run"
bash "$reuse_repo/Ch13/scripts/reuse_13_5/env_r2.sh" "$reuse_repo/Ch13/scripts/reuse_13_5/audit_r2_install.py" "$reuse_evidence/install_audit.json"
bash "$reuse_repo/Ch13/scripts/reuse_13_5/env_r2.sh" "$reuse_repo/Ch13/scripts/reuse_13_5/run_r2_probe.py" --repo-root "$reuse_repo" --evidence "$reuse_evidence" --launch
bash "$reuse_repo/Ch13/scripts/reuse_13_5/env_r2.sh" "$reuse_repo/Ch13/scripts/reuse_13_5/verify_r2_probe.py" "$reuse_evidence"
```

`env_r2.sh`는 프로세스에만 localhost/domain135와 격리Python을 적용한다. 전역 설정·드라이버·우선순위는 변경하지 않는다. 모든 터미널에 위 독자 전용 build 및 venv 값을 지정한다. sudo나전체Isaac학습환경은필요하지않다.

`platform.yaml`은 현재 고정 명세다. runtime 상수는 안전코어에서 관리하며 YAML만 편집해 운전조건을 바꾸는 기능은 제공하지 않는다. 속도명령 slew는sim시간기준(vx0.30,wz0.50/sim초)이며 실제몸체가속도상한검증은별도다. watchdog은wall0.30초를사용한다.

## 명령·상태 해석

- 입력은 `TwistStamped`, frame `reuse/nav_base`, engine `/clock` 기준 stamp다. 일반 system-time now를 engine stamp로 대신하지 않는다.
- R2입력은수동시험raw경로다. Nav2/smoother는R3에서연결한다. upstream다리/팔토크토픽에직접속도를보내지않는다.
- gateway와platform은각각명시arm한다. FAULT뒤에는각reset후새관측·0명령을받고다시arm한다. 입력복귀만으로움직이지않는다.
- `/engine_state`는실제3D몸체, `/odometry`는실제xy/yaw의명시적평면projection이다. TF의nav_base→base가원본z/roll/pitch를보존한다.
- 팔독립성검사는정지중joint1작은offset하나만확인한다. 임의6축조작·MoveIt·파지실습이아니다.
- `/ch13/reuse/platform/shutdown`은최신실측정착·0명령일때만정상종료를승인한다. 기본40sim초상한으로종료된실행은정상인수PASS가아니다.
- `work/ch13_reuse_engine.lock`의PID문자열은마지막기록이다. 활성소유권은flock과실제프로세스/실행명으로판별하며기록PID만으로다른프로세스를종료하지않는다.

## 결과 확인

`probe_summary.json`의PASS, 실제이동거리,최초receipt기준손실반응,고장유지,launch자식3개의clean exit·부모exit0/reaped와engine의RX/upstreamthread join을각각확인한다. `edu_stop_verification.json`의PASS도별도로확인한다. 최소1wall초와0.5sim초를모두만족할때까지기다리며느린simulation자체를정착실패로세지않는다.

새패키지의현재검사:

```bash
bash "$reuse_repo/Ch13/scripts/reuse_13_5/env_r2.sh" -m unittest discover -s "$reuse_repo/Ch13/ros2_ws/src/ch13_navigation_reuse/test" -v
```

현재45개검사와설치launch실제전진·회전·정지·손실·회수가성공했다. [독자용 기술 검수 해설](../../BOOK_READER_TECHNICAL_NOTES_KO.md)에완료범위와실패보존을분리했다. [독자용 기술 검수 해설](../../BOOK_READER_TECHNICAL_NOTES_KO.md)도확인한다. 기존Task8/R1실패를새PASS로바꾸지않는다.


ROS launch CLI는 시스템Python을 사용하며 추론/노드의Python은 launch의 `python` 인자로 기존venv를 쓴다. probe는 이를 각각 지정한다. 직접CLI실행시 `/usr/bin/python3 /opt/ros/jazzy/bin/ros2 launch ...`를 사용한다. launch의exit0만으로성공을판정하지않고engine.json의COMPLETED/normal_shutdown_requested와정착·probe·자식회수결과를모두확인한다.

과거 R2 보고서 생성·원장 갱신 도구는 개발 기록 보존용이며 독자 실습 명령이 아니다. 위 probe 및 verify 결과를 기록한다.
