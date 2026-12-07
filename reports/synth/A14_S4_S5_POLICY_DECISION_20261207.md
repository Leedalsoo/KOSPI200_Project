SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 S4 / S5 Quant Policy Decision (2026-12-07)

## Decision

The user authorized: (1) release S4 from disabled status for isolated synthetic validation, and (2) adopt conservative quant-style baseline values for S5 D2-D8.

This is a validation-policy decision, not permission for shared production runtime, REAL_VTS, live account, or order submission. S4 is `enabled=true` only inside `ISOLATED_SYNTHETIC_VALIDATION`; shared/default runtime and production remain disabled. The previous S4 disabled setting in operational configuration is not changed.

## S5 D2-D8 baseline

| ID | Applied baseline | Fail-closed behavior |
|---|---|---|
| D2 | Absolute opening gap >= 1.0 KOSPI200 points; inclusive boundary; authoritative previous close and official open | Missing/unverified anchor blocks entry |
| D3 | 0.5-point adverse reversal confirmed by 2 consecutive observations; hedge one opposite option only before 1.0-point advance | Missing/stale observation blocks hedge decision |
| D4 | Option premium stop -25%; take-profit +50%; trailing activates after +30% profit and exits on 20% retracement from peak | Use executable option premium; no underlying proxy or midpoint fill |
| D5 | Daily whipsaw limit 2; deduplicate event IDs; no re-entry in same gap episode | At limit, disable new entries for remainder of session |
| D6 | 30-minute opening observation window; 30-minute intraday window; close all at official session end; no overnight carry | Use authoritative KRX KST calendar; uncertain close => reconciliation required |
| D7 | Quote age <= 2 seconds; spread <= 10% of mid; top-of-book quantity must cover order quantity | Stale/missing/crossed/insufficient-depth quote blocks; BUY at ask, SELL at bid; midpoint fills prohibited |
| D8 | Reconcile orders, fills and positions after restart; no blind retry; no entry before reconciliation | Mismatch => `RECONCILIATION_REQUIRED`, no new orders |

## Scope and limitations

- These are selected conservative initial values for validation, not universal industry standards and not proven optimal parameters. They must be tested on separated synthetic train/holdout paths and adverse cost scenarios; do not retune against the holdout results.
- D4 percentage stops and targets are premium-based. Fees, slippage and spread remain separate costs; actual broker fee and fill behavior are not asserted.
- Account capital and KRW risk limits remain `null` / fail-closed. No new pair is authorized.
- S4 remains isolated synthetic only because authoritative owned option lots, option identity, Greeks units, hedge contract identity, and actual fill/depth evidence are not yet certified.
- `REAL_PRESERVED` and `SYNTHETIC` remain separate. This policy does not clear S2 U17, actual broker execution/fill proof, or A14 live-readiness blockers.
- No KIS API, REAL_VTS, live account, live order, new data collection, scheduler or operational configuration was touched.

## Artifact

Machine-readable policy: `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json`.

## Follow-up execution alignment

- The S5 D2-D8 runner now loads the approved JSON policy directly instead of its superseded temporary assumptions. D4 uses premium-percent boundaries and D7 uses spread-to-mid percentage, BUY ask / SELL bid, and no midpoint fill.
- S4 isolated strategy instance is enabled only with `capital_gate_min=None` and `risk_limits_available=False`; this preserves fail-closed entry and does not activate shared/default runtime.
- Follow-up focused Stage 2-4 regression and the full repository regression are recorded in the subsequent execution report.
