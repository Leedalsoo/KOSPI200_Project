## 2026-11-30 No.1928 - S2 U17 ATM IV aggregation and CALL/PUT synchronization

- Reconciled No.1927/1926/1925, No.1492, current S2 delta and the controlling No.1884/1885 decisions. No.1492 lower-strike ATM tie-break remains unchanged. H0IOCNT0 numeric scale, normalization, annualization and official CALL/PUT synchronization tolerance remain OPEN.
- Test-first reproduced two gaps: Track2 exposed separate CALL/PUT IV but had no `options.atm_iv` metric; VirtualRuntime checked each leg's age independently but did not compare the two observation timestamps.
- Added Track2 ATM IV as the arithmetic mean of the same-expiry/same-strike CALL and PUT IV pair. The source-native numbers are preserved unchanged and the unit remains `source-native-unverified`; no `/100`, `*100`, or annualization conversion is inferred.
- Added optional `track2_option_iv_max_pair_skew_seconds` through VirtualRuntimeDataProvider and StandardRuntimeInputProvider. KIS/non-synthetic pairs remain unavailable unless an explicit synchronization limit is configured. Explicit validation-only synthetic pairs may use exact same-tick (zero-skew) alignment; this is a test harness boundary, not a Production tolerance. Configured synthetic boundaries verify accepted and rejected skew cases.
- Added regressions for ATM mean, analytics provider exposure, missing synchronization policy, pair skew boundary, and existing identity/freshness behavior.
- Validation: focused IV/analytics 22 passed; full `py -m pytest tests -k "track2 or s2"` **434 passed, 0 skipped, 1334 deselected**; `tests/validation_only` **159 passed**; compileall, scoped Ruff F401/F821/F841, and `git diff --check` PASS. Four previously skipped U18/U19 E2E tests passed after temporary hash-verified fixture recovery.
- Isolated checkout lacked 8 No.1534 replay inputs; Root was also checked and did not contain them. Preserved Q25_A8_R10 candidate hashes were verified before temporary copy: runtime manifest `7657C90F13A81A7F98A8CCD075A259C8EC9795477A2A0541366094CD87E0360F`, 20261012 `C360B12E4C55551542490E73693CA59D42C3EB3135496D310CEE7EE9FEAD62B5`, 20261013 `331C01E819E9DDD4D0C39E98BF0C9D43B9A82E575743C0C34B74E8178F494CF5`; sidecar manifest `13580E010C34C74A1787BFFB6B6B72ADEBDC4964F848937C0894BFA0FD4918B7`, quotes `466C796C536D48A91FD548E6C61C597DA4BDE558BD56A079CC8956A9F882786E`, candidate inputs `D2D96B35D0402C1BDF8A6B07E771E9BDC593772985610DC68D3FD74F615B5A32`, rebound manifest `B22628009C5ED2A06B5FA5CC4FDF28D29E7609B98997ADD96A2894F0BE898546`, rebound quotes `03DECB8449543FDF9027DDF5EE2013B78307386F192365B1F662C10C7208C4DC`. All temporary copies were removed; R10 originals unchanged.
- S2 remains `PSB_UNVERIFIED`. This validates synthetic aggregation and configured pair-skew behavior only; it does not select a KIS production tolerance, IV scale/basis, annualization, volatility window/threshold, or authorize new entries. No.1884 retained; No.1885 OPEN / UNAPPROVED; S4 DRAFT / UNVERIFIED / UNAPPROVED / DISABLED; T4 X3 continues; T5 not started.
- No KIS Live/account API, broker actions, collector/service/scheduler, new collection, or Raw/Canonical/accepted-source/manifest original mutation.

## 2026-11-30 No.1927 - S2 U17 IV numeric-unit provenance reconciliation

