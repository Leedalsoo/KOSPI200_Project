# A14 S1/S2/S7/S8 Synthetic Execution Cost / Slippage Sensitivity (2026-12-07)

- Verdict: `VALIDATION_ONLY_PASS(scope=S1-S2-S7-S8-synthetic-execution-cost-envelope)`
- Existing manifest regression: S1 **81**, S2 **437**, S7 **99**, S8 **93** passed (710 total). One initial S2 X2 concurrent-anchor test run failed transiently; isolated rerun passed 3/3 and the full affected batch rerun passed 57/57. Three separate 8-process diagnostic rounds passed; no reproducible source defect was established.
- New cost-envelope regression: **3 passed**; 27 fee/slippage/spread combinations per strategy.

| Strategy | Synthetic legs/group | Round-trip fills | Cost range |
|---|---:|---:|---:|
| S1 | 3 | 6 | 0–15,000 KRW |
| S2 | 4 | 8 | 0–20,000 KRW |
| S7 | 2 | 4 | 0–10,000 KRW |
| S8 | 2 | 4 | 0–10,000 KRW |

- Fee tiers: 0 / 125 / 1,000 KRW per fill; slippage tiers: 0 / 125 / 1,000 KRW per fill; spread-cost tiers: 0 / 125 / 500 KRW per fill.
- This is an execution-cost and break-even envelope only; it does not invent gross PnL or assert a natural signal replay.
- S2 U17 remains unresolved: synthetic cost tests do not resolve official IV basis, identity, lookback or threshold.
- All data/profiles remain SYNTHETIC and runtime-ineligible. No KIS/REAL_VTS/Live/API/order path or operational config mutation.
