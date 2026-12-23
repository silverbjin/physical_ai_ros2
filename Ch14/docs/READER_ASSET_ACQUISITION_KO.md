# 독자 필수 자산 취득 경로

## 공식 고정 원본 직접 취득

- Ch13: [13.8 기본 실습](../../Ch13/docs/LAB_13_8_GUIDE_KO.md)의 준비 안내에서 upstream 고정 자산 94개를 취득하고 `prepare_locked_upstream.py`의 verify-only 경로로 검증합니다.
- Ch14 YOLO: `models/model_manifest.json`의 publisher revision/hash와 이용 조건을 확인합니다. Ch14에서 기존 `python scripts/fetch_models.py yolov8n --cache $HOME/ch14-assets/cache --fetch --acknowledge-agpl` 경로를 사용합니다. s 모델도 manifest를 따릅니다. 다운로드 동의는 재배포 허가가 아닙니다.
- COCO 및 scene: `fixtures/g01_eval.lock.json`, `fixtures/g03_scene.lock.json`, [14.7 실습](LAB_14_7_GUIDE_KO.md)의 정확한 원본 경로를 사용합니다. 개별 이미지·scene·texture의 라이선스 및 attribution을 확인합니다.

## 독자 로컬 생성

- Ch12: [12.8](../../Ch12/docs/LAB_12_8_GUIDE_KO.md)의 CPU smoke 학습 경로를 사용합니다. 기존 best_model 배포 없이 두 물리 엔진 기능이 제한적으로 검수되었으며 안정 보행 성능을 의미하지 않습니다.
- Ch14: 원본 YOLO PT의 조건 확인 후 Ch14에서 `python python/export_yolo.py --manifest models/model_manifest.json --cache $HOME/ch14-assets/cache --model yolov8n --output $HOME/ch14-assets/export-new --threads 1`로 생성하고 실제 해시를 기록합니다. G07 정책과 혼동하지 않습니다.

## 14.3~14.6 CPU 실습용 로컬 경로 준비

[CPU 환경 준비](READER_CPU_ENV_KO.md)를 완료한 Ch14 루트의 동일 터미널에서 실행한다. 원본·이미지·scene의 이용 조건을 먼저 확인한다. 다운로드 동의와 재배포 승인은 별개다. 오류가 나면 다음 블록을 실행하지 않는다. 새 실습 디렉터리를 쓰고 원본 cache는 기존 해시 검사를 통해 재사용한다.

~~~bash
cd "$HOME/physical_ai_ros2/Ch14"
CH14_RUN="$(mktemp -d "$HOME/ch14-cpu-lab.XXXXXX")"
CH14_CACHE="$HOME/ch14-assets/cache"
export CH14_RUN CH14_CACHE
printf 'CH14_RUN=%s\n' "$CH14_RUN"
~~~

AGPL 조건에 동의하는 경우 다음을 실행한다. ONNX 해시는 새 export receipt에서 읽고 실제 파일과 대조한다. PT는 publisher manifest로 먼저 검증된다.

~~~bash
python scripts/fetch_models.py yolov8n --cache "$CH14_CACHE" --fetch --acknowledge-agpl &&
python python/export_yolo.py --manifest models/model_manifest.json --cache "$CH14_CACHE" --model yolov8n --output "$CH14_RUN/yolov8n" --threads 1 &&
PT="$CH14_CACHE/yolov8n.pt" &&
ONNX="$CH14_RUN/yolov8n/yolov8n.onnx" &&
SHA="$(python -c 'import json,sys; r=json.load(open(sys.argv[1])); assert r["status"]=="PASS" and r["model"]=="yolov8n"; print(r["onnx_sha256"])' "$CH14_RUN/yolov8n/export.json")" &&
PT_SHA="$(python -c 'import json,sys; print(json.load(open(sys.argv[1]))["source_sha256"])' "$CH14_RUN/yolov8n/export.json")" &&
printf '%s  %s\n' "$SHA" "$ONNX" "$PT_SHA" "$PT" | sha256sum -c -
~~~

14.4/14.5의 고정 RGB 샘플이 필요한 경우에만 다음을 실행한다. 원본 출처와 이용 조건은 G01 lock 및 14.7 가이드 참조. 14.3의 전체 fixture는 해당 가이드의 별도 취득 경로를 사용한다.

~~~bash
IMAGE="$CH14_RUN/000000455085.jpg"
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
  --output "$IMAGE" \
  https://huggingface.co/datasets/merve/coco/resolve/9e50abcdc1361852f34841af4939cbcd2d37c92f/val2017/000000455085.jpg &&
printf '%s  %s\n' '022d2068d525b03a753287c333c09026fe22b9ae6d8071d4e8c757cbed32bdc4' "$IMAGE" | sha256sum -c -
~~~

