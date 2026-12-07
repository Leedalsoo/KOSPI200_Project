SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 S4 Isolated Greeks / Hedge PnL Validation (2026-12-07)

- Verdict: `VALIDATION_ONLY_PASS(scope=S4-disabled-isolated-Greeks-hedge-PnL-sensitivity)`
- Existing S4 manifest regression: **193 passed**; new synthetic Greeks/hedge sensitivity tests: **3 passed**.
- Additional scenarios: underlying up/down/flat; delta/gamma/theta/vega attribution; linked Mini-futures hedge MTM; fee/slippage/spread 27 combinations.
- PnL attribution residual reconciles to zero for the defined synthetic cases; execution costs are charged once per fill.
- S4 `Track4GammaScalping()` remains `enabled=False`; capital gate unset; risk limits unavailable. No shared portfolio entry or operational activation.
- Greek units, option marks, Mini multiplier, quantities and all stress prices are fixture assumptions. H0IOCNT0 raw Greek scale and KIS option identity are not certified.
- No KIS/REAL_VTS/Live/API/order path or operational config mutation.

This is an isolated calculation/hedge validation, not a natural-signal full replay or live PnL proof.
