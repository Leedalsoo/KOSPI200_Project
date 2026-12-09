# Project200 — 현행 검증 상태

> SYNTHETIC / NOT_READY_FOR_LIVE. 이 문서는 status/validation_registry.v1.json에서 생성됨.

- 레지스트리 생성 HEAD: `8a5ad0259230a2238a4f76d96d4b9e4b80cb3f98`
- 렌더링 시점 HEAD: `32420e7ba472fe65665269b9c019c29aec924832`
- HEAD 상태: **CURRENT**
- HEAD 관계: CODE_OVERLAY_VERIFIED
- 생성 시각(UTC): 2026-12-09T15:02:38.795627+00:00

## 전략별 검증 근거

| 전략 | Stage 2 · SYNTHETIC | Stage 3 · SYNTHETIC | Stage 4 · SYNTHETIC_ACCOUNT | REAL_PRESERVED | 왕복 수 |
|---|---|---|---|---|---|
| S1 | VALIDATION_ONLY_PASS(scope=S1-bounded-existing-replay) | VALIDATION_ONLY_PASS(scope=S1-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 · PSB_UNVERIFIED |
| S2 | BLOCKED_U17 | VALIDATION_ONLY_PASS(scope=S2-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_U17 | 1/30 · PSB_UNVERIFIED |
| S3 | OPEN_MISMATCH | VALIDATION_ONLY_PASS(scope=S3-basis-and-cost-proxy-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | OPEN_MISMATCH | NOT_PROVIDED/30 · PSB_UNVERIFIED |
| S4 | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=S4-isolated-Greeks-hedge-sensitivity) | PLUMBING_ONLY | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 · PSB_UNVERIFIED |
| S5 | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=S5-user-approved-synthetic-policy-cost-boundaries) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 · PSB_UNVERIFIED |
| S6 | VALIDATION_ONLY_PASS(scope=S6-bounded-replay) | VALIDATION_ONLY_PASS(scope=S6-risk-regime-and-reserve-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 · PSB_UNVERIFIED |
| S7 | VALIDATION_ONLY_PASS(scope=S7-bounded-natural-signal-replay) | VALIDATION_ONLY_PASS(scope=S7-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 · PSB_UNVERIFIED |
| S8 | VALIDATION_ONLY_PASS(scope=S8-bounded-natural-signal-replay) | VALIDATION_ONLY_PASS(scope=S8-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 · PSB_UNVERIFIED |
| S9 | VALIDATION_ONLY_PASS(scope=S9-bounded-branch-replay) | VALIDATION_ONLY_PASS(scope=S9-risk-regime-and-reserve-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 · PSB_UNVERIFIED |

## 결함 원장

- **H-01 (High)** — OPEN; 영향: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **H-02 (High)** — OPEN; 영향: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **H-03 (High)** — OPEN; 영향: S2, S6, S9.
- **H-04 (High)** — OPEN; 영향: S2.
- **H-05 (High)** — OPEN; 영향: S9.
- **M-01 (Medium)** — OPEN; 영향: S2.
- **M-02 (Medium)** — OPEN; 영향: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **M-03 (Medium)** — PARTIAL_OPEN; 영향: S2, S6, S9.
- **M-04 (Medium)** — OPEN; 영향: S4.
- **M-05 (Medium)** — UNVERIFIED; 영향: UNVERIFIED.
- **M-06 (Medium)** — OPEN; 영향: S2.
- **M-07 (Medium)** — OPEN; 영향: S2.
- **L-01 (Low)** — OPEN_INDETERMINATE; 영향: UNVERIFIED.

## OPEN_MISMATCH

- **OM-01 S9 ENTRY_TIME** — 15:10 vs 15:00; PENDING.
- **OM-02 S7 TRAILING_DRAWDOWN** — 0.20 vs 0.10; PENDING.
- **OM-03 S3 TIMESTAMP_SOURCE** — conflicting timestamps; PENDING.

## 게이트 및 전역 사실

- Stage 5: DRAFT
- Stage 7: WRITTEN_APPROVAL_PENDING
- 독립 검토: DEFERRED_BY_USER
- 계좌 자본: None / 신규 진입: 0
- 운영 위험값: null_fail_closed / 운영 설정 변경: False
- 전체 pytest: 2193 passed / 0 failed / 5 skipped
- pytest HEAD: `8a5ad0259230a2238a4f76d96d4b9e4b80cb3f98`; 환경: fresh local clone at recorded HEAD + SHA-verified A20 working-tree source overlay + SHA-verified preserved fixture copies
- pytest fixture: 103/103 copied; absent=0; SHA mismatch=0
- skip 원인표: [reports/validation/A20_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261209.md](../reports/validation/A20_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261209.md)
- 단일 런타임 자연 신호: PLUMBING_ONLY (0/8); soak=BLOCKED_DATA_INSUFFICIENT
- U7 갭 분석: [보고서](../reports/validation/A20_U7_SINGLE_RUNTIME_NATURAL_SIGNAL_GAP_ANALYSIS_20261209.md)
- U4–U5 파라미터 연결: [보고서](../reports/validation/A20_U4_U5_PARAMETER_CONNECTIVITY_20261209.md)
- 파라미터: CONNECTED 0 / FILE_ONLY 220 / LOCAL_ONLY 0 (sync group count; parameter item count 220)
- 레지스트리 무결성 SHA-256: SIDECAR

## 고정 안전 고지

합성·가상 결과는 배관 검증일 뿐이며 실제 브로커 동작, 체결 품질, 수익성, 계좌 한도는 입증되지 않았다. 독립 검토는 수행되지 않았다. UI는 검증 근거를 보여 주는 도구이며 안전 스위치를 조작하지 않는다. 실투자 준비 판정: NOT_READY_FOR_LIVE.
