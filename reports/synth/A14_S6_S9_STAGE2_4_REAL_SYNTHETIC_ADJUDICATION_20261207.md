SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 S6/S9 Stage 2–4 actual-data adjudication and synthetic validation (2026-12-07)

## Scope

- Reuse latest Notion No.1997/2001/2002 and A14 No.2008 evidence; no duplicate full strategy replay.
- REAL_PRESERVED market inputs and SYNTHETIC execution/runtime evidence are reported separately.
- No KIS/KRX API, authentication, `.env`, token, REAL_VTS order, real account, collector, scheduler or operating-setting access/change.
- S4 remains DISABLED; S5 D2–D8 remain undecided; S2 U17 official IV basis remains unresolved. Account capital/risk remain null/fail-closed; 0 new pairs; `operational_config_mutated=false`.

## Stage 2 — signal and replay

### REAL_PRESERVED

- 2026-10-01 H0IOASP0 contains 323 orderbook frames across 18 option contracts. Same-strike CALL/PUT snapshot matches: 5 only.
- The H0IOASP0 HHMMSS field is a candidate, not certified event time. The pair diagnostic uses receive time only; one pair has a 5.276256-second receive gap.
- The source path is KIS VTS and market-environment provenance is not certified as live exchange data. No official same-date Option Master, strategy signal lineage, continuous depth, or broker execution identity is available.
- Verdict: `BLOCKED_DATA_INSUFFICIENT` for REAL_PRESERVED strategy signal/replay. This does not block synthetic validation.

### SYNTHETIC

- S6 bounded natural-signal replay reused from No.1954 / No.1997: 59,475 events, 4 signals, 4 fills, final flat. It is validation-only synthetic evidence.
- S9 bounded branches reused from No.1997: 23,332 preserved index observations; each synthetic overlay branch has 46,668 events and 4 fills; both branches end flat. Option contract/price, previous close/next open, expiry and multiplier assumptions remain synthetic or unverified.
- The formal minimum is 30 completed round trips per strategy before publishing a PnL distribution. Current records do not establish 30 completed round trips for either strategy. Verdict for PnL distribution: `PSB_UNVERIFIED(표본 부족/완료 round-trip 수 미확정)`.
- Signal/runtime path verdict: `VALIDATION_ONLY_PASS(scope=S6/S9-bounded-synthetic-natural-signal-path)`; this is not real-market signal accuracy or profitability proof.

## Stage 3 — cost and risk

### REAL_PRESERVED

- Actual account fees, tax, margin, slippage-to-fill, broker ACK/fill latency and queue position are not evidenced. Observed snapshot ask-to-bid spread is 1.55–2.60 option points (median 2.40) across five candidate pairs; no multiplier or KRW conversion applied.
- Verdict: `PSB_UNVERIFIED` for actual account cost/risk and `BLOCKED_DATA_INSUFFICIENT` for REAL_PRESERVED net-PnL/risk conclusions.

### SYNTHETIC

- No.2001 strategy-specific reserves retained: S6 607,266 KRW; S9 1,040,500 KRW. These are validation-only synthetic pair reserves, not account risk settings.
- No.2001 stricter synthetic policy produced 0 pair capacity for both strategies. No.2002's separate alternative capacity envelope is a sensitivity experiment and must not be merged with No.2001 or treated as user-approved operating policy.
- No.2002 12 market-regime stress scenarios retained; S6/S9 focused risk/cost regressions re-run in this checkout.
- Verdict: `VALIDATION_ONLY_PASS(scope=S6/S9-synthetic-risk-and-cost-boundaries)`. Actual fees/tax/margin remain `PSB_UNVERIFIED`.

## Stage 4 — virtual account integration

### REAL_PRESERVED

- No account-specific order/fill identity, official margin, or complete real depth is available. Actual account integration verdict: `BLOCKED_DATA_INSUFFICIENT`.

### SYNTHETIC

- Reuse A14 S1–S9 sequential shared-ledger result: S4 disabled/skipped; 8 validation strategies active; peak reserve 3,997,766 / 5,000,000 KRW; gross 330,000 KRW; costs 15,750 KRW; net 314,250 KRW; max drawdown 303,000 KRW; 42 execution IDs; no remaining positions.
- This is a deterministic synthetic shared ledger. It is not full Production Virtual Runtime natural-signal composition or real account proof.
- Verdict: `VALIDATION_ONLY_PASS(scope=S1-S9-sequential-synthetic-shared-ledger; S4-disabled-skipped)`; full Production Virtual Runtime natural-signal integration remains `PLUMBING_ONLY`.