- Reconciled No.1926/1925, No.1924/1923/1922, No.779 historical unit decision, A8 roadmap/SSOT/Current Baseline, S2 delta v0.6, No.1492 and controlling No.1884/1885.
- Historical No.779 promoted options.call_iv / options.put_iv as iv-points using a KIS VTS REST observation and the then-current Track7/8 contract. The newer No.1925 explicitly re-opened the numeric scale/normalization, annualization basis and averaging semantics for H0IOCNT0 hts_ints_vltl; No.1926 kept those items OPEN. For the current H0IOCNT0 Runtime chain, the newer OPEN decision supersedes the older iv-points assumption until connected-account evidence confirms equivalence.
- Test-first reproduced inconsistent unit metadata for the same options.call_iv / options.put_iv metric: Common Analytics and Track7/8 fallback declared iv-points, while Track2 fallback declared decimal. The synthetic 34.0221 / 31.8457 pair exposed the disagreement across four test paths.
- Updated core/analytics/common.py, core/analytics/track2.py, core/analytics/track7.py, and core/analytics/track8.py: all IV metrics, including Track7 skew and Track8 ATM IV, now report source-native-unverified. Raw numeric values are passed through unchanged; no /100, *100, annualization or other scale conversion is applied. Track2 active/base volatility units remain decimal.
- Added tests/unit/analytics/test_option_iv_source_native_unit.py; five regressions verify common and S2/S7/S8 fallback metric-unit consistency, exact raw-value pass-through, and unchanged Track2 active/base volatility units.
- New IV unit tests: 5 passed. S2/S7/S8/analytics selected regression: 422 passed, 0 skipped, 1342 deselected. tests/validation_only: 159 passed. Compileall, scoped Ruff F401/F821/F841, git diff --check: PASS.
- First broad test attempt had two fixture-only failures because P5 trend-up and S7 weekly manifests were absent from the isolated worktree. Compared Root and preserved Q25_A8_R10: S7 weekly manifest SHA-256 FFBCF16C55D1CF75840FFC7CF0C5C536782655D5CD5436B888E97C02E643EFAA matched Root and candidate; P5 trend-up manifest SHA-256 47D6746BFD7ABFEA9D52016434CA06F097CA117E6724F96C522B58EB8E5590F5 matched preserved candidate. Temporary candidate directories were copied for the rerun and removed afterward. Final selected run passed; no Root/candidate originals changed.
- This establishes metadata consistency and preserves raw values only. It does NOT establish KIS H0IOCNT0 numeric scale, percentage vs decimal normalization, annualization, hts_ints_vltl vs avrg_vltl semantics, ATM aggregation, or CALL/PUT synchronization tolerance. Synthetic values are test fixtures, not KIS unit evidence.
- S2 remains PSB_UNVERIFIED; S7/S8 Production acceptance is not implied. No.1492 lower-strike ATM tie-break remains unchanged. No.1884 pending-aware group-scoped reservation release remains controlling; No.1885 OPEN / UNAPPROVED. S4 DRAFT / UNVERIFIED / UNAPPROVED / DISABLED. T4 X3 continues; T5 not started.
- No KIS Live/account API, broker order/cancel/liquidation, collector/service/scheduler, new collection, or Raw/Canonical/accepted-source/manifest original mutation. No reset/clean/stash.
## 2026-11-30 No.1926 - S2 U17 opposite-leg Option Master IV identity

- Reconciled latest No.1925 runtime symbol-identity and freshness results, No.1924 event-time fix, No.1923 exact-expiry identity, A8 roadmap/SSOT/Current Baseline, S2 delta v0.6, No.1492 tie-break, and controlling No.1884/1885 before selecting this follow-up.
- Test-first reproduced a real Runtime defect: the current CALL IV observation could match the runtime tick while the paired PUT IV observation had an unrelated symbol. With the Option Master identifying PUT350 for the exact expiry/type/strike, Runtime still exposed the unrelated PUT IV and treated the pair as available.
- Fixed application/composition/virtual_runtime_data_provider.py: for non-synthetic KIS IV observations, resolve the opposite leg through OptionMaster.find_contract_identity(expiry, opposite_type, strike), then require exact symbol, expiry, option_type and strike equality with the IV observation. Missing Option Master now suppresses the pair with OPTION_IV_OPTION_MASTER_UNAVAILABLE; missing or mismatched master identity suppresses it with OPTION_IV_IDENTITY_MISMATCH. Validation-only synthetic observations retain their explicit SYNTHETIC provenance path and are not promoted to KIS identity.
- Added regressions for opposite-leg symbol mismatch, matching master identity, and absent Option Master. Existing current-leg symbol mismatch regression retained. Updated KIS freshness test fixture to inject a matching Option Master; synthetic replay provenance remains independently tested.
- Focused IV tests: 13 passed. Full S2/Track2 selected suite: 428 passed, 0 skipped, 1331 deselected. The eight required accepted Runtime v2 / S2 sidecar files were rechecked against pinned SHA-256 values in preserved Q25_A8_R10, temporarily copied into the isolated worktree, and removed after testing. U18/U19 E2E batch: 4 passed. tests/validation_only: 159 passed. Compileall, scoped Ruff F401/F821/F841, git diff --check: PASS.
- This closes the paired opposite-leg Option Master symbol lineage check only. It does not approve IV numeric scale/unit/annualization, ATM aggregation, CALL/PUT synchronization tolerance, Production freshness max-age, volatility basis/lookback/threshold, 0.85 WIDE/NARROW trigger, full listed strike grid/tick rounding, monthly holiday tradability or KIS Live/account identity. No.1492 lower-strike ATM tie-break remains unchanged.
- S2 remains PSB_UNVERIFIED; synthetic validation is not Production or KIS authority. No.1884 pending-aware group-scoped reservation release remains controlling. No.1885 OPEN / UNAPPROVED. S4 remains DRAFT / UNVERIFIED / UNAPPROVED / DISABLED. T4 X3 continues; T5 not started.
- No Live/account API, broker order/cancel/liquidation, collector/service/scheduler, new data collection, or Raw/Canonical/accepted-source/manifest original mutation. No reset/clean/stash.
## 2026-11-30 No.1925 - S2 U17 option-IV runtime symbol identity

