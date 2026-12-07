SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A12 G-7 — Independent Review Package (2026-12-06 KST)

## Review status
`PACKAGE_PREPARED / REVIEW_NOT_PERFORMED / NOT_READY_FOR_LIVE`.

Prepared for a human third party or separate context-isolated AI session. This ChatGPT session's own adversarial review is not independent review. No reviewer has been appointed and no independent result is claimed.

## Scope

- Candidate scope: S6 first, then S9 as a validation-only candidate; one strategy and one contract per leg in synthetic validation.
- S9: `track9_event_overnight_insurance`; manifest-bound synthetic adapter only; sequential runtime default `s9_validation_enabled=False`.
- Outside current candidate set: S1/S2/S5/S7/S8/S3/S4. S5 D1=A; D2-D8 unset.
- Account capital and account risk: null/fail-closed; 0 new pairs.
- G-1 fixed matrix: X2 latch, risk-state store, S6 freshness/source atomicity, restart consistency, force-close gating, sequential S6→S9, admission lock/writer lease.
- No Phase B, KIS/REAL_VTS/Live, real account, order API, credentials, collector, scheduler or operational config change is in scope.

## Reproduction commands

Run only in the isolated A12 worktree and with no concurrent pytest process:

```powershell
py -3.14 -m pytest -q --tb=short
py -3.14 -m compileall -q core application
git diff --check
```

Recorded full-suite result: **2,107 passed / 0 failed / 0 skipped** (250.02s). An earlier attempt encountered SQLite file-lock interference during test cleanup; the single-process rerun is authoritative.

Representative test files:

- X2: `tests/application/composition/test_validation_only_runtime_auto_stop_switch.py`; `test_validation_only_s2_x2_latch_persistence.py`.
- Risk state: `tests/environments/high_speed/test_validation_only_dynamic_risk_engine.py`; `test_a11_dynamic_risk_gate.py`.
- Freshness: `test_s1_s9_freshness_admission_coverage.py`; `test_freshness_restart_recovery.py`.
- Restart/force close: `test_track6_validation_outbox_bridge.py`; `tests/core/test_track6_order_lifecycle.py`; `test_track6_per_leg_trailing.py`.
- Sequential/lock/lease: `test_a11_sequential_strategy_runtime.py`; `test_a11_strategy_runtime_admission_lock.py`; `test_s9_validation_durable_state_store.py`.

## Synthetic assumptions

Read `docs/A12_G5_SYNTHETIC_ASSUMPTION_AUDIT_20261206.md`. Critical assumptions: S9 synthetic multiplier 100,000; S9 zero fee; Track2 1,000 KRW/leg and one-tick slippage; generic virtual latency 50 ms; source-specific IV unit conventions; synthetic open/previous-close; weekday-only calendars; deterministic late-fill injection. All are `PLUMBING_ONLY`.

## Unverified evidence

- Actual Option Master identity, multiplier, tradability, strike chain and expiry rows.
- Exact KIS REST/WS schema, timestamp semantics, IV units, response scale and source/receipt alignment.
- Official 2026 holiday rows and authoritative underlying open/close feed.
- Actual fees, taxes, margin, slippage and account risk values.
- Provider ACK/amend/cancel/partial-fill/late-fill/terminal-close and position reconciliation.
- Physical independence of X2 anchor, multi-host behavior and power-loss survival.
- Human/third-party independent review and legal/tax review.

## Defect and limitation ledger

| Severity | Item | Disposition |
|---|---|---|
| High | No reproducible High code defect in authoritative single-process G-0 run | none open from G-0/G-1 |
| Medium | Earlier pytest attempt hit SQLite journal file-lock interference | environment/test-process interference recorded; serial rerun 2,107/0/0 |
| Medium | X2 DB/sidecar/anchor not proven physically independent or off-host | Zone R R-6 preparation; no config changed |
| Medium | Actual provider/account/API/cost facts remain unverified | Zone R prerequisites; no real access |
| Low | Historical A11 closeout contains prior proposed risk values and prior S9 status | retained as historical and marked `SUPERSEDED`; current baseline controls |

## Reviewer questions

1. Does the fixed matrix demonstrate the stated fail-closed behavior at the synthetic runtime boundary?
2. Are synthetic assumptions prevented from entering production defaults or account risk values?
3. Is S9 validation-only approval separated from spec v0.3 runtime approval and Phase B authorization?
4. Are unresolved real-data facts explicitly `PSB_UNVERIFIED`?
5. Are Root, backups, credentials, operational settings and protected branches preserved?
6. Are Zone R steps gated by separate written approvals, with no implicit order permission?

## Reviewer deliverables

Return a dated report containing scope, exact commit reviewed, reproduction commands/results, findings by High/Medium/Low, evidence references and explicit Go/No-Go. Review of this package does not authorize Phase B or orders.