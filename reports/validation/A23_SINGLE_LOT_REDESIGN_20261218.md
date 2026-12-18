# A23 Single-Lot Strategy Redesign ? 2026-12-18

## Current result

- Verdict: `A23_BLOCKED_SINGLE_LOT_REGRESSION_FAILURES` / `NOT_READY_FOR_LIVE`.
- Base HEAD: `5704c38c57489347ae0bf17821a5f7715bf4cd46` (`Project200`).
- Clean checkout plus SHA-verified overlay: 122 files, including 56 code files. Preserved fixtures: 103/103 copied; absent 0; SHA mismatch 0.
- Full pytest: **2,227 passed / 15 failed / 5 skipped** (2,247 tests, 744.11s; exit 1).
- Evidence directory: `reports/evidence/A23/full_pytest_A23_single_lot_20261217_v2/`.

## Failure groups

| Area | Failures | Required correction |
|---|---:|---|
| FRESH31 Bridge partial-fill/cancel-race | 2 | Split logical multi-contract legs into one-contract orders. |
| Shared Runtime/margin admission | 3 | Preserve strategy ownership and admission ordering after one-lot slicing. |
| R4 Multi-Leg lifecycle | 3 | Preserve partial-fill, cancel-race and cumulative-fill idempotency. |
| S8 partial-fill profile/hash | 2 | Align validation-only schedule and profile hashes to one-lot semantics. |
| S5 close plan | 2 | Close all remaining lots through repeated one-contract orders; never truncate total close quantity. |
| USER_PARAMETERS initial sync | 1 | Reconcile Track5 manifest, USER_PARAMETERS and parameter register. |
| S6 insurance quantity sensitivity | 1 | Represent a logical multi-contract target as one-contract order slices. |
| S4 pending-close reconciliation | 1 | Preserve pending close and residual quantity while generating one-lot orders. |

## Governing interpretation

`max_order_qty=1` applies to each individual order. It does not cap total logical position quantity or total quantity required to close a position. A multi-contract intent must be decomposed into sequential orders of quantity 1, while preserving fills, pending closes, retries, idempotency and residual-position reconciliation. Do not increase the cap, drop failures, or silently truncate the intended quantity.

## Safety and next gate

No KIS/KRX API, credentials, tokens, `.env`, REAL_VTS, live account/order, scheduler, or new collection was used. Account capital and loss/day/week limits remain null/fail-closed. The implementation and all 15 regression failures must be resolved before A23 can pass. No code commit/push or Live readiness claim is made in this report.

One-lot limits and sensitivity tests only show that configuration affects behavior; they do not establish that the selected values are appropriate or profitable. Synthetic/virtual results are plumbing validation only. Independent review has not been performed.

- JUnit SHA-256 (LF-normalized): `a34d786c3a442c2827956f7a9d2ca5e0fa70e4c809cd8f54f41ad2b9765090bc`; original raw JUnit SHA-256 `51cfac89b7add3c63de969658722d94c876c88e982d886f10e9f69c00316e3f0` is preserved in `junit.raw.xml.gz`.

- Repository-normalized JUnit SHA-256: `2efa27cdc0e50b2ea8ebedea22ef9e6402deebeb097d8dc9f312725c640ec207`; exact raw bytes SHA-256 `a34d786c3a442c2827956f7a9d2ca5e0fa70e4c809cd8f54f41ad2b9765090bc` are preserved in `junit.raw.xml.gz`.
- Repository-normalized stdout SHA-256: `08e24d7c096390fad7decbf646b0ce722f0a0447763827b302540bfd4e9a53fe`; exact raw bytes SHA-256 `9032c7ff576ea231602108e4310772014ff3701bab1c0fd7a30d84fbb19cd7ac` are preserved in `pytest.stdout.raw.txt.gz`.