Gazebo scene이 필요한 경우에만 다음을 실행한다. 이미 해당 경로를 성공적으로 준비했다면 새 취득을 반복하지 않는다.

~~~bash
ASSETS="$CH14_RUN/assets"
python scripts/g03_fetch_scene_assets.py "$ASSETS" "$CH14_RUN/scene-asset-receipt.json"
~~~

새 터미널에서는 동일 ROS underlay·venv·workspace overlay를 활성화하고 필요한 변수의 실제 값을 기존 터미널에서 확인하여 설정한다. 이 명령 연결은 가이드 교정이며 신규 ROS/Gazebo/OpenVINO 종단 실행 성공을 뜻하지 않는다.

## G07 고정 정책 원본

- ZIP 크기: 2,272,024 bytes.
- SHA256: `c8defc1a154c3d0ec92ddd3a7fbd70f8d3b012dc21d375acde9f5c5f9be9641d`.
- 원본 23개 항목 및 11개 payload 계약을 기존 검수 범위에서 확인했습니다.
- 승인된 공개 Release URL은 아직 발행되지 않았습니다. 저자가 원본 구성 자산의 공개 권리를 확인했습니다. 최종 배포 시 아래 고정 Release에 정확한 원본을 게시합니다. 현재 후보는 미게시이며 이 URL의 실제 이용 가능 여부는 공개 배포 후 검증합니다. 그 전에는 정확한 원본을 이미 확보한 경우에만 실행합니다. 원본이 없거나 불일치하면 임의 재학습·대체를 금지합니다.

독자용 Release 계약(후보; 실제 게시·익명 접근 검증 전에는 다운로드 가능 판정 금지):
- 저장소: silverbjin/physical_ai_ros2
- 고정 tag: book-ch01-ch14-v1.0.0
- 파일명: ch14-g07-original.zip

릴리즈 게시 후 아래 명령으로 가져옵니다. 먼저 Ch14 폴더로 이동합니다. 기존 원본은 덮어쓰지 않습니다. 실패한 다운로드는 임시 파일로만 남깁니다.

~~~bash
cd "$HOME/physical_ai_ros2/Ch14"
mkdir -p "$HOME/ch14-assets"
G07_ZIP="$HOME/ch14-assets/ch14-g07-original.zip"
if [ ! -e "$G07_ZIP" ]; then
  TMP_ZIP="$(mktemp "$HOME/ch14-assets/g07-download.XXXXXX")"
  curl --fail --location --proto '=https' --proto-redir '=https' \
    --output "$TMP_ZIP" \
    https://github.com/silverbjin/physical_ai_ros2/releases/download/book-ch01-ch14-v1.0.0/ch14-g07-original.zip &&
  test "$(stat -c %s "$TMP_ZIP")" = 2272024 &&
  printf '%s  %s\n' 'c8defc1a154c3d0ec92ddd3a7fbd70f8d3b012dc21d375acde9f5c5f9be9641d' "$TMP_ZIP" | sha256sum -c - &&
  mv -n "$TMP_ZIP" "$G07_ZIP"
fi
~~~

이미 정확한 원본을 가지고 있으면 다시 다운로드하거나 덮어쓰지 않습니다. 새 디렉터리에만 압축을 풉니다. 크기·해시 검증 실패 시 압축 해제와 후속 검증을 하지 않습니다.

~~~bash
G07_ZIP="$HOME/ch14-assets/ch14-g07-original.zip"
G07_ROOT="$(mktemp -d "$HOME/ch14-assets/g07.XXXXXX")"
if test "$(stat -c %s "$G07_ZIP")" = 2272024 &&
   printf '%s  %s\n' 'c8defc1a154c3d0ec92ddd3a7fbd70f8d3b012dc21d375acde9f5c5f9be9641d' "$G07_ZIP" | sha256sum -c - &&
   python3 -m zipfile -e "$G07_ZIP" "$G07_ROOT" &&
   python3 scripts/g07_verify_reuse.py --root "$G07_ROOT"; then
  export G07_ROOT
  printf 'G07_ROOT=%s\n' "$G07_ROOT"
else
  unset G07_ROOT
  echo "BLOCKED: exact G07 required; do not continue" >&2
  false
fi
~~~

불일치하면 압축을 풀거나 로드하지 않습니다. [14.8 실습](LAB_14_8_GUIDE_KO.md)의 기존 내부 payload 검증을 계속 적용합니다. 신뢰되지 않은 PPO ZIP은 pickle 역직렬화 위험 때문에 로드하지 않습니다.

[라이선스 정책](../../LICENSE_POLICY_KO.md) 및 `models/reader_asset_routes.json`의 경로를 따릅니다. 권리 불확실한 파일은 사용·공개하지 않습니다.
