# Project200 Current Status

> SYNTHETIC / NOT_READY_FOR_LIVE. This document is generated from status/validation_registry.v1.json.

- Registry HEAD: `6ac2b91f3f59d41791c4f0e21f33b5248de64b4c`
- Working HEAD: `6ac2b91f3f59d41791c4f0e21f33b5248de64b4c`
- HEAD relation: **MATCH**
- Generated UTC: 2026-12-15T03:34:44.379451+00:00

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

- **H-01 (High)** OPEN; affected: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **H-02 (High)** OPEN; affected: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **H-03 (High)** OPEN; affected: S2, S6, S9.
- **H-04 (High)** OPEN; affected: S2.
- **H-05 (High)** OPEN; affected: S9.
- **M-01 (Medium)** OPEN; affected: S2.
- **M-02 (Medium)** OPEN; affected: S1, S2, S3, S4, S5, S6, S7, S8, S9.
- **M-03 (Medium)** PARTIAL_OPEN; affected: S2, S6, S9.
- **M-04 (Medium)** OPEN; affected: S4.
- **M-05 (Medium)** UNVERIFIED; affected: UNVERIFIED.
- **M-06 (Medium)** OPEN; affected: S2.
- **M-07 (Medium)** OPEN; affected: S2.
- **L-01 (Low)** OPEN_INDETERMINATE; affected: UNVERIFIED.

## OPEN_MISMATCH

- **OM-03 S3 TIMESTAMP_SOURCE** values: conflicting timestamps; ACKNOWLEDGED_PRESERVED_BY_USER.
- **OM-04 GLOBAL/S8 MARGIN_UTILIZATION_CAP** values: 0.50 global config vs 0.85 code/S8 path vs 0.30 A17 delegated documentation policy; ACKNOWLEDGED_PRESERVED_BY_USER.

## Resolved by user decision

- **OM-01 S9 ENTRY_TIME** selected: 15:00 KST; RESOLVED_BY_USER_DECISION (2026-12-13).
- **OM-02 S7 TRAILING_DRAWDOWN** selected: 0.10; RESOLVED_BY_USER_DECISION (2026-12-15).

## Gates and validation

- Stage 5: DRAFT
- Stage 7: WRITTEN_APPROVAL_PENDING
- Independent review: DEFERRED_BY_USER
- Account capital: None / new entries: 0
- Operational risk values: null_fail_closed / operational config mutated: False
- Clean-checkout pytest: 2220 passed / 0 failed / 5 skipped
- Pytest HEAD: `6ac2b91f3f59d41791c4f0e21f33b5248de64b4c`; environment: fresh local clone at recorded HEAD + SHA-verified A22 working-tree source overlay + SHA-verified preserved fixture copies
- Fixtures: 103/103 copied; absent=0; SHA mismatch=0
- Skip audit: [reports/validation/A21_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261212.md](../reports/validation/A21_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261212.md)
- Shared natural-signal runtime: PLUMBING_ONLY (0/8); market-day soak=BLOCKED_DATA_INSUFFICIENT
- U7 analysis: [report](../reports/validation/A20_U7_SINGLE_RUNTIME_NATURAL_SIGNAL_GAP_ANALYSIS_20261209.md)
- A22 P2 parameter connectivity: [report](../reports/validation/A22_P2_PARAMETER_CONNECTIVITY_DISPOSITION_20261213.md)
- A21 R1 structure baseline: A 2 / B 81 / C 0; A22 P2 B items: 23 CONNECTED / 58 FILE_ONLY: [item dispositions](../reports/validation/A22_P2_PARAMETER_CONNECTIVITY_DISPOSITION_20261213.md)
- A22 sensitivity tests: 25 passed: [report](../reports/validation/A22_P2_PARAMETER_CONNECTIVITY_DISPOSITION_20261213.md)
- User decision cards: 25 unique / 2 applied / 0 pending / 1 blocked / 2 unresolved mismatches: [decision cards](../docs/USER_DECISION_CARDS_20261212.md)
- USER_PARAMETERS: CONNECTED 25 / FILE_ONLY 195 / LOCAL_ONLY 0 (total 220)
- Registry SHA-256: SIDECAR

## Fixed safety boundary

Synthetic/virtual results are plumbing validation only. They do not prove broker behavior, fill quality, profitability, or account limits. Independent review has not been performed. The UI is evidence-only and does not operate safety switches. Live readiness: **NOT_READY_FOR_LIVE**.