- Test-first reproduced a runtime identity defect: VirtualRuntimeDataProvider matched the current option-IV observation only by expiry / option_type / strike / source / time. A CALL350 runtime tick could therefore consume a KIS IV observation whose actual symbol was OTHER_CALL350 while all other identity fields matched.
- Fixed application/composition/virtual_runtime_data_provider.py: the current-leg IV observation must now match at least one non-empty runtime instrument identifier (tick.symbol, tick.instrument_id, or tick.source_instrument_code). An empty identifier or mismatch returns OPTION_IV_IDENTITY_MISMATCH and exposes neither side of the CALL/PUT pair. Opposite-side observation retains expiry/type/strike/source/time validation; authoritative counterpart-symbol lookup remains a follow-up boundary.
- Added tests/application/test_track2_option_iv_symbol_identity.py. The regression failed before the fix (incorrectly exposed Decimal('24.5')) and passes after the fix.
- Focused IV suite: 10 passed. Full S2/Track2 selected suite: 425 passed, 0 skipped, 1331 deselected after 8 required inputs were SHA-256 verified against preserved Q25_A8_R10 and temporarily copied into the isolated worktree; all 8 temporary copies removed. tests/validation_only: 159 passed. Compileall, scoped Ruff F401/F821/F841, git diff --check: PASS.
- No.1924 stale-IV event-time fix remains. This task validates current-leg symbol lineage only; it does not approve IV units/basis, ATM aggregation, call/put synchronized timestamp tolerance, freshness window, volatility lookback/threshold, 0.85 WIDE/NARROW trigger, full listed strike grid/tick rounding, holiday tradability, or KIS Live/account identity.
- S2 remains PSB_UNVERIFIED; new-entry Production readiness is not approved. No.1884 pending-aware group-scoped reservation release remains controlling; No.1885 OPEN / UNAPPROVED. S4 remains DRAFT / UNVERIFIED / UNAPPROVED / DISABLED. T4 X3 continues; T5 not started.
- No KIS Live/account API, broker order/cancel/liquidation, collector/service/scheduler, new data collection, or Raw/Canonical/accepted-source/manifest original mutation. No reset/clean/stash.
## 2026-11-30 No.1925 - S2 U17 IV observation freshness and synthetic replay boundary

