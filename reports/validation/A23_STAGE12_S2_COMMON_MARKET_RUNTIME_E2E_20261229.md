# A23 Stage 12 — S2 Common-Market Standard Virtual Runtime E2E

**Status:** PASS - synthetic validation only
**Run:** A23-S2-COMMON-MARKET-FEE-E2E-20261229
**Capital:** KRW 100,000,000 virtual account
**Scope:** S2 standalone; this is not the integrated S1-S9 portfolio.

## Runtime evidence

- Common timeline: 5,193 timestamp batches / 95,094 events across 20261008 to 20270107.
- S2 sidecar: 41,544 quote rows / 848 synthetic option identities registered.
- Natural S2 signals: 3; multi-leg decisions: 3.
- Entry preflight: 2/2 passed.
- Position groups: 2 completed; execution projections: 16; fee-ledger records: 16.
- Terminal quote snapshots primed: 848; synthetic terminal close: 1 plan(s), 4 filled contracts.
- Quote freshness: all completed group snapshots verified true.

## Reconciled costs and PnL

| Measure | KRW |
|---|---:|
| Account realized PnL before fees | -475,000.00 |
| Actual synthetic fee ledger | 16,000.00 |
| Account cash delta after fees | -491,000.00 |
| Separately modeled slippage | 200,000.00 |
| Group net PnL after fees and modeled slippage | -691,000.00 |

- Account cash reconciliation: cash delta equals realized PnL less the fee ledger (within KRW 0.01).
- Group PnL reconciliation: group net equals realized PnL less fees and the separately modeled slippage (within KRW 0.01).
- The slippage assumption is not debited from virtual account cash; it is reported separately from actual fill/account cash accounting.

## Group results

| Group | Realized PnL | Fees | Modeled slippage | Net PnL |
|---|---:|---:|---:|---:|
| A23-S2-COMMON-MARKET-FEE-E2E-20261229-SIG-17-track2_asymmetric_trap-1 | -150,000.00 | 8,000.00 | 100,000.00 | -258,000.00 |
| A23-S2-COMMON-MARKET-FEE-E2E-20261229-SIG-340-track2_asymmetric_trap-1 | -325,000.00 | 8,000.00 | 100,000.00 | -433,000.00 |

## Terminal reconciliation

- Open lots: 0; pending legs: 0; expired residuals: 0.
- Margin used: KRW 0.00; unrealized PnL: KRW 0.00.
- Full flatness: **True**.

## Synthetic data provenance and safety

- Base manifest SHA-256: 0872a5ac5c783230ca61fcb146faee4d3ad8c90a3d52d94c82d3ee7c393f2919.
- S2 sidecar manifest SHA-256: 09c00c96f0ab336e3e88bf01f607c3ade8e17ac6531ade72143962cbb07d8220.
- S2 sidecar data SHA-256: c4360d9baeff1a55b9997b5781dfe88be08839ef3fe3088a192267890bca7832.
- Pricing: BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365.
- IV surface: SAME_DATE_ACCEPTED_S2_ANCHOR_MEDIAN_OR_ASSUMED_SYNTHETIC_BASE_PLUS_ROLLING_REALIZED_VOL_AND_MOMENTUM_SKEW; future anchor observations are disabled.
- Sidecar identity policy is synthetic-only; production runtime eligibility, order submission, Live and REAL_VTS are false.
- Expiry/horizon terminal close is a validation-harness policy, not an operational strategy policy.

## Verification

- Focused regression: **46 passed / 0 failed** (2.72s).
- Standard Runtime E2E: **1 passed / 0 failed** (132.58s).
- Additional S2/U18/U19 identity/provider regression: **102 passed / 0 failed** (11.59s).
- Extended mixed regression diagnostic: **147 passed / 1 intermittent X2 anchor-concurrency failure**; the exact X2 test passed when rerun alone (1 passed, 1.28s). No X2 source file was changed.
- Ruff F63/F7/F82, compileall and git diff check: **PASS**.
- Full repository pytest: **NOT RUN**.

## Remaining boundaries

S2 remains PSB_UNVERIFIED for operational use because official U17 IV/volatility/tradability inputs and authoritative account/cost/margin evidence are unresolved. This synthetic S2 pass does not certify S2 operational readiness or the all-nine portfolio. No capital sweep, minimum capital, portfolio PnL ranking, KIS API, REAL_VTS, Live account or real broker order was used.
