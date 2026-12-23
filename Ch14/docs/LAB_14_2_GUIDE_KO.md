# LAB 14.2 — ONNX 변환과 수치 동등성

[독자 CPU 환경 준비](READER_CPU_ENV_KO.md)를 먼저 완료한다.

> **실습 범위:** CPU 기본 경로. 외부 모델과 영상은 [자산 취득 안내](READER_ASSET_ACQUISITION_KO.md)를 먼저 확인한다. 기존 실측은 해당 고정 환경의 범위 한정 결과이며 새 독자 환경에서의 성공을 보증하지 않는다.


목표: PyTorch의 계산 그래프를 ONNX로 변환하고 입력/출력 계약 및 수치 동등성을 이해한다. 이 예제는 미학습 MLP이므로 로봇팔 제어에 사용하지 않는다.

```mermaid
flowchart LR
 A[9차원 입력] --> B[Linear 9→64 / ReLU] --> C[Linear 64→64 / ReLU] --> D[Linear 64→6]
 D --> E[PyTorch reference]
 D --> F[ONNX opset13 / ORT CPU]
 E --> G[100개 입력별 allclose]
 F --> G
```

현재 상태: G00 CPU profile CI 검증 및 T03 실제 ONNX 변환 PASS. Ch14 루트에서 검증된 CPU venv 활성화 및 Ch14 overlay 설치 후 실행한다. WSL2 Owner 인수는 아직 미실행.

```bash
T03_RUN="$(mktemp -d "$HOME/ch14-t03.XXXXXX")" &&
python python/export_custom_model.py --output "$T03_RUN/export"
```

새 출력 디렉터리에 robot_arm_controller.onnx, reference_outputs.npz, result.json이 생성되도록 구현했다. 예상 PASS 조건: input_state (1,9), joint_vel_cmd (1,6), FP32, CPUExecutionProvider, 100개 입력별 atol=1e-5/rtol=1e-4 만족. CI 실측: 100개 allclose PASS, max abs 2.384185791015625e-07; 자신의 실행에서도 실제 결과값을 확인하며 수치를 예상으로 대체하지 않는다. 실패 result.json/로그 보존; 누락 의존성은 G00 lock 단계에서 해결. Netron에서 두 Linear/ReLU 구간을 살펴보되 그래프 확인을 parity로 간주하지 않는다. 14-2 YOLO export 및 14-4 실제 탐지 가이드는 후속 구현에서 작성한다.

## 실제 CI 증거
Run 45742206902(기존 검수 자료) · 원본 ONNX/NPZ/JSON(기존 검수 자료). source 1228072c5679b608756bfbd578b2c56cbcfe32e8. T03 scope only; 실측 결과 참고, YOLO 코드 14-2/4 미검수. CPU+export exact lock requirements/cpu.lock.txt와 실제 환경은 [독자 CPU 환경 준비](READER_CPU_ENV_KO.md) 참조.

## 14-2 / 14-4 — YOLO 실습

[자산 취득 안내](READER_ASSET_ACQUISITION_KO.md)의 공통 준비에서 n 모델과 고정 RGB 샘플을 준비하고 각 SHA를 검증한다. 같은 터미널에서 다음을 실행한다. 이미 확인한 cache의 원본을 재사용한다.

~~~bash
python python/inference_onnx.py --onnx "$ONNX" --sha256 "$SHA" \
  --image "$IMAGE" --output "$CH14_RUN/detect_1"
~~~

s 모델의 비교가 필요한 경우 해당 원본의 이용 조건에 동의한 뒤 다음을 실행한다.

~~~bash
python scripts/fetch_models.py yolov8s --cache "$CH14_CACHE" --fetch --acknowledge-agpl &&
python python/export_yolo.py --manifest models/model_manifest.json --cache "$CH14_CACHE" --model yolov8s --output "$CH14_RUN/yolov8s" --threads 1 &&
S_ONNX="$CH14_RUN/yolov8s/yolov8s.onnx" &&
S_SHA="$(python -c 'import json,sys;r=json.load(open(sys.argv[1]));assert r["status"]=="PASS" and r["model"]=="yolov8s";print(r["onnx_sha256"])' "$CH14_RUN/yolov8s/export.json")" &&
printf '%s  %s\n' "$S_SHA" "$S_ONNX" | sha256sum -c - &&
python python/inference_onnx.py --onnx "$S_ONNX" --sha256 "$S_SHA" --image "$IMAGE" --output "$CH14_RUN/detect_s"
~~~

