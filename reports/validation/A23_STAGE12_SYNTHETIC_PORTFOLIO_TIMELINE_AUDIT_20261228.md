# A23 Stage 12 ? Synthetic Portfolio Timeline Compatibility Audit (2026-12-28)

## Scope

This checkpoint establishes reusable infrastructure for combining strategy-specific synthetic option identities and replay events. It does not certify a 9-strategy shared-account run and does not calculate capital requirements or PnL.

## Implemented

- `build_synthetic_option_master_from_sources()` merges multiple independently adapter-validated synthetic datasets into one in-memory Option Master. It requires each adapter to match its dataset root, exact expiry, synthetic contract namespace, positive finite strike/multiplier, and rejects conflicting duplicate identities. Standard/KIS instrument IDs are never assigned.
- `SyntheticPortfolioReplayTimeline` merges strategy replay streams by timestamp. It requires timezone-aware monotonic streams, rejects underlying-price disagreement at a shared timestamp, and rejects conflicting duplicate instrument quotes. It registers all same-time option quotes in both `SyntheticRuntimeSources` and the Virtual Market quote book before replaying every source tick in deterministic batch order through `publish_replay_tick`. Publishing only the anchor tick hid non-anchor contract classes (notably S7 weekly ticks) from `StandardRuntimeInputProvider`; publishing ticks without first registering all same-time market quotes also caused `MULTI_LEG_GROUP_PREFLIGHT_QUOTE_REQUIRED` on the first leg of a multi-leg entry.
- Factory now binds Track6/S6, Track7/S7 and Track8/S8 validation adapters to the shared run ID. Track2 synthetic identity handling is included in the validation-only identity path.
- Portfolio mode is opt-in and fail-closed: all nine strategies in canonical order, all typed strategy adapters, distinct adapter instances, Stage9 S3/S5 approval, Stage11 S4 option lifecycle approval, synthetic Greeks provider, Track6 lifecycle config, and portfolio RiskEngine are required.

## Verification

- New portfolio Option Master/timeline tests: 8 passed.
- Portfolio mode guards and existing adapter-isolation regression: 11 passed.
- Freshness-provider regressions: 6 passed.
- S7 factory binding regression: 3 passed; S8 natural Runtime: 4 passed; S6 factory binding: 1 passed; Track2 adapter/guard tests: 8 passed.
- Changed-file Ruff F63/F7/F82, compileall, and `git diff --check`: passed.

## Existing data compatibility finding

A read-only replay audit used the existing S7, S8-normal and S9 synthetic datasets:

- S7: 216 rows, 2026-11-02 through 2026-11-12, underlying 500.0.
- S8 normal: 216 rows, same date range, underlying 500.0.
- S9 independent overnight: 4 rows, 2026-11-06 and 2026-11-09; underlying values 500.4 and 506.0.
- The combined replay fails closed at `2026-11-09T09:00:00+09:00`: S7/S8 report 500.0 while S9 reports 506.0.

These are independent scenario fixtures, not initially a common market path. An explicit opt-in synthetic rebase was then added to the timeline helper:

- Preferred anchor: S7 underlying path (500.0). When S7 has no event at a timestamp, the lexicographically first available strategy source becomes the deterministic fallback anchor; at 2026-11-06 15:00 the only source is S9 (500.4).
- At 2026-11-09 09:00, S9 spot 506.0 is rebased to S7/S8 spot 500.0 using the S9 tick's delta/gamma second-order Taylor adjustment: `new premium = old premium + delta ? dS + 0.5 ? gamma ? dS?`; delta is updated by `gamma ? dS`. Strike and contract multiplier remain unchanged.
- Rebase is opt-in only, maximum absolute shift 10 points, and fails closed when Greeks/quotes are absent, invalid, or adjusted prices become non-positive. It is an `ASSUMED_SYNTHETIC` approximation, not Black-Scholes repricing or evidence of real market prices.
- With this explicit policy, S7/S8/S9 fixtures merge into 55 timestamp batches / 436 option ticks; S7 and S8 contribute 54 timestamps each, S9 contributes 2. All merged ticks at each batch share one underlying price. The follow-up publish-path correction now delivers all 436/436 source ticks to the common Virtual Market after priming every same-time quote. A runtime-publisher simulation confirmed 55 batches, 436 quotes primed, and 436 market ticks published in matching order. This merged three-strategy timeline result is data-plumbing evidence only. Natural S7 orders/fills were separately tested in the S7-only E2E below; no simultaneous S1-S9 portfolio orders or cross-strategy margin contention have been tested.

A broader read-only inventory shows the remaining S1/S2/S3-S5/S6 sources also do not form a common path without new derivatives: S1 has 8 signal-only events at 100.0?107.5 with no contract identity; S2's 168 quote-sidecar rows are calibrated around 1034.62 on 2026-10-12; P5 S3/S5 has 107,100 rows across 62 trading days (2026-10-08 to 2027-01-07) and spot 1044.1555?1272.8494, but its manifest explicitly says `identity_policy.runtime_use=PROHIBITED`; S6 has 37,056 rows on 2026-11-02 with spot 450.0?505.777. P5 must not be fed directly into Runtime. A separate derivative dataset with its own validation-only manifest, synthetic identities, and pricing lineage is required before it can become a common portfolio source.

## Follow-up publisher and S7 multi-group corrections (2026-12-28)

- Initial implementation published only `batch.anchor_tick` after caching all same-time quotes. This hid non-anchor weekly/monthly/event contract classes from `StandardRuntimeInputProvider`.
- The publisher now primes each quote in `SyntheticRuntimeSources`, registers it in the Virtual Market through `register_replay_option_quote`, then updates the current tick and emits each source event through `publish_replay_tick`. This also prevents the first leg of a multi-leg order from running before the paired quote is present in the market quote book.
- A natural S7-only Runtime E2E over the existing 9-trading-day fixture (2026-11-02 through 2026-11-12) produced 4 expiry groups and 16 one-lot fills (8 entry + 8 close). All groups closed; final open lots 0 and pending orders 0.
- S7 terminal close resolution now scopes the close plan to the strategy state's exact active expiry. Without this filter, simultaneous open weekly expiry groups caused `AMBIGUOUS_OPEN_POSITION_GROUPS`.
- S7-only account result at 250M KRW initial capital: realized PnL -872,500 KRW; peak margin used 1,210,000 KRW; minimum available cash 248,460,000 KRW (peak encumbrance 1,540,000 KRW). The fee ledger recorded 16 execution rows but every fee amount was 0 KRW; therefore this is fee-unadjusted synthetic realized PnL, not net profitability. It is not a 9-strategy portfolio result.
- Follow-up focused tests: 15 passed across timeline/Option Master/S7 natural E2E; 20 passed across S7 multi-group and portfolio guard regressions. The 3-strategy replay delivered 436/436 source ticks across 55 batches. Full pytest remains unrun; no code commit/push.

## Status

`S7_S8_S9_SYNTHETIC_TIMELINE_PASS / FULL_S1_S9_COMMON_RUNTIME_DATASET_NOT_READY / SYNTHETIC / NOT_READY_FOR_LIVE`.

No real account, KIS/KRX API, REAL_VTS, Live or broker order was used. No commit or push was made. Existing S4 UI changes and unrelated untracked evidence remain untouched.