## Focused regression

- S6/S9 strategy risk/cost, market-regime, fee/multiplier, durable-state, callback/retry, A14 portfolio and preserved-orderbook diagnostic tests: **121 passed / 0 failed / 0 skipped**.
- No reproducible production strategy/runtime source defect found. No production strategy/runtime source changed.
- New read-only diagnostic runner and its 4 regression cases are included in the 121-pass focused set.

## S6/S9 final table

| Strategy | REAL Stage 2 | SYNTHETIC Stage 2 | REAL Stage 3 | SYNTHETIC Stage 3 | REAL Stage 4 | SYNTHETIC Stage 4 | Overall |
|---|---|---|---|---|---|---|---|
| S6 | BLOCKED_DATA_INSUFFICIENT | VALIDATION_ONLY_PASS (bounded replay); PnL PSB_UNVERIFIED | BLOCKED_DATA_INSUFFICIENT | VALIDATION_ONLY_PASS (risk/cost boundary) | BLOCKED_DATA_INSUFFICIENT | VALIDATION_ONLY_PASS (shared ledger scope) | NOT_READY_FOR_LIVE |
| S9 | BLOCKED_DATA_INSUFFICIENT | VALIDATION_ONLY_PASS (bounded branches); PnL PSB_UNVERIFIED | BLOCKED_DATA_INSUFFICIENT | VALIDATION_ONLY_PASS (risk/cost boundary) | BLOCKED_DATA_INSUFFICIENT | VALIDATION_ONLY_PASS (shared ledger scope) | NOT_READY_FOR_LIVE |

## Next strategy order

Continue Stage 2–4 synthetic validation and reuse verified evidence in this fixed order: S1, S3, S7, S8; then S2 U17. S5 D2–D8 and S4 activation remain pending separate user decisions. Do not infer user decisions from assumed synthetic fixtures.

> 실제 체결 품질, 계좌별 한도, 모의투자 동작은 실계좌·인증 없이는 입증되지 않았다. 과거 데이터 재생 결과는 미래 성과를 보장하지 않는다. 실투자 준비 판정: NOT_READY_FOR_LIVE.

## Final regression and validation-runner source fix (2026-12-07)

- Full pytest: **2,130 passed / 0 failed / 0 errors / 0 skipped** (241.37s), executed once after stopping overlapping pytest processes.
- Initial parallel pytest attempt produced SQLite file-lock setup errors and one non-reproducible S9 concurrency failure. After terminating the overlapping pytest processes, the S9 concurrency test passed alone (1/1), U19 reconciler tests passed (62/62), and X2 admission tests passed (3/3).
- The full suite also exposed literal trailing `\\n` syntax defects in the existing A14 S3 and S5 validation runners. Reproduced by pytest import/compile, fixed both runner source files, and reran their existing tests: **9 passed**. This was a validation-runner syntax defect, not a strategy/runtime source defect.
- `py -3.14 -m compileall -q core application verification`: PASS.
- `git diff --check`: PASS.
- No production strategy/runtime source changed. Root checkout remains at `d21f6ab3450b58f03627feee05455cef1afd1cf6`, status count 211; preserved without modification.


## Governing correction ? latest No.2015/2016 (2026-12-07)

- The historical matrix above predates the user's No.2015 decision. S4 is now enabled only in `ISOLATED_SYNTHETIC_VALIDATION`; account/capital gates remain null/closed and shared/default runtime remains excluded. S5 D2-D8 are now user-approved for SYNTHETIC validation only under `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json`.
- These decisions supersede earlier S4 `DISABLED` and S5 `BLOCKED_USER_DECISION` text in this report. They do not resolve REAL_PRESERVED data sufficiency, actual fills, queue depth, account costs/margin, or Stage 5/7 approvals.
- See `reports/synth/A14_FINAL_REMAINING_LIMITATIONS_AND_STAGE5_DRAFT_20261207.md` for the authoritative current S1-S9 matrix and Stage 5 DRAFT.