Netron에서 images/predictions static shape, detections.json 및 annotated.jpg를 확인한다. 예시 해시 복사나 원본/변환 모델·이미지 재배포를 금지한다. 단일 이미지 확인은 고정 20개 fixture parity 합격이 아니다. 전체 비교는 14.3 가이드를 따른다. Fixture manifest는 출처와 해시 보존; T04 raw atol=1e-3/rtol=1e-3, bbox IoU>=.95, score diff<=.02, GT IoU>=.5. 신규 독자 경로의 실제 종단 검수와 기존 CI 결과를 구분한다.

## 실제 T02 검증
기존 검수: n/s ONNX actual checker/ORT load and infer PASS, FP32 static 640 batch1, COCO 80 map, NMS 없음. Seed max abs n 0.000701904296875, s 0.0015869140625 (combined atol/rtol allclose PASS). n SHA 7a0036fa3389769f62f48fae0b26e0acec937cee0e3c8d78e0bab31a7dbcfc4e; s SHA 18fb51e7a65dbfba1c011d2d99c30d066324a1164e1c0eddf5fbcd383153f8d3. T04 fixture TLS blocked; do not call image parity PASS. External model/fixture distribution approval pending.

## 실제 T04 결과 및 학생 분석 과제
기존 검수: 두 실제 모델 20개씩 raw allclose PASS, paired n30/s41, unmatched 0; semantic target n14/16, s15/16, 전체 T04 FAIL. 동일 모델의 PT/ORT가 동일 오류를 발생시키는 이유와 최적화로 해결할 수 없는 모델 품질 문제를 비교한다. 463199 bus 누락 및 392818 dog→cat(n) 고정 ID를 분석하되 원본 라이선스 및 라벨을 확인하고 threshold/fixture를 임의 변경하지 않는다. P/R n .8667/.40625, s .8780/.5625; 소규모 fixture로 일반화 금지. 실제 증거(기존 검수 자료). G01 full acceptance 미완료, WSL2 미인수.

## 두 실패 사례 실측 원시 점수 (교육용)
진단 기존 검수: Bus n/s GT 영역 최고 .001084/.000669 (<.5); 위치 IoU>=.5 후보 17/31개 존재. Dog n 최고 .211315 (<.5), 최종 cat .528898 vs dog .149248; s dog .785238. Ultralytics NMS와 공통 NMS 동일. 원본과 ORT의 동일 실패를 정상 변환 결과와 구분한다. 모든 64 GT 중 실제 매칭 집합은 n26/26, s36/36, 새 누락 0. 절대 필수 표적 기준 FAIL은 보존. 실습 기술 범위 SCOPED_PASS, 전체 Gate/배포 HOLD. [독자용 기술 검수 해설](../../BOOK_READER_TECHNICAL_NOTES_KO.md).


## 원고와 실행 코드의 차이
**필수 정오표(483–486쪽):** 현재 검증 환경은 CPU용 `onnxruntime`이며 원고의 `onnxruntime-gpu`를 추가 설치하지 않는다. 검증된 CPU lock과 해시 확인된 publisher PT 및 현재 export CLI를 사용한다. 현재 YOLO export는 opset13, FP32 [1,3,640,640]→[1,84,8400], COCO80, NMS 미포함, CPUExecutionProvider 명시다. 원고의 opset12/자동 CUDA 우선 provider/단순 resize 예시로 실제 backend를 덮어쓰지 않는다. 미학습 9→64→64→6 MLP는 100개 입력의 allclose 검증용이며 실제 학습 정책/로봇 제어기가 아니다. ONNX 그래프를 열었다는 사실은 수치 동등성이나 의미 정확도 보장이 아니다. T04 절대 표적 FAIL과 원본/변환 수치 동등성을 구분한다. 변환된 모델의 실제 SHA를 receipt에서 읽고 예시 해시를 복사하지 않는다.
