# A14 S3 Synthetic PnL / Cost Sensitivity (2026-12-07)

- Verdict: `VALIDATION_ONLY_PASS(scope=S3-synthetic-basis-PnL-cost-borrow-spread-sensitivity-harness)`
- Scenarios: **486** (2 directions × 3 fee × 3 slippage × 3 spread × 3 borrow × 3 tracking-error tiers)
- Gross PnL range: **-5918.41373002460000000 ~ 264331.58626997540000000 KRW**
- Net PnL range: **-16037.82012271866392694063927 ~ 264331.58626997540000000 KRW**
- Positive / negative / zero net cases: **324 / 162 / 0**
- Profile SHA-256: `95aad13a19d7e961b0cd0bcbc06f65cc52c4035c6cf231b69918c193ee57d939`
- JSON evidence: `reports\synth\A14_S3_SYNTHETIC_PNL_COST_SENSITIVITY_20261207.json`

All outputs are SYNTHETIC validation-only. The 20 observed basis anchors are preserved source-derived inputs; the shock, cash-basket path and every fee/slippage/spread/borrow/tracking assumption are synthetic. This is not full historical replay, not broker fill proof, and not production Runtime evidence. No KIS/REAL_VTS/Live/API/order path was invoked.
