# Project200 Current Status

> SYNTHETIC / NOT_READY_FOR_LIVE. This document is generated from status/validation_registry.v1.json.

- Tested code HEAD: `39ae05191a942ab3327ee626b608f86762046c66`
- Generated UTC: 2026-12-23T06:20:08.930140+00:00

## Strategy validation evidence

| Strategy | Stage 2 · SYNTHETIC | Stage 3 · SYNTHETIC | Stage 4 · SYNTHETIC_ACCOUNT | REAL_PRESERVED | Completed RT |
|---|---|---|---|---|---:|
| S1 | VALIDATION_ONLY_PASS(scope=S1-bounded-existing-replay) | VALIDATION_ONLY_PASS(scope=S1-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 |
| S2 | BLOCKED_U17 | VALIDATION_ONLY_PASS(scope=S2-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_U17 | 1/30 |
| S3 | OPEN_MISMATCH | VALIDATION_ONLY_PASS(scope=S3-basis-and-cost-proxy-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | OPEN_MISMATCH | NOT_PROVIDED/30 |
| S4 | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=S4-isolated-Greeks-hedge-sensitivity) | PLUMBING_ONLY | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 |
| S5 | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=S5-user-approved-synthetic-policy-cost-boundaries) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 |
| S6 | VALIDATION_ONLY_PASS(scope=S6-bounded-replay) | VALIDATION_ONLY_PASS(scope=S6-risk-regime-and-reserve-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 |
| S7 | VALIDATION_ONLY_PASS(scope=S7-bounded-natural-signal-replay) | VALIDATION_ONLY_PASS(scope=S7-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 |
| S8 | VALIDATION_ONLY_PASS(scope=S8-bounded-natural-signal-replay) | VALIDATION_ONLY_PASS(scope=S8-relative-cost-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 |
| S9 | VALIDATION_ONLY_PASS(scope=S9-bounded-branch-replay) | VALIDATION_ONLY_PASS(scope=S9-risk-regime-and-reserve-sensitivity) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT) | BLOCKED_DATA_INSUFFICIENT | NOT_PROVIDED/30 |

## Defect ledger

- **H-01 (High)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **H-02 (High)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **H-03 (High)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S2, S6, S9.
- **H-04 (High)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S2.
- **H-05 (High)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S9.
- **M-01 (Medium)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S2.
- **M-02 (Medium)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **M-03 (Medium)** PARTIAL_OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S2, S6, S9.
- **M-04 (Medium)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S4.
- **M-05 (Medium)** UNVERIFIED; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: UNVERIFIED.
- **M-06 (Medium)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S2.
- **M-07 (Medium)** OPEN; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: S2.
- **L-01 (Low)** OPEN_INDETERMINATE; synthetic: NOT_CLASSIFIED; real evidence: NOT_CLASSIFIED; affected: UNVERIFIED.

## OPEN_MISMATCH

- **OM-03 S3 TIMESTAMP_SOURCE** values: conflicting timestamps; ACKNOWLEDGED_PRESERVED_BY_USER.

## Resolved by user decision

- **OM-01 S9 ENTRY_TIME** selected: 15:00 KST; RESOLVED_BY_USER_DECISION (2026-12-13).
- **OM-02 S7 TRAILING_DRAWDOWN** selected: 0.10; RESOLVED_BY_USER_DECISION (2026-12-15).
- **OM-04 GLOBAL/S8 MARGIN_UTILIZATION_CAP** selected: 0.50 global runtime cap; RESOLVED_BY_A23_GLOBAL_02_RUNTIME_MAPPING (2026-12-16).

## Gates and validation

- Stage 5: DRAFT
- Stage 7: WRITTEN_APPROVAL_PENDING
- Independent review: DEFERRED_BY_USER
- Account capital: None / new entries: 0
- Operational risk values: max_order_qty=1; max_margin_utilization_ratio=0.50; capital_and_loss_amounts=null_fail_closed / operational config mutated: True
- Clean-checkout pytest: 2387 passed / 0 failed / 1 skipped
- Pytest HEAD: `39ae05191a942ab3327ee626b608f86762046c66`; environment: D-drive clean checkout at Project200 HEAD + SHA-verified working-tree overlay and preserved fixtures; serial pytest subprocesses; max 10 node IDs/stage; 180-second stage timeout; TEMP/TMP/PYTHONPYCACHEPREFIX/basetemp/output all on D:
- Pytest stages: 385 serial file-level stages; timeout 180s/stage; timed out 0.
- Fixtures: 103/103 copied; absent=0; SHA mismatch=0
- Skip audit: [reports/evidence/A23/stage11_20261223/full_regression_verified_final_20261223/skip_audit.md](../reports/evidence/A23/stage11_20261223/full_regression_verified_final_20261223/skip_audit.md)
- A23 Stage 9 natural Runtime: SYNTHETIC_VALIDATION_ONLY_PASS; strategy coverage 9/9; shared Runtime 8/8; S3/S5 added; report [reports/validation/A23_STAGE9_S3_S5_RUNTIME_NATURAL_SIGNAL_REPORT_20261223.md](../reports/validation/A23_STAGE9_S3_S5_RUNTIME_NATURAL_SIGNAL_REPORT_20261223.md).
- A23 Stage 10 S4 shared Runtime hedge flow: SYNTHETIC_SHARED_RUNTIME_HEDGE_FLOW_PASS_PARTIAL; natural MINI-futures hedge entry/close; co-selected TRACK1_TAIL_DEFENSE; full option lifecycle INCOMPLETE; report [reports/validation/A23_STAGE10_S4_SHARED_RUNTIME_HEDGE_REPORT_20261223.md](../reports/validation/A23_STAGE10_S4_SHARED_RUNTIME_HEDGE_REPORT_20261223.md).
- A23 Stage 11 S4 option lifecycle: SYNTHETIC_SHARED_RUNTIME_S4_OPTION_LIFECYCLE_PASS; synthetic long-ATM-straddle entry, aggregate CALL+PUT Greeks, MINI hedge, and 15:10 terminal close; production eligible=False; report [reports/validation/A23_STAGE11_S4_OPTION_LIFECYCLE_REPORT_20261223.md](../reports/validation/A23_STAGE11_S4_OPTION_LIFECYCLE_REPORT_20261223.md).
- Shared natural-signal runtime: PLUMBING_ONLY (0/8); market-day soak=BLOCKED_DATA_INSUFFICIENT
- U7 analysis: [report](../reports/validation/A20_U7_SINGLE_RUNTIME_NATURAL_SIGNAL_GAP_ANALYSIS_20261209.md)
        "- A23 B81 parameter disposition: [report](../reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md)",
        "- A21 R1 structure baseline: A 2 / B 81 / C 0; A23 exact B81: 21 CONNECTED / 60 FILE_ONLY; A22 aggregate superseded due membership mismatch.",
- A22 sensitivity tests: 25 passed: [report](../reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md)
- User decision cards: 25 unique / 4 applied / 0 pending / 0 blocked / 1 unresolved mismatches: [decision cards](../docs/USER_DECISION_CARDS_20261212.md)
- USER_PARAMETERS: CONNECTED 25 / FILE_ONLY 195 / LOCAL_ONLY 0 (total 220)
        "- A23 T5 applied limits UI: read-only; [evidence](../reports/validation/A23_T5_UI_APPLIED_LIMITS_EVIDENCE_20261216.md)",
- Registry SHA-256: SIDECAR

## Fixed safety boundary

Synthetic/virtual results are plumbing validation only. They do not prove broker behavior, fill quality, profitability, or account limits. Independent review has not been performed. The UI is evidence-only and does not operate safety switches. Live readiness: **NOT_READY_FOR_LIVE**.
