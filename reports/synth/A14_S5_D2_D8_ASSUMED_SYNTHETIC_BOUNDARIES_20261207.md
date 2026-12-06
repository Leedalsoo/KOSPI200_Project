# A14 S5 D2-D8 Assumed Synthetic Boundary Validation (2026-12-07)

- Verdict: `VALIDATION_ONLY_PASS(scope=S5-D2-D8-assumed-synthetic-boundary-and-cost-harness)`
- Existing S5 manifest regression: **32 passed**; new D2-D8 boundary/cost tests: **5 passed**.
- Existing 155-row SYNTHETIC daily-boundary fixture verified by manifest SHA-256; fixture provenance/runtime-ineligible checks passed.
- Cases: D2 gap direction 9; D3 pre-advance hedge 4; D4/D7 premium PnL and cost sensitivity 108; D5 whipsaw/idempotency 3; D6 session boundary 7; D7 quote freshness/spread 5; D8 restart reconciliation 1.
- D4/D7 net-positive / net-negative cases: **54 / 53** (one breakeven).
- D2-D8 are temporary `ASSUMED_SYNTHETIC` parameters only, not user decisions or production policy. D1 structural decision reused as previously recorded.
- Production S5 entry gate remains `False`; no order routing or operational configuration change.
- No KIS/REAL_VTS/Live/API/order path.

This validates the selected boundary model under explicit assumptions; it does not resolve actual KIS option identity, fees, fillability, or the user's pending D2-D8 decisions.