- Reconciled No.1924, No.1923, No.1922, A8 roadmap/SSOT/Current Baseline, S2 delta v0.6, No.1492 and controlling No.1884/1885 before selecting the next U17 slice. No.1492 lower-strike ATM tie-break remains unchanged; IV basis/units, ATM aggregation, lookback window and 0.85 WIDE/NARROW operating threshold remain unapproved.
- Test-first reproduced two Runtime defects: prior-session H0IOCNT0 CALL/PUT IV values were returned as available/fresh on a new session, and a future-dated IV observation could be used before its event time. Both regressions failed before the fix.
- Fixed application/composition/virtual_runtime_data_provider.py and contracts/track2_option_iv_source.py: the source contract now exposes timestamped get_observation(); Runtime validates KIS H0IOCNT0 source (or explicitly validation-only synthetic provenance), expiry/type/strike identity, KST session date, no future lookahead, and a configured maximum age. If the age window is not explicitly configured, IV values are not surfaced to strategy analytics and status is OPTION_IV_FRESHNESS_WINDOW_UNAPPROVED. Prior-session, future, identity-mismatch, and stale observations remain unavailable.
- Production/live path leaves track2_option_iv_max_age_seconds=None until an approved freshness policy exists. Only the explicitly validation-only synthetic path supplies a zero-second window: SyntheticRuntimeSources stamps both CALL/PUT observations at the exact current replay tick and carries SYNTHETIC: provenance; it is not Production eligible. No operational freshness threshold was inferred from the synthetic fixture.
- Added seven runtime regressions covering prior-session carryover, future lookahead, unapproved window, within-window pair, stale pair, zero-second exact-tick behavior, and synthetic source provenance. Synthetic source test verifies timestamp and non-Production provenance.
- KIS public sample confirms H0IOCNT0 includes hts_ints_vltl (HTS implied-volatility field) and a separate avrg_vltl field; sample documentation identifies this stream as Live-account-only. It does not establish IV numeric scale/normalization, annualization basis, or averaging policy. Those remain OPEN pending official connected-account evidence. Reference: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions_ws.py
- S2/Track2 selected regression: 424 passed, 0 skipped, 1331 deselected. tests/validation_only: 159 passed. Focused IV/source/Track4/synthetic source batch: 28 passed. Compileall, scoped Ruff F401/F821/F841, git diff --check: PASS.
- Eight missing accepted Runtime v2/S2 sidecar inputs were compared with preserved Q25_A8_R10; all 8 SHA-256 matched pinned prior evidence. Temporary copies were used only in the isolated worktree and removed. Root/candidate originals unchanged.
- IV freshness boundary: PASS for exact session/as-of/age handling; IV scale/basis, CALL/PUT ATM aggregation, max-age policy, volatility lookback/threshold, full listed strike grid/tick rounding, monthly holiday tradability and KIS identity remain OPEN. S2 remains PSB_UNVERIFIED; no Production acceptance.
- No.1884 pending-aware group-scoped reservation release remains controlling; No.1885 remains OPEN / UNAPPROVED; S4 remains DRAFT / UNVERIFIED / UNAPPROVED / DISABLED. T4 X3 continues; T5 not started.
- No KIS Live/account API, broker order/cancel/liquidation, collector/service/scheduler, new collection, or Raw/Canonical/accepted-source/manifest original mutation. No reset/clean/stash.

- Notion: https://app.notion.com/p/4285f4f6eaa181dda4e0c6f7301fc3d6

## 2026-11-30 No.1924 - S2 U17 option-IV event-time integrity

- Test-first reproduced a Track2 IV-source defect: KISTrack2OptionIVSource.update_observation() overwrote a newer CALL/PUT IV observation when a delayed H0IOCNT0 packet for the same expiry/type/strike arrived with an older observed_hour. The new regression failed before the source fix.
- Fixed infrastructure/kis/track2_option_iv_source.py: compare the incoming source event timestamp with the stored observation for the same expiry/type/strike; ignore strictly older packets and return the retained latest observation. Same-second updates remain accepted, matching No.1922's strictly-older event-time policy.
- Added tests/infrastructure/test_track2_option_iv_source.py: stale IV cannot replace the newer value; same-second incremental IV update remains accepted.
- Focused S2/Track2 suite: 417 passed, 0 skipped, 1330 deselected. Four U18 stop/trailing and U19 restart E2E tests were separately recovered and passed (4 passed). tests/validation_only: 159 passed. Compileall, scoped Ruff F401/F821/F841, git diff --check: PASS.
- Missing accepted Runtime v2 and S2 sidecar inputs were compared with preserved Q25_A8_R10; all 8 required files matched their pinned SHA-256 values (runtime manifest/dates, sidecar manifest/quotes/candidate input, rebound exit manifest/quotes). Copies were temporary in the isolated worktree and removed after validation. Root/candidate originals unchanged.
- This validates event-time ordering of the Track2 IV observation cache only. It does not approve IV units/basis, ATM aggregation, volatility lookback window, 0.85 WIDE/NARROW threshold, full listed strike grid/tick rounding, monthly holiday tradability, or KIS account/contract identity. No.1492 lower-strike ATM tie-break retained. S2 remains PSB_UNVERIFIED and new entry remains blocked.
- No.1884 pending-aware group-scoped reservation release remains controlling; No.1885 remains OPEN / UNAPPROVED; S4 remains DRAFT / UNVERIFIED / UNAPPROVED / DISABLED. T4 X3 continues; T5 not started.
- No KIS Live/account API, broker order/cancel/liquidation, collector/service/scheduler, new collection, or Raw/Canonical/accepted-source/manifest original mutation. No reset/clean/stash.
## 2026-11-30 No.1923 - S2 U17 exact-expiry identity validation

