# LAB 14.3 — CPU 추론 엔진 비교

[독자 CPU 환경 준비](READER_CPU_ENV_KO.md)를 먼저 완료한다.

> **실습 범위:** CPU 기본 경로. 외부 모델과 영상은 [자산 취득 안내](READER_ASSET_ACQUISITION_KO.md)를 먼저 확인한다. 기존 실측은 해당 고정 환경의 범위 한정 결과이며 새 독자 환경에서의 성공을 보증하지 않는다.

목표: 기존 YOLO ONNX의 의미적 품질을 유지하면서 ORT CPU와 OpenVINO CPU의 실행 비용을 비교한다. GPU/실제 HW 불필요. 검증된 CPU+export 환경에 `python -m pip install --require-hashes --no-deps -r requirements/openvino.lock.txt` (CP312 Linux x64 only), 이후 `python -m pip check`. 기본 CPU lock 변경 없음. G01의 모델/고정 20개 fixture를 권리 확인 후 준비한다. `python/ov_inference.py`. 비교: `python/compare_backends.py`. CI는 frozen fixture SHA와 G01 exact ONNX SHA 또는 fresh PT parity를 강제한다. 동기 단일 request, batch1, FP32, 2 threads, 10 warmup/100 measured each mode/engine/model; alternating engine order. Model API time: preprocessed tensor -> validated host output, API/copy 포함; end-to-end in-memory: BGR preprocessing/NMS 포함, disk/ROS 제외. sequential_fps=1000/mean_ms, 실제 동시 처리량 아님. 결과 CSV/JSON/PNG를 비교한다. 속도 향상 자체는 필수 성공 조건이 아님. 모든 20개 raw allclose, 1:1 box/score, exact GT hit sets, no new miss, blank and invalid input checks. G01 absolute semantic failure retained. TensorRT T05 및 FP16/INT8 실행 없음; INT8은 이론. WSL2 owner 별도.

## 실습 순서 (Ch14 루트, 검증된 Python3.12 CPU 환경)

[자산 취득 안내](READER_ASSET_ACQUISITION_KO.md)의 14.3~14.6 공통 준비에서 n 모델 export 및 해시 확인까지 완료한다. CPU lock은 변경하지 않는다. 아래 OpenVINO lock 검사와 pip check를 구분한다. 기존 시스템 상속 경고 이외의 오류는 중단한다(공통 CPU 가이드 참조).

~~~bash
python -m pip install --require-hashes --no-deps -r requirements/openvino.lock.txt &&
python scripts/check_cpu_lock.py --lock requirements/openvino.lock.txt &&
python -m pip check
~~~

원본 이용 조건 확인 후 고정 20개 fixture와 s 모델을 확보한다. 기존 n export는 재사용한다.

~~~bash
python scripts/g01_select_coco.py "$CH14_RUN/coco" &&
python scripts/fetch_models.py yolov8s --cache "$CH14_CACHE" --fetch --acknowledge-agpl &&
python python/export_yolo.py --manifest models/model_manifest.json --cache "$CH14_CACHE" --model yolov8s --output "$CH14_RUN/yolov8s" --threads 1
~~~

각 실제 export receipt의 해시를 읽고 원본 PT/ONNX를 대조한 뒤 비교한다. 기존 G01 exact SHA가 달라지면 fresh PT parity를 적용한다. 출력 경로는 새 디렉터리여야 한다.

~~~bash
(
  set -e
  for MODEL in yolov8n yolov8s; do
    case "$MODEL" in
      yolov8n) PRIOR=e8950e7e6edc29ee614a027ee7a07aa492afbda7f24faad049972be5b7c96546 ;;
      yolov8s) PRIOR=6b213b04c58fc0df0039d59f00b665b727943ebed2a6a393727a2423a95e50e9 ;;
    esac
    RECEIPT="$CH14_RUN/$MODEL/export.json"
    ACTUAL="$(python -c 'import json,sys;r=json.load(open(sys.argv[1]));assert r["status"]=="PASS" and r["model"]==sys.argv[2];print(r["onnx_sha256"])' "$RECEIPT" "$MODEL")"
    SOURCE="$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["source_sha256"])' "$RECEIPT")"
    MODEL_ONNX="$CH14_RUN/$MODEL/$MODEL.onnx"
    MODEL_PT="$CH14_CACHE/$MODEL.pt"
    printf '%s  %s\n' "$ACTUAL" "$MODEL_ONNX" "$SOURCE" "$MODEL_PT" | sha256sum -c -
    python python/compare_backends.py --onnx "$MODEL_ONNX" --sha256 "$ACTUAL" \
      --prior-sha "$PRIOR" --pt "$MODEL_PT" --pt-sha "$SOURCE" \
      --fixtures "$CH14_RUN/coco/manifest.json" --images "$CH14_RUN/coco/images" \
      --output "$CH14_RUN/g02_$MODEL" --threads 2 --warmup 10 --iterations 100
  done
)
~~~

~~~bash
python python/ov_inference.py --onnx "$ONNX" --sha256 "$SHA" \
  --image "$CH14_RUN/coco/images/000000455085.jpg" --output "$CH14_RUN/ov_sample"
~~~

OpenVINO sample의 detections.json/annotated.jpg와 비교 결과 benchmark.json, model_api.csv, end_to_end.csv, plots, parity.json을 확인한다. 원본/생성 이미지·모델을 배포하지 않는다. 다른 fixture 결과를 G02 고정 fixture 합격으로 표시하지 않는다. 이 수정 경로의 신규 WSL2 실행은 미검수이며 기존 CI g02_cpu_compare.sh의 실제 증거와 구분한다.

## 실측 결과 및 과제
Run 45748461194 PASS, 800 samples, actual CPU AMD EPYC 7763 4 logical affinity, both 2 threads. n API ORT68.139 / OV60.350 ms, E2E70.031/62.314 ms. s API184.577/170.960, E2E185.820/172.649. Explain why average improvement differs from P95 and max, and why n vs s affects 10Hz scheduling. n precision/recall .8667/.40625, s .8780/.5625 identical ORT/OV. All raw 40/40 and 71 paired, new GT miss0; original required n14/16, s15/16 remains FAIL, no threshold change. Student exercise: calculate mean, P95, max and sequential FPS from raw CSV, identify latency tails, verify per-image GT identity rather than count. Full report [독자용 기술 검수 해설](../../BOOK_READER_TECHNICAL_NOTES_KO.md). TensorRT/FP16 NOT_RUN, INT8 theory. CPU scope accepted, full gate and main HOLD.


## 원고와 실행 코드의 차이
**필수 정오표(487–492쪽):** `trtexec`, TensorRT/PyCUDA `execute_async_v2` 예시는 별도 GPU·버전 의존 이론/선택 과제이며 현재 필수 CPU 실행 경로에 구현된 파일이 아니다. `python/trt_inference.py`의 존재 또는 FP16/INT8 실행 성공을 주장하지 않는다. 기본은 기존 ORT CPU 및 검증된 OpenVINO lock으로 `ov_inference.py`와 `compare_backends.py`를 실행한다. 실제 OpenVINO는 AUTO가 아니라 CPU 명시·실제 실행 장치 확인·FP32 고정이다. 20개 고정 fixture에서 의미 품질과 수치 parity, 2 threads 및 10 warmup/100 실측 조건을 유지한다. 30ms/10ms 보장, Jetson 표 및 FP16 무손실·무조건 가속 주장을 실측으로 대체하지 않는다. 실제 모델 API 시간과 메모리 내 E2E는 전처리·NMS 포함 여부가 다르다.
