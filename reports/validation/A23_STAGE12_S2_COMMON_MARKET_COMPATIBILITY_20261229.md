# Stage 12 — S2 common-market compatibility probe (2026-12-29)

## Result

`S2_COMMON_MARKET_COMPATIBILITY_BLOCKED / SYNTHETIC_ONLY`. This probe made no code changes to S2 and did not merge or relabel the existing sidecar. It establishes the concrete data/adapter work required before S2 can join the 62-day common Runtime timeline.

## Existing S2 validation evidence

- Focused rerun: `tests/verification/test_run_track2_market_calibrated_runtime_replay.py`, `test_q25_a8_r9_s2_u18_stop_close_runtime_e2e.py`, `test_q25_a8_r9_s2_u18_trailing_runtime_e2e.py`, `test_q25_a8_r9_s2_u19_runtime_restart_e2e.py`, `test_track2_market_calibrated_quote_scenario.py`, and `test_track2_quote_profile_binding.py`: **13 passed in 8.77s**.
- Accepted Runtime v2 base: `data/accepted_market_data/runtime_v2`; 2,072 rows / 1,596 timestamps; underlying range 925.5700–1,050.8441; manifest SHA-256 `7657c90f13a81a7f98a8ccd075a259c8ec9795477a2a0541366094cd87e0360f`.
- Existing S2 quote sidecar: `data/derived_scenario/q25_a8_p2_recovered_track2_four_leg_quotes_v3_market_calibrated_r3_20261115`; 21 candidate timestamps / 84 four-leg quote rows, spanning 2026-10-12 to 2026-10-13. Its quote-scenario manifest binds to the Runtime v2 base manifest SHA above and registry `KOSPI200_ACCEPTED_MARKET_DATA_20261114`.
- Later Notion records No.1539/1540/1808/1853/1922/2012 support validation-only U18 stop/trailing-close and U19 restart passes. Operational stop/trailing thresholds remain unapproved (No.1549); S2 overall remains PSB_UNVERIFIED due U17 official IV/volatility/tradability and authoritative account/cost/margin evidence.

## Common-market incompatibilities

- Common base: `data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026`; 53,550 rows / 5,193 timestamps / 62 trading dates; underlying range 1,044.1555–1,272.8494; 262 synthetic option identities / 6 expiries; all option IV observations are exactly 0.19; manifest SHA-256 `0872a5ac5c783230ca61fcb146faee4d3ad8c90a3d52d94c82d3ee7c393f2919`.
- The old S2 base and common base are bound to different manifest hashes, registry identities, time horizons and spot distributions. Their spot ranges overlap only from 1,044.1555 to 1,050.8441; the old 2-day S2 quotes cannot be directly merged, copied or relabeled into the 62-day common market.
- The common base's constant 0.19 IV surface cannot satisfy Track2's directional put/call IV-skew gate. `SyntheticRuntimeSources` provides time-varying synthetic volume/OBI/POC/basis/volatility features, but it does not create a put/call IV skew; an explicit S2 IV-surface sidecar is required for the strategy to evaluate naturally.
- `Track2ValidationOnlyRuntimeAdapter` currently requires the accepted `accepted-market-data-runtime-v2` evidence contract and `accepted_for_project_verification` metadata. The A23 common-market base is a derived validation-only dataset and must not be falsely relabeled as accepted market data. A dedicated common-market adapter or explicit strict opt-in is required.
- `Track2SyntheticOptionContractSource` filters to S2-prefixed synthetic IDs (`SYNTHETIC_CONTRACT:S2:`); generic common-base IDs (`SYNTHETIC_CONTRACT:`) are not interchangeable. S2-specific synthetic identities and a quote-scenario manifest bound to the common-base SHA are required.

## Required next implementation

1. Build a validation-only S2 common-market sidecar covering the 5,193 common timestamps, with S2-specific monthly synthetic identities, exact four-leg quotes, auxiliary ATM IV observations, and time-varying put/call IV surfaces.
2. Derive IV/spread distributions from the accepted S2 anchors where date/time-aligned; mark any extension beyond those anchors as `ASSUMED_SYNTHETIC`, with explicit pricing model, seed, lineage, hash/bytes/rows and no future-data leakage.
3. Add a dedicated adapter that validates the A23 common-market manifest and sidecar hashes without asserting accepted-market-data status. Preserve exact instrument/expiry/multiplier/quote freshness and fail-closed behavior.
4. Replay on the shared common timeline with the existing Track2 strategy thresholds unchanged. Do not inject signals directly; report only signals actually produced by the strategy.
5. Reconcile S2 fills, U18 exit events, fee/slippage debits, margin, account cash and final zero residuals. Test-only stop/trailing values must remain separate from operational policy.

No S2 common-market Runtime result, S1-S9 portfolio result, minimum-capital result or strategy ranking is claimed by this probe.