- Test-first reproduced a contract identity expiry mismatch in Track2OptionContractSource.select() and resolve_identity(): a provider that ignored the requested expiry filter could return January contracts for a December request. Both regressions failed before the fix.
- Fixed application/composition/track2_option_contract_source.py: validate each returned identity exact expiry against the requested canonical expiry; reject mismatched-only rows with TRACK2_OPTION_EXPIRY_IDENTITY_MISMATCH; ignore unrelated expiry rows when the exact pair exists; nearest_expiry() now parses exact expiry rather than truncating the first eight characters.
- Four new regressions cover select mismatch, resolve mismatch, malformed expiry and a provider returning both correct and unrelated expiries. Track2 monthly contract source: 24 passed.
- Rechecked preserved No.1860 sidecar from Q25_A8_R10: 21 candidates / 84 quote rows; all four roles present per candidate; 13 NARROW geometries (inner ?2.5 / outer ?7.5), 8 WIDE geometries (inner ?5 / outer ?10); role/type/expiry/timestamp parity. Manifest/quote/candidate input SHA-256: 13580E010C34C74A1787BFFB6B6B72ADEBDC4964F848937C0894BFA0FD4918B7 / 466C796C536D48A91FD548E6C61C597DA4BDE558BD56A079CC8956A9F882786E / D2D96B35D0402C1BDF8A6B07E771E9BDC593772985610DC68D3FD74F615B5A32. Sidecar authority remains SYNTHETIC_ONLY_NOT_KIS_MASTER.
- Eight missing accepted Runtime v2/S2 sidecar inputs were recovered only from SHA-matched Q25_A8_R10, copied temporarily to the isolated worktree, used for validation, then removed. Root/candidate originals unchanged.
- S2 selected suite py -m pytest tests -k "track2 or s2": 415 passed, 0 skipped, 1330 deselected; tests/validation_only: 159 passed; compileall, scoped Ruff F401/F821/F841 and diff-check PASS.
- U17 exact-expiry matching code path is validated. S2 remains PSB_UNVERIFIED: IV/volatility basis/source/window/threshold, 0.85 operating threshold, complete authoritative listed strike grid/tick rounding, monthly holiday calendar/tradability, KIS contract/account identity and operating risk limits remain unapproved. No.1492 lower-strike ATM tie-break remains unchanged; No.1860 13/8 geometry does not validate the WIDE/NARROW regime trigger.
- No.1884 remains controlling; No.1885 OPEN / UNAPPROVED; S4 remains disabled. T4 X3 continues; T5 not started. No Live/account API, broker actions, collector/service/scheduler, new collection or original market-data mutation.
- Notion: [https://app.notion.com/p/4285f4f6eaa18117a667d43a5ab6b306](https://app.notion.com/p/4285f4f6eaa18117a667d43a5ab6b306)

## Implementation evidence addendum - No.1922 (2026-11-30)

- `KISTrack2MarketMetricsSource.update()` now ignores strictly older per-symbol KIS H0IFCNT0 event timestamps before mutating its price, cumulative-volume, and volume-delta windows. Same-second advancing cumulative-volume updates remain accepted. Regression: `tests/infrastructure/test_track2_market_metrics_source.py`.
- This is an input-order integrity fix only. It does not approve U17 IV/volatility metric, lookback window, regime threshold, listed strike grid/tick rounding, monthly expiry authority, or Production/Live behavior. S2 remains `PSB_UNVERIFIED`; operational risk limits remain fail-closed.
- Validation: S2 focused 400 passed; `tests/validation_only` 159 passed; compileall/Ruff/diff-check PASS. Details: [https://app.notion.com/p/4285f4f6eaa181b78b1ed11f2c437b7d](https://app.notion.com/p/4285f4f6eaa181b78b1ed11f2c437b7d).

# Strategy 1–9 integrated decision matrix — Strategy 2 delta v0.6

- 작성일: 2026-11-10
- 상태: USER-APPROVED SUPPORTING MATRIX v0.6 / IMPLEMENTATION BLOCKERS OPEN
- 기준: S2 통합 명세 v0.5; Current Baseline v2 SHA-256 `3FDC91266DE43EAB12EDAC50EB35200F824BC352024D21374F1DB93CD3880CB4`
- 본 문서는 S2 delta이며 전체 Strategy 1–9 matrix를 대체하지 않는다.

## 1. 결정 register — U16~U21

| ID | 확정된 정책 부분 | 잔여 차단 항목 |
|---|---|---|
| U16 | 확인된 실제 체결량 기준 부족 수량만 보정; 취소/fill/position 재대사; 상태 불명 시 RECONCILIATION_REQUIRED; BID/ASK 지정가; 추가 retry 최대 3회; 총 120초; 최종 실패 시 기체결 레그 전체 청산 정책 및 그룹 차단 | retry 간격·가격 재산정 시점; 실제 주문/Runtime 구현은 별도 승인 필요 |
| U17 | ATM tie는 지수 가격 이하 낮은 상장 strike | monthly expiry source, listed offset strike, tick/strike rounding, volatility boundaries |
| U18 | MID mark; denominator=initial group net premium received; fees/slippage in realized & unrealized P&L; stop/trailing formula structure | stop percentage, trailing pullback percentage, valid MID/freshness |
| U19 | broker/exchange-held positions authoritative; persisted execution ledger supplementary | mismatch reconciliation and resume/stop disposition; durable restore evidence |
| U20 | cancel-confirmed + reconciled zero-fill leg advances to next leg | partial/reject/race handled under U16; late-fill/order-position reconciliation |
| U21 | conservative alternate price fallback; block if no valid fallback | quote age/spread limits, units, fallback formula/priority, tick rounding |

## 2. F01–F29 영향 행

| ID | S2 disposition as of v0.6 | Status |
|---|---|---|
| F08 contract/expiry | U17 tie-break selected; monthly series and exact expiry source still required | BLOCKED_INPUT/SPEC |
| F15 partial/reject/cancel | U16 repair intent; U20 zero-fill cancel exception; detailed recovery incomplete | BLOCKED_SPEC |
| F17 inventory/exposure | U19 account position is authoritative; durable source/reconciliation not implemented | BLOCKED_INPUT |
| F18 stop loss | group cumulative net loss vs initial group net premium received; threshold unset | BLOCKED_SPEC |
| F19 trailing | pullback from maximum cumulative net profit; threshold unset | BLOCKED_SPEC |
| F21 close scope/qty | actual remaining lots and reconciled account position required | BLOCKED_INPUT |
| F22 P&L/fees/slippage | MID marks; fees/slippage included in realized and unrealized; denominator set | BLOCKED_INPUT |
| F24 lifecycle/provenance | broker positions primary, execution ledger supplementary; mismatch policy unresolved | BLOCKED_INPUT |

Unchanged F01–F14, F16, F20, F23, F25–F29 remain governed by v0.4 historical matrix and the consolidated v0.5 specification. No prior “resolved” label means Runtime PASS.

## 3. Cross-system and group gates

- Four standard KOSPI200 option contract identities, exact monthly expiry, multiplier and tradability: BLOCKED until authoritative KIS source evidence exists for every leg.
- Group premium, max-loss, stress, margin, fees/slippage and account aggregate exposure: BLOCKED until versioned risk settings and group-level preflight evidence exist.
- Quote validity/pricing: BLOCKED until max age, max spread, fallback formula, tick rounding and per-leg limit policy are approved and evidenced.
- Runtime order progression, partial-fill repair, cancel race, restart reconciliation and group P&L exit: NOT VERIFIED.
- S2 new entry remains BLOCKED; no Live/REAL_VTS/account/order authorization.

## 4. Code and verification status

Static evidence from S24/S28 and current source inspection:
- Four-leg plan adapter and sequence validator exist, but full Runtime progression is not evidenced.
- Strategy state is mutated at proposal time; fill-confirmed activation is not evidenced.
- Contract source selects nearest expiry and ATM PUT/CALL pair; monthly filtering and all four offset contract identities are not evidenced.
- Option P&L exit method returns no signals; group P&L stop/trailing is not wired.
- S26 is validation-only controls; S27 preflight is blocked; S28 overall S2 verdict remains BLOCKED_RUNTIME_WIRING / PSB_UNVERIFIED.

## 5. Acceptance gates — all NOT RUN or BLOCKED

G03 contract identity/expiry/multiplier; G04 order/fill recovery; G06 P&L/exit; G08 group/account risk; G09 durable recovery; G10 test traceability remain blocked. S2-V03 scenario design is not Runtime acceptance. No tests or market/API calls were executed for this document draft.

## 6. Status

Planning/document delta only. User-approved supporting matrix under No.1500; this errata aligns existing No.1501–1505 decisions. Documentation only. No code edits, tests, Runtime, Replay, REAL_VTS, KIS API, Live/account API, actual orders, commit or push.
