# A20 U7 — 단일 런타임 자연 신호 통합 갭 분석 (2026-12-09)

## 현재 근거와 경계

A15 W3 및 A19 Stage 2–4 보고서의 현행 판정을 재사용했다. A20 범위에서는 새 합성 시나리오, 새 시장 데이터, 신규 micro-hardening checkpoint를 만들지 않았다.

- 8개 공유 전략(S4 제외)의 단일 자연 신호 런타임 완주 증거는 없다. 공유 synthetic ledger는 full runtime E2E 증거가 아니다.
- 기존 shared-runtime E2E는 `tests/application/composition/test_q25_a8_r9_strategyhub_shared_runtime_e2e.py`의 `_ScenarioLifecycleStrategy` 테스트 신호 driver를 사용한다.
- 목표 흐름: Market Input → Signal → Risk → Virtual Order → Fill → Position → Risk State.
- S3의 49,140-event 3m artifact는 신호 0건 / unavailable 11건이었고, `VMS_UNDERLYING_SAME_TIMESTAMP_MISMATCH`가 확인됐다. basis/cash-proxy model 및 cost sensitivity 통과는 자연 신호 replay 증거가 아니다.
- S5의 3m artifact 관측 3 signals / 2 fills는 D2–D8 policy digest와 연결된 runtime evidence가 아니다. 현재 전략 코드 경로는 `UNAPPROVED_REPLACEMENT_REQUIRED`로 분류됐다.
- S4는 isolated Greeks/hedge only이며 shared/default runtime composition에서 제외된다.
- 시장 하루 soak은 `BLOCKED_DATA_INSUFFICIENT`: S8의 216 events는 2026-11-02~2026-11-12 여러 날짜에 분산되고 마지막 event가 15:10이다. 연속 08:45–15:45 session 증거가 아니다. S9 manifest도 4 records에 그친다.

## 단절별 분류 및 예상 규모

| 단절 | 현재 상태 | 분류 | 예상 변경 규모(추정) | A20 처리 |
|---|---|---|---|---|
| S3 자연 신호 source/replay | timestamp/underlying quote provenance 충돌, 자연 신호 0 | 실데이터·동일시각 provenance 필요 | 3–5 source/test files + 보존 입력 재대조 | 구현 금지, 기존 mismatch 유지 |
| S5 gap/option signal → shared runtime | 관측 signal/fill과 D2–D8 policy runtime 연결 증거 없음 | 새 합성 시나리오 또는 별도 policy-to-runtime 결정 필요 | 4–6 source files + 3–5 tests | 사용자 결정 카드 |
| S1/S2/S6/S7/S8/S9 개별 runtime 경로 | 전략별 제한 replay는 있으나 공통 composition 완주 증거 없음 | 기존 결과 보존 연결은 가능하나 자연 신호 동등성 증거 필요 | 2–4 adapter/composition files + 3–4 tests | 현재 동작 보존 증거가 없어 구현 보류 |
| 8개 전략 단일 runtime composition | 공유 ledger와 자연 signal runtime이 서로 다른 경로 | 새 통합 시나리오 및 composition 증거 필요 | 6–10 source files + 5–8 tests | 사용자 결정 카드 |
| test-only signal driver 의존 | shared E2E가 `_ScenarioLifecycleStrategy`를 통해 신호를 주입 | 실제 전략 신호 source로 교체하려면 별도 signal contract 검증 필요 | 1–3 test/adapter files + 2–4 tests | driver 제거·대체 보류 |
| 하루 soak | 연속 session input 부족 | 실데이터 필요 | preserved session dataset + manifest + soak runner/test | 데이터 생성·수집 금지, BLOCKED_DATA_INSUFFICIENT 유지 |

*파일·테스트 수는 현재 테스트/보고서 경로를 기준으로 한 작업량 추정치이며 확정 설계가 아니다.*

## A20 결정

- 동작 보존이 이미 입증된 소규모 단일 연결 변경은 현재 확인되지 않았다. 따라서 runtime source 변경은 0건이다.
- S3 timestamp/provenance, S5 policy/runtime 결합, 8-strategy composition, test-driver 대체는 별도 사용자 결정 범위로 남긴다.
- 하루 soak를 위한 인위 데이터 생성이나 새 수집은 수행하지 않는다.
- 레지스트리와 Validation Evidence 화면은 S3/S5 및 full StrategyHub natural runtime을 `PLUMBING_ONLY` / `BLOCKED_DATA_INSUFFICIENT` 범위로 계속 표시한다.

## 근거

- `docs/A19_PRELIVE_FINAL_PREPARATION_REPORT_20261208.md`
- `reports/synth/A19_STAGE2_4_SYNTHETIC_GAP_CLOSURE_20261208.md`
- `reports/synth/A15_VIRTUAL_OPERATIONS_COMPLETION_20261207.md`
- Notion No.2020 (A15 W3), No.2023–2025 (A16–A18)

고정 판정: `NOT_READY_FOR_LIVE`.
