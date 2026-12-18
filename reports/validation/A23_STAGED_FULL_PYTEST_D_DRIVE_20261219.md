# A23 D-drive staged full pytest ? final pass (2026-12-19)

## Verdict

**2,247 passed / 0 failed / 0 errors / 0 skipped ? exit code 0.**

- Branch: Project200
- Tested Git HEAD: d1c530aa1c9bfe706d76d34178473663af4b7532
- Clean D-drive clone plus SHA-verified working-tree overlay.
- 252 serial per-test-file pytest stages; 300-second timeout per stage.
- 252/252 stages completed; 0 timeouts; node-id collection/partition count matched (2,247/2,247).
- No concurrent pytest workers were used.

## D-drive execution and preservation

- Working checkout: D:\A23\repo
- Pytest temporary/basetemp and test cache: D:\A23\Temp
- Logs, JUnit, progress and result evidence: D:\A23\evidence\A23_staged_final_20261219_v2
- Original C: working folder and caches were not modified. C: was used only as the read-only preserved-fixture source and for the already-installed Python runtime; all pytest working-tree, temporary, cache and evidence writes were directed to D:.
- Preserved fixtures: 103/103 copied; absent 0; SHA mismatch 0.
- External Q25_A8_R10 sibling fixtures: 7/7 SHA-verified.

## Exact tested source overlay

- Base HEAD: d1c530aa1c9bfe706d76d34178473663af4b7532
- Working-tree overlay: 118 files; SHA-256 3dbac1064270c297afff10516291e140e9ef7a07c527cbced19baa18c42e9c3b
- Code overlay: 64 files; SHA-256 c9e423a85a0eacd1ec557d74cfec977e020bceeeee6ab4230d5ee2e48d951445
- The registry and report preserve the tested HEAD and overlay hashes separately. Subsequent documentation/registry-only updates do not alter this test evidence.

## Implemented and regression-verified behavior

- A shared order-quantity guard enforces a maximum of one contract per individual broker order across the order-routing, risk, virtual and Live adapter/transport boundaries.
- Logical parent orders and aggregate position quantities are retained; multi-contract intents are represented as one-contract child orders rather than truncated to one contract.
- Parent/child order identity, cumulative fills, fees, partial fills, cancel/retry reconciliation and restart projection are covered by focused regression tests.
- Shared runtime margin admission uses the selected global cap of 0.50; strategy-local thresholds cannot override the global cap.
- Track4 aggregate close planning and Track5 retired-policy compatibility remain aligned with the one-contract-per-order rule.
- The final run includes the previously failing FRESH31, shared-runtime/margin, R4 multi-leg, S5 close-plan, USER_PARAMETERS/register, S6 sensitivity and S4 pending-close cases; all now pass.

## Evidence

- Full evidence bundle: reports/evidence/A23/staged_full_pytest_final_20261219.zip
- Bundle SHA-256: b8affc671cdbb096f1a31594a3ee60d2ed8865423c1f2ef5cd1784813578f4df
- result.json SHA-256: 2a9df9954036896dfdabaa6e14154db52d77fb26da88ece9d8c095d5e9d14643
- stage_results.json SHA-256: 1444c7bcd5ddf90442898627fccb13218b69f1b11c8b10647ebcb7d2f84ea701
- junit.xml SHA-256: 4a9606d1fd252fe281790aa1d2f1d3d2ed4426016370a17974ee65da56942eb1
- stage_progress.json SHA-256: c5521f8ddf2f7bbf1bd9bfcd65179326096c98fdf80036e5c39686b4211aee02
- JUnit totals: 2,247 tests; 2,247 passed; 0 failures; 0 errors; 0 skipped.

## Safety and remaining readiness boundary

This is synthetic/virtual regression evidence. It does not establish official KIS/KRX contract tradability, live quotes, broker fills, account-specific fees/margin, profitability or operational risk limits. No KIS/KRX API, authentication/token/.env, REAL_VTS, live account, live order, scheduler or new data collection was used. Account capital and loss limits remain null/fail-closed. Independent review has not been performed.

**Overall readiness remains NOT_READY_FOR_LIVE.** A green full pytest suite confirms code/test consistency only; it does not authorize Live execution or change the separate Stage 5/Stage 7 approval gates.
