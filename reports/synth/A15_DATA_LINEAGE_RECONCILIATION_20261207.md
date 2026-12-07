# A15 W2 — 보존 데이터 이력 정리 (2026-12-07)

**판정: `PARTIAL / OPEN`** — 오프라인 읽기 전용 조사만 수행. Raw·Canonical·Option Master·manifest 원본은 수정·이동·삭제하지 않았다.

## 조사 범위와 경로

- Git 기준 작업 폴더: `Q25_A12_STRATEGY_VALIDATION_20261205` (HEAD `efb633c`). 이 체크아웃의 `data/`는 113 files / 364,169,361 bytes만 포함한다.
- 보존 원본 조사 위치: `C:\Users\white\Desktop\MovingProject\KOSPI200_Project\data` (읽기 전용). 현재 10,712 files / 20,830,286,826 bytes.
- 토큰 캐시, `.env`, 인증정보는 열람하지 않았다.

## 항목별 결과

| 항목 | 조사 결과 | 상태 | 판정 |
|---|---|---|---|
| L-01 No.1534 인벤토리 차이 | 과거 집계 10,766 files / 20,975,258,623 bytes. 현재 10,712 files / 20,830,286,826 bytes. 차이 -54 files / -144,971,797 bytes. No.1534에 경로별 과거 파일 목록이 없어 추가·누락·크기 변경의 경로별 구분은 불가능 | `단정불가` | `OPEN` — 삭제·손실로 단정하지 않음 |
| M-03 2026-10-01 WS sidecar | `kis_vts_websocket_raw.jsonl` 1,550,825 bytes. 새 SHA-256: `b9b7681518b0502c5e37c13351cdb15af88c4a388e52bc42a39435ffd1adcc49`. `.manifest.json` 및 `.sha256` sidecar 없음. sidecar는 생성하지 않음 | `PARTIAL` | `OPEN` |
| M-06 2026-10-12 REST manifest | `collectors.rest.status=NOT_STARTED`; `historical_market_observations.jsonl.raw.jsonl`은 4,661 rows | `OPEN` | 원인 확정 불가 |
| M-06 2026-10-13 REST manifest | `collectors.rest.status=RUNNING`, `last_result_count=26`, `end_reason=SESSION_END`; raw REST 파일 5,894 rows | `OPEN` | 세션 종료 시 미종료 상태 가능성 |
| Manifest↔산출물 SHA | 200 manifests 점검. 41개 불일치: metadata/sidecar hash 37, derived observation hash 1, missing references 3. Raw JSONL의 manifest 참조 SHA mismatch는 이번 범위에서 발견되지 않음 | `OPEN` | Raw 불변 / 파생·메타 불일치로 분류 |

## Manifest 상태 불일치 — 가설과 확인 방법

| 날짜 | 관측 | 가능한 원인 가설(최대 2개) | 추가 확인 방법 |
|---|---|---|---|
| 2026-10-12 | REST `NOT_STARTED`인데 raw 4,661 rows 존재 | 1) manifest 생성 이후 별도 collector/process가 raw를 기록했으나 manifest 상태를 갱신하지 못함. 2) collector 실행 상태 기록과 raw 파일 기록이 서로 다른 실행 ID/경로를 사용 | run ID, raw 각 행의 수집시각, daily status, collector 로그·프로세스 종료 기록을 읽기 전용 대조 |
| 2026-10-13 | REST `RUNNING`, `last_result_count=26`, `SESSION_END`인데 raw 5,894 rows | 1) 거래 세션 종료 시 collector가 정상 finalize 되기 전에 종료되어 RUNNING이 남음. 2) 결과 일부 저장은 완료됐으나 manifest 최종 상태 기록이 누락됨 | 시작/종료 시각, 26개 target 목록, raw 행별 request/response 시각, collector 로그와 process exit 기록 대조 |

가설은 사실로 확정하지 않았다. manifest 및 raw 파일은 그대로 보존했다.

## Manifest SHA 불일치 목록

아래는 `data/kis_market_data_restart/**/manifest.json`의 선언 SHA와 현재 파일 SHA 비교 결과다. `HASH_MISMATCH`는 선언 당시 파일과 현재 파일이 다르다는 뜻이며, 원인이나 Raw 손실을 뜻하지 않는다.

| 구분 | 날짜/경로 | 대상 | 수량 | 상태 |
|---|---|---|---:|---|
| 파생 산출물 | `2026-10-02/manifest.json` | `historical_market_observations.jsonl.observations.jsonl` | 1 | `HASH_MISMATCH` |
| 메타/sidecar | `2026-10-02` | `daily_status.json`, `kis_vts_websocket_raw.jsonl.manifest.json` | 2 | `HASH_MISMATCH` |
| 메타/sidecar | `2026-10-14` | `daily_status.json`, `kis_vts_subscription_events.manifest.json`, `kis_vts_websocket_raw.jsonl.manifest.json` | 3 | `HASH_MISMATCH` |
| 메타 | `20260922`–`20260930` | 각 `daily_status.json` | 9 | `HASH_MISMATCH` |
| 메타/누락 참조 | `20261001` | `daily_status.json`; manifest에 선언된 `h0ioasp0_collect_test.err.log`, `h0ioasp0_collect_test.out.log`, `ws_canonical_test.jsonl.observations.jsonl` 미존재 | 4 | 1 mismatch + 3 missing |
| 메타/sidecar | `20261003`–`20261011` | 각 `daily_status.json`; `20261006`–`20261008`의 WS raw sidecar | 12 | `HASH_MISMATCH` |
| 메타/sidecar | `20261012` | `daily_status.json`, subscription sidecar, WS raw sidecar | 3 | `HASH_MISMATCH` |
| 메타/sidecar | `20261013` | `daily_status.json`, subscription sidecar, WS raw sidecar | 3 | `HASH_MISMATCH` |
| 메타/sidecar | `20261015` | `daily_status.json`, subscription sidecar, WS raw sidecar | 3 | `HASH_MISMATCH` |
| 메타 | `20261019` | `daily_status.json` | 1 | `HASH_MISMATCH` |
| **합계** | 200 manifests 검사 | metadata/sidecar 37, derived 1, missing references 3 | **41** | `OPEN` |

## 보존 원칙 확인

- Raw, Canonical, Option Master, manifest 원본은 읽기만 했다.
- 2026-10-01 sidecar는 새로 만들지 않았다.
- 과거 파일 경로 목록이 없는 54-file delta는 삭제·손실로 단정하지 않는다.
- 파생·메타 SHA 불일치를 Raw 원본 변조로 확대 해석하지 않는다.
