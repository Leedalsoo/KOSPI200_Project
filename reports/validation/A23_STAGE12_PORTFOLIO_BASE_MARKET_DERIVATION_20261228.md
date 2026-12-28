# A23 Stage 12 ? Common 3-Month Portfolio Base Market Derivation (2026-12-28)

## Purpose and source boundary

A separate validation-only dataset was derived from `data/derived_scenario/p5_run_20261026_trend_up_seed20261026`. The P5 source manifest explicitly declares `identity_policy.runtime_use=PROHIBITED`; the original P5 dataset was not fed directly to Runtime and was not modified. The derivative records the source manifest hash and retains the source-use prohibition as lineage metadata.

## Derived dataset

- Output: `data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026`
- Manifest status: `DERIVED_SYNTHETIC_DATASET_NOT_YET_RUNTIME_ACCEPTED`
- Runtime scope declared by the new manifest: `SYNTHETIC_VALIDATION_ONLY`; production runtime eligibility false.
- Source manifest SHA-256: `47d6746bfd7abfea9d52016434ca06f097ca117e6724f96c522b58eb8e5590f5`
- Derived manifest SHA-256: `0872a5ac5c783230ca61fcb146faee4d3ad8c90a3d52d94c82d3ee7c393f2919`
- 62 date partitions, 53,550 replay rows, 136,617,109 bytes.
- Horizon: 2026-10-08 through 2027-01-07; 62 trading days (three-month source scenario).
- One deterministic scenario: `A23_PORTFOLIO_TREND_UP_SEED20261026`.
- 262 synthetic-only option identities across 6 expiries; all `stnd_iscd` values remain null and all routing IDs use `SYNTHETIC_CONTRACT:`.
- Delta/gamma recomputed with zero-rate/zero-dividend Black-Scholes using source IV and time-to-expiry. Source bid/ask/last premiums were preserved, not repriced. Top-of-book quantities are set to one for the one-lot validation cap.
- A synthetic non-authoritative trading calendar was built from the P5 trading-day manifest and KRX holiday-file exclusions.

## Replay and Option Master checks

- `SyntheticReplayAdapter` verified all 62 output partition hashes/byte counts/row counts.
- `HighSpeedReplayRunner` replayed all 53,550 rows in monotonic timestamp order.
- `SyntheticPortfolioReplayTimeline` produced 5,193 timestamp batches; all option ticks within each batch shared one underlying price.
- The merged in-memory Option Master contained 262 identities; all rows had computed delta/gamma.

## Strategy coverage carried from source

| Strategy path | Source lifecycle coverage | Interpretation |
| --- | --- | --- |
| S6 daily tail insurance | FULL, 62 days | Daily pair data coverage exists in source metadata; Runtime adapter/gate still must be bound to the new derivative. |
| S7 weekly skew insurance | PARTIAL, 5 days | Weekly contract data is absent for later weeks. This is a hard blocker for a full 2/3-month S7 run. |
| S8 monthly strangle | FULL, 62 days | Monthly pair data coverage exists in source metadata; Runtime adapter still must be bound to the new derivative. |

S1 remains signal-only / execution disabled under No.1920. S2's separate 168-row four-leg sidecar, S4 lifecycle policy, and S9 event/overnight adapter are not yet integrated into this base dataset. S3/S5 natural signals have not been re-run on the derivative.

## Status and restrictions

`COMMON_3M_BASE_DATASET_DERIVED / REPLAY_AND_OPTION_MASTER_PASS / STRATEGY_RUNTIME_NOT_YET_ACCEPTED / SYNTHETIC / NOT_READY_FOR_LIVE`.

This is not yet a strategy portfolio simulation. No orders, fills, margin competition, PnL, capital requirement, or ranking were measured. Do not interpret the dataset's declared validation-only scope as approval to use it in the full portfolio Runtime until strategy-specific adapters/manifests and lifecycle coverage are reconciled. No KIS/REAL_VTS/Live/broker API or real order was used. No source P5 files were modified.
