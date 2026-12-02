## 2026-12-02 A10 Stage 6-8 follow-up — S6 annual FIFO / settlement-date tax ledger (No.1975)

- Added a deterministic validation-only annual realized-gain ledger. Executions are FIFO-matched by exact supplied contract identity and execution timestamp; the closing execution's supplied settlement date assigns the tax year. Partial closes allocate opening and closing fees proportionally and retain the unmatched opening lot/fee balance.
- Tax-deductible expense status is never inferred: only explicitly CONFIRMED_DEDUCTIBLE synthetic fee rows are subtracted. If either matched fee row is NOT_CONFIRMED, annual net taxable gain remains null. Annual tax is not a per-fill charge and is never added to FeeLedger.
- Synthetic example only: 2027 realized gross KRW 2,750,000; opening/closing fee assumptions KRW 100 each; net after explicitly assumed deductible fees KRW 2,749,800; annual deduction KRW 2,500,000; taxable base KRW 249,800; 10% national KRW 24,980 + 1% local KRW 2,498 = KRW 27,478 sensitivity. Not an account liability or operating value.
- Test-first: missing-module RED reproduced before implementation. Focused tests 18 passed; tests/validation_only 179 passed; full pytest 1,906 passed / 0 skipped / 0 failed (121.77s). Registry 99/99 SHA matched; 97 temporary preserved-source copies were removed after the full run; 2 already-tracked inputs remained; source originals unchanged.
- Ruff, compileall, JSON parse, and git diff --check PASS. Evidence reports/synth/A10_S6_ANNUAL_TAX_LEDGER_VALIDATION_20261202.json, SHA-256 B8FC57DBB429D4CDC3712E75156A3C60324C5143D695F86BD0A6E2518C13DB23.
- Code/artifact commit 4e047aef8a8e679d7d3356d443e84118353c3d6a; non-force push completed; live origin/Project200 verified at the same SHA. Documentation update is committed separately.
- Actual KIS contract identity/multiplier/settlement calendar, fee tax eligibility, domestic/foreign netting, product tax classification, taxpayer status, broker tax statement, filing rounding and actual tax liability remain OPEN. This synthetic result is plumbing/tax-boundary validation only.
- No Live/REAL_VTS/real account/order/provider API/new collection/collector restart/.env/token/scheduler/operating-setting changes. Root remains d21f6ab3450b58f03627feee05455cef1afd1cf6 with 204 dirty/untracked entries preserved; no Root fast-forward.

## 2026-12-02 Follow-up - S6 synthetic margin sensitivity (No.1973)

**Scope:** Validation-only sensitivity for S6 only. No account snapshot, broker margin schedule, or live/provider API was queried. The generic Virtual futures `MarginEngine` was not reused as an option-margin authority.

**Synthetic base:** BUY PUT 1.15P + BUY CALL 1.26P, synthetic multiplier KRW 250,000 per leg, quantity 1. Gross premium KRW 602,500; entry fee reference KRW 2,383; conservative exit-fee reserve KRW 2,383; premium-and-fee funding floor KRW 607,266.

**Sensitivity:** Hypothetical additional collateral overlay as a percentage of gross premium: 0/10/25/50/75/100/200%. Resulting total funding sensitivities: KRW 607,266 / 667,516 / 757,891 / 908,516 / 1,059,141 / 1,209,766 / 1,812,266. Overlay percentages are arbitrary stress inputs only, not exchange/broker rates or operating recommendations. No account capital or admission decision is evaluated.

**Validation:** Focused 12 passed; `tests/validation_only` 161 passed; full `py -m pytest -q -rs` 1,873 passed / 0 skipped / 0 failed. Registry 99/99 SHA verified against No.1534/preserved sources; 97 isolated temporary files removed after the run, 2 tracked inputs retained, originals unchanged. Ruff, compileall, JSON parse, `git diff --check` PASS.

**Evidence:** `reports/synth/A10_S6_MARGIN_STRESS_VALIDATION_20261202.json`, SHA-256 `4466569464C7BF6399B805EB7B0EB76F0716EA779FD27F6401D98F89E10F4786`.

**Limitations:** Actual option-buyer premium settlement, broker initial/maintenance margin, portfolio offsets, margin calls, account capital/free cash, account-specific fee tier, tax, authoritative multiplier/tick/tradability remain OPEN/null. Null is not zero. Stage 6-8 remains PARTIAL; `VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE`.
## 2026-12-02 Follow-up — S6 synthetic exit slippage sensitivity (No.1972)

**Scope:** Validation-only synthetic sensitivity. Six assumed PUT/CALL exit-mark pairs (0.20/0.20, 0.41/0.41, 0.80/0.80, 1.15/1.26, 1.50/1.60, 2.47/2.47) crossed with 0/25/50/100/250/300/350/500 bps adverse SELL-close discounts (48 cases). Synthetic entry pair 1.15P/1.26P; multiplier KRW 250,000 per leg; quantity 1.

**Method:** Net realized PnL = gross exit proceeds - gross entry cost - entry fees - exit fees. Each exit mark and slippage input is synthetic. bps is a relative discount from the assumed exit mark, not a tick size or observed spread/fill.

**Selected results:** Near-entry marks 1.15P/1.26P produce net PnL KRW -4,766 at 0 bps, -19,769.50 at 250 bps, and -34,772 at 500 bps. Favorable marks 1.50P/1.60P produce KRW +167,052 / +147,753 / +128,455. Deep-decay marks 0.20P/0.20P produce KRW -505,291 / -507,783 / -510,273.

**Validation:** Focused 10 passed; `tests/validation_only` 161 passed; full pytest 1,861 passed / 0 skipped / 0 failed twice in separate isolated worktrees. Registry 99 inputs SHA-verified; 97 temporary copies restored and removed; 2 already tracked; originals unchanged. Ruff (existing FURB157/TRY004 exclusions), compileall, JSON parse, diff-check PASS.

**Evidence:** `reports/synth/A10_S6_EXIT_SLIPPAGE_STRESS_VALIDATION_20261202.json`, SHA-256 `3F6A9584EC58D8F43C9DC6C18D45CDF4AD6F22BDE19C61EF1AC64E523D3DDF24`.

**Limitations:** This is realized-PnL sensitivity only; max-loss admission reserve and operating thresholds are unchanged. Actual bid/ask, observed fills/slippage, market impact, tick, authoritative multiplier, account-specific fee tier, margin, tax integration, and 1-C risk values remain OPEN/null/fail-closed. Stage 6-8 remains PARTIAL; `VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE`.
## 2026-12-02 Post-report follow-up - S6 synthetic slippage sensitivity (No.1971)

- A reproducible validation-only sensitivity grid applies synthetic adverse BUY-entry premium uplift at 0/25/50/100/250/300/350/500 bps. This is a relative premium basis, not a tick-size assumption or observed execution slippage.
- Synthetic 1.15P/1.26P pair, KRW 250,000 multiplier per leg, quantity 1, and KRW 622,500 validation cap: 250 bps produces KRW 622,448.50 max-loss reserve (KRW 51.50 headroom); 300 bps produces KRW 625,483.00 (KRW 2,983.00 over cap). This is stress evidence only, not an operating threshold.
- Existing public branch fee reference and conservative exit-fee reserve are recalculated at each adjusted entry premium. Exit slippage, observed spread, market impact, actual multiplier, account fee tier, broker margin, and tax remain unmodeled/OPEN.
- Slippage tests **7 passed**; full pytest **1,851 passed / 0 skipped / 0 failed** (127.39s). 99 registry inputs SHA-256 verified, 97 restored temporarily and removed, 2 existing tracked retained, mismatch 0. Ruff, compileall, JSON parse, and diff-check PASS.
- Evidence JSON `reports/synth/A10_S6_SLIPPAGE_STRESS_VALIDATION_20261202.json`, SHA-256 `F21E10599C8A54BF6FDDA860395E5897528F01AC7F30D20CA9E1B5101858FF86`; reproduction script `verification/s6_slippage_stress_validation_20261202.py`.
- Validation commit `9895217d643056652d748d368df8cc626739c8c2` pushed non-force; Notion No.1971. Stage 6-8 remains PARTIAL and `NOT_READY_FOR_LIVE`.

## 2026-12-02 Post-report validation-only follow-up - S6 contract quantity integrity (No.1970)

- D-029 (medium): the S6 fee calculator and entry gate used `int(quantity)`, silently accepting fractional and boolean quantities. Gross premium could use the original quantity while fee and persisted reservation quantity used the truncated integer.
- Test-first reproduction: 5 regressions failed before the fix. Both fee/reserve calculators and S6 entry/exit gates now require positive non-bool integer quantities and use the same validated quantity for premium, fees, reserves, and persisted evidence.
- New quantity regressions: **7 passed**. Full `py -m pytest -q -rs`: **1,844 passed / 0 skipped / 0 failed** (126.79s). All 99 registry inputs SHA-256 verified; 97 temporary copies restored then removed, 2 existing tracked inputs retained; mismatch 0, preserved originals unchanged. Ruff, compileall, and diff-check PASS.
- Code commit `122eed0fc585ac71c28518771676ab1f80b43fca`; non-force push verified as `origin/Project200` HEAD. Notion No.1970; defect ledger D-029.
- This is validation-only quantity integrity. Actual KIS identity/multiplier/tick/tradability, account fee tier, slippage, margin, tax integration, and 1-C account risk remain OPEN. `VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE`.
- Live/REAL_VTS/real account/order API/new collection/collector restart/.env/token cache/scheduler/operating config remain untouched.

# A10 Stage 6 Validation-only 최종 검증 보고서 — 2026-12-02

## 1. 최종 판정

**VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE**

사용자가 승인한 Stage 6-1~6-10의 Validation-only 범위에서 검증을 수행하고, 기존 완료 증거를 재사용했다. 단계별 보고는 완료했으나 6-3/6-5/6-8의 실제 계약·계좌·비용 입력은 미확정으로 남는다. 따라서 이 보고서는 실투자 준비 완료, Live 승인, 실주문 가능 판정이 아니다.

## 2. 승인 범위와 안전 경계

- 승인 기록: Notion No.1966, `APPROVED — STAGE 6 VALIDATION-ONLY SCOPE ONLY`.
- 허용: validation-only 데이터, 합성 보완 입력, 격리 worktree, Virtual 실행, 코드 결함 수정 및 회귀검증.
- 제외: 실계좌 접속, Live/REAL_VTS, 실제 주문/provider API, 신규 실시간 데이터 수집, collector 재시작, `.env`/token cache/scheduler/운영 설정 변경.
- No.1964의 완료된 검증은 재실행하지 않고 증거를 재사용했다.

## 3. 단계별 결과

| 단계 | 판정 | 결과 및 남은 한계 |
|---|---|---|
| 6-1 검증 대상·범위 | COMPLETE | 1차 후보 S6 단일 전략. 다른 전략은 현재 후보 범위 밖 |
| 6-2 진입·청산 조건 | COMPLETE | No.1964 기존 자연 신호 E2E 및 shadow replay 증거 재사용 |
| 6-3 계약 identity·단위 | PARTIAL | stale expiry 선택 결함 D-025 수정·회귀 완료. 실제 KIS S6 contract binding, account-authoritative multiplier/tick/tradability는 OPEN |
| 6-4 Virtual 주문·체결 | COMPLETE | No.1964 OMS/fill/close/outbox lifecycle 증거 재사용 |
| 6-5 가상 위험 한도 | PARTIAL | synthetic hard-cap/provenance/fail-closed PASS. 1-C 실제 계좌 위험값 null/fail-closed |
| 6-6 동시 실행·중복 방지 | COMPLETE | No.1964 M-001 수정 및 multiprocessing 회귀 증거 재사용 |
| 6-7 장애·재시작·복구 | COMPLETE | No.1964 torn-state/crash/restart/reconciliation-required fail-closed 증거 재사용 |
| 6-8 ?????????????? | PARTIAL | ?? ?? ??? ??? S6 Virtual entry/exit fee ? max-loss reserve(????+?? fee+??? ?? fee) ??. ??? ???slippage?margin?tax??? KIS ? OPEN |
| 6-9 결과 비교·결함 수정 | COMPLETE | S6 범위 결과 비교 및 D-025 소스 수정·회귀·Project200 반영. 수익성 비교/주장 없음 |
| 6-10 최종 보고 | COMPLETE | 본 보고서 작성 및 Notion/기준 문서 반영 |

## 4. 신규 결함 D-025 — S6 expiry mismatch

### 재현

`Track6OptionContractSource.select()`와 `select_ranked_candidates()`가 `list_contract_identities(expiry)` 반환값을 그대로 신뢰하고, 각 identity의 `expiry`를 요청 만기와 재검사하지 않았다. 만기 필터를 무시하는 upstream master double에서 stale expiry PUT가 정상 후보를 덮는 실패를 재현했다.

### 수정

두 선택 경로 모두 반환된 identity.expiry가 요청한 YYYYMMDD와 정확히 일치하는 행만 사용하도록 수정했다. 기존 Option Master 및 Production/Live 설정은 변경하지 않았다.

- 결함 대장: D-025, 심각도 상
- 코드 커밋: `cce17baec922504c0f3dc20c56116a2c5b7287cd`
- 변경 파일: `application/composition/track6_option_contract_source.py`, `tests/application/composition/test_track6_option_contract_source.py`
- 테스트: 계약 소스 6 passed; 하위 S6 회귀 25 passed
- `ruff check --ignore FURB157` PASS; `git diff --check` PASS

이 수정은 validation-only source-selection 안전성 개선이다. 실제 KIS 계약의 권위 있는 종목 identity나 multiplier/tick/tradability를 증명하지 않는다.

## 5. 비용·세금 근거 및 한계

- 한국투자증권 영업점 온라인 계좌의 공개 수수료표(2025-10-27 기준)는 KOSPI200 주간 옵션에 대해 1천만원 미만/이상 구간 및 0.42P/2.47P 가격 구간별 수수료를 공시한다. 기존 validation-only fee model의 구성과 대조했고 해당 모델 테스트 3 passed.
- 공시 요율은 영업점 계좌 기준이다. BanKIS 계좌 및 개별 계좌 우대/협의 요율과 다를 수 있어 사용자의 실제 요율로 확정하지 않는다.
- 소득세법 시행령 제167조의9(2026-07-01 시행)는 해당 파생상품 양도소득세 탄력세율 10%를 규정한다. 이는 거래별 commission이 아니며 연간 과세대상 양도소득 계산 영역이다.
- 실제 체결 slippage, 계좌 margin 요건, 사용자 계좌의 fee tier, S6 fee-inclusive max-loss admission은 미검증이다. 0 또는 임의 수치로 대체하지 않았다.
- 공식 근거: KIS fee schedule https://m.koreainvestment.com/main/customer/guide/_static/TF04ae010000.jsp?tab=3 ; Income Tax Enforcement Decree Article 167-9 https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lspttninfSeq=126601 ; NTS derivatives capital-gains guidance https://www.nts.go.kr/tax/sub/1.5.4.%ED%8C%8C%EC%83%9D%EC%83%81%ED%92%88%EC%97%90%20%EB%8C%80%ED%95%9C%20%EC%96%91%EB%8F%84%EC%86%8C%EB%93%9D%EC%84%B8%20%EC%8B%A0%EA%B3%A0%EB%82%A9%EB%B6%80%20%EC%95%88%EB%82%B4.html .

## 6. 재사용한 검증 증거

- Stage 2-2 S6 natural-signal E2E: 4,632 events, natural signals 3, Virtual orders/fills 4/4, rejects/runtime failures 0, final flat.
- Stage 4-1 S6 shadow replay: 59,475 events, natural signals 4, Virtual orders/fills 4/4, rejects/runtime failures 0, final flat.
- T4 X3: S6 validation-only 범위 12 defect types, 3 distinct rounds, D-001~D-024 regression closure.
- V6-6/7: M-001 admission lock 및 fail-closed recovery 검증 완료 증거 재사용.
- Synthetic premium/IV/contract values는 validation supplement이며 실제 identity, 체결가능성, 수익성, 계좌 위험을 입증하지 않는다.

## 7. 미해결 항목

1. 실제 KIS S6 contract identity binding, account-authoritative multiplier/tick/tradability.
2. IV 단위·정규화 및 fresh authoritative quote.
3. 1-C 계좌 총손실 한도, 전략별 배분·우선순위, 동시 보유 상한.
4. 실제 계좌 수수료 tier/우대, S6 비용 포함 손실 모델, 체결 slippage 및 margin.
5. 실제 provider ACK/receipt/idempotency, broker reconciliation, late-fill/terminal-close.
6. 실제 계좌/provider 기반 검증 및 법률·세무·계약 검토.

## 8. Git 및 작업폴더

- 코드 커밋: `cce17baec922504c0f3dc20c56116a2c5b7287cd`.
- 문서 커밋: `8d05a5d88612801d0be79aa37a5292f90cfd9b77`.
- 보고서 후속 문서 커밋은 본 파일 추가 후 별도 docs-only commit으로 Project200에 non-force push한다.
- 격리 worktree에서 작업했으며 Root checkout은 branch `Project200`, HEAD `d21f6ab3450b58f03627feee05455cef1afd1cf6`, dirty/untracked 204개다. Root의 기존 수정 `tests/environments/high_speed/test_validation_only_track6_gates.py`가 과거 incoming M-001 commit과 경로 충돌하므로 Root fast-forward를 보류했다. Root의 204개 변경은 reset/stash/delete 없이 보존했다.

## 9. 최종 상태

**Stage 6 Validation-only report: COMPLETE (scope-bounded)**  
**Overall readiness: NOT_READY_FOR_LIVE**  
**No Live / REAL_VTS / real-account / order API activation is authorized.**


## 2026-12-02 Stage 6-8 follow-up ? S6 fee-inclusive maximum-loss reserve

- **?? ??(D-026, ??):** ?? S6 synthetic admission? `computed_max_loss_krw`? gross premium??? ??? ?? ???? ?? reserve?? ????. gross premium 622,500?, estimated entry fees 2,462?? ?? fixture?? ?? ??? ? known entry cost 624,962?? 622,500? ?? ??? ?? ????.
- **??:** S6 validation-only admission? restart reservation restore ?? `gross premium + entry fee reserve`? ???? reserve? ????. ?? ? premium points ? multiplier ? integer quantity? ??? premium_krw? ??? ???? ??, fee evidence? ??? ?? ??? fail-closed ????. Runtime restore callback? ?? ?? ??? ????.
- **?? ??:** [?????? ??? ??? ????](https://m.koreainvestment.com/main/customer/guide/_static/TF04ae010000.jsp?tab=3), model `KIS_STANDARD_BRANCH_ONLINE_KOSPI200_OPTION_2025_10_27`. ?? ??? reference? validation-only?? ????.
- **?? ??:** entry fees? ??. Exit fees, slippage, margin, tax? ????? ??? ??? ?? fee tier? ?????. ??? `computed_max_loss_krw`? `PREMIUM_PLUS_ENTRY_FEES_ONLY; EXIT_COSTS_UNMODELED` ??? ????. 1-C ?? ???? ?? ?? ??? OPEN.
- **Code commit:** `08e7695b9f219f3b955b1e13ca0fce5da61cc5d0` (origin/Project200 ?? ? ?? HEAD ??).
- **??:** S6 fee/restart ?? ?? 22 passed. ?? pytest 1,829 passed / 0 skipped / 0 failed (?? ?? ?? SHA-256 ?? ?? 97?, cleanup conflict 0). compileall, scoped Ruff, JSON parse, `git diff --check` PASS.
- **?? Stage 6 ?? ?? ??:** `VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE`. 6-8? ?? ?? reference? entry-fee integration?? ????? ??? ???exit ???slippage?margin? OPEN. ??? ???? Live ???? ???.

## 2026-12-02 A10 Stage 6-8 follow-up - S6 entry/exit execution fee integration (No.1968)

- D-027: VSSF `ExecutionEngine` hard-coded `CanonicalExecutionReport.fee=0.0`; S6 Virtual entry/exit fills therefore failed to carry the validation fee into execution reports and FeeLedger/PnL. Test-first reproduction failed before the change; source code was corrected.
- Added an optional execution fee calculator. It is wired only when the S6 validation-only execution gate is active, charges S6 OPTION entry and exit fills using the public KIS branch fee schedule reference, leaves non-S6 commands at the existing zero-fee default, and fails closed when the S6 contract multiplier is missing. Canonical enum values are normalized through `.value`.
- Both BUY entry and SELL close fills now carry the calculated fee in `CanonicalExecutionReport`; the existing Bridge projects that fee to FeeLedger and PnL. The max-loss reserve remains `premium + estimated entry fees`; exit fees are modeled in realized execution PnL only, not included in the worst-case reserve. Slippage/margin/tax remain OPEN.
- Tests: focused final **20 passed**; `tests/validation_only` **161 passed**; full pytest **1,833 passed / 0 skipped / 0 failed**. `compileall`, scoped Ruff F821 and `git diff --check` PASS.
- Data registry: 99 pinned inputs; 97 temporary files materialized only after SHA verification, 2 existing matching files left untouched; 97 temporary files and registry marker removed after the run. Source originals unchanged.
- Evidence: `reports/synth/A10_S6_EXIT_FEE_VALIDATION_20261202.json`. Public branch fee schedule remains validation-only and is not the user's account fee tier.
- Code commit: `e715f42ea2be62437378dabb1b0c86f29fccc8f8` (non-force pushed to `origin/Project200`; remote HEAD verified). Evidence JSON SHA-256: `726340B1FC3B48C14F187F0206EC2919E9A770EEFB0A91BD5BA5E7EC954FCB66`.
- Stage 6-8 remains PARTIAL: actual account fee tier, slippage, margin, tax integration and authoritative KIS/provider inputs are OPEN. Overall `VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE`.
- Notion: No.1968; defect ledger D-027. No Live/REAL_VTS/real account/order API/new collection used. Root's 204 pre-existing dirty/untracked entries preserved.

## 10. 2026-12-02 ?? D-028 ? S6 conservative exit-fee reserve

- **??:** S6 synthetic max-loss admission? restart reservation restore? `gross premium + entry fee`? ????, ?? fee? worst-case cost reserve?? ?? ???. ?? ? ?? assertions 3?? ????.
- **??:** `calculate_conservative_exit_fee_reserve_krw()`? ??? losing-close price ??(0?? ?? premium??)?? ?? ????? entry price ? 0.42P / 2.47P / KRW 10m notional ?? ??? ??? ??? ?? fee reserve? ????. Admission ? restart restore ?? `premium + entry fee + exit-fee reserve`? ????.
- **Audit:** `computed_entry_fee_reserve_krw`, `computed_exit_fee_reserve_krw`, `computed_total_fee_reserve_krw`? ?? ???? `exit_fees_included=true`? ????. ?? validation-only schedule estimate?? ?? ?? ???? ?? ???? ???.
- **?? ??:** 1.15P/1.26P pair = gross premium 602,500? + entry fee 2,383? + exit reserve 2,383? = max-loss reserve 607,266?. 1.24P/1.24P pair = 620,000? + 2,452? + 2,452? = 624,904??? 622,500? cap? ??? ????.
- ?? ?? D-028, ??? ?. ?? ??: `environments/high_speed/validation_only_option_fee_model.py`, `environments/high_speed/validation_only_track6_execution.py`, `config/validation_only/q25_s6_v1/risk_profile.json`, ?? ??? 3?.
- ??: fee/risk/restart 23 passed; `tests/validation_only` 161 passed; ?? pytest 1,837 passed / 0 skipped / 0 failed. 99 registry SHA ??(97 ?? ??, 2 ?? tracked), ?? ? ??? 97? ??. compileall/JSON/scoped Ruff/diff-check PASS.
- Code commit `f1962eeaa49f4ffd9109e51843bd777e298f3cc2`. Stage 6-8 PARTIAL ??: ?? ??? fee tier, slippage, margin, tax integration ? authoritative KIS/provider ??? OPEN. Overall `VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE`.\n

## 2026-12-02 A10 Stage 6-8 follow-up - S6 annual derivatives tax boundary (validation-only)

- Current legal references: Income Tax Enforcement Decree Article 167-9 sets the derivatives capital-gains tax rate at 10%; Local Tax Enforcement Decree Article 100(12) sets personal local income tax at 1/1000 (1%) of the derivatives capital-gains tax base. NTS guidance states annual domestic/foreign derivatives netting, KRW 2,500,000 annual basic deduction, FIFO contract matching, settlement-date attribution, and no carryforward of derivatives losses.
- Validation-only calculator accepts a precomputed annual net taxable derivatives gain before the basic deduction. It computes max(0, annual net gain - KRW 2,500,000), then separately calculates 10% national capital-gains tax and 1% local income tax. Example: KRW 4,000,000 annual net gain -> KRW 1,500,000 base -> KRW 150,000 national + KRW 15,000 local = KRW 165,000 sensitivity.
- Tax is annual, not a per-fill charge and not part of execution FeeLedger. Contract-level FIFO, settlement-date reconstruction, tax-eligible expense classification, domestic/foreign netting, residency, broker tax-statement reconciliation, and filing rounding remain upstream/unmodeled. No loss carryforward is applied. No personal liability or withholding is inferred.
- Test-first: focused suite 15 passed; tests/validation_only 161 passed; full pytest **1,888 passed / 0 skipped / 0 failed** (120.64s). Registry 99/99 SHA matched; 97 temporary copies were materialized from Root/Q25_A8_R10/S7 Bridge sources and removed after testing, 2 already-matching inputs remained; preserved originals unchanged. Ruff, compileall, JSON parse, and git diff --check PASS.
- Code/artifact commit 4cda6846bae20bf5780f683bfd0224cee5c44724; non-force pushed and live origin/Project200 verified at this SHA before docs-only commit.
- Evidence: reports/synth/A10_S6_TAX_BOUNDARY_VALIDATION_20261202.json. This is statutory-rate sensitivity only, not tax advice, a filing calculation, or an account-specific liability.
- Official sources: Income Tax Enforcement Decree Article 167-9 https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lspttninfSeq=126601 ; Local Tax Enforcement Decree Article 100(12) https://www.law.go.kr/LSW/lsPdfPrint.do?ancYnChk=0&bylChaChk=N&efGubun=Y&efYd=20261001&joAllCheck=Y&joEfOutPutYn=on&lsiSeq=290815&mokChaChk=N ; NTS derivatives capital-gains guidance https://www.nts.go.kr/tax/sub/1.5.4.%ED%8C%8C%EC%83%9D%EC%83%81%ED%92%88%EC%97%90%20%EB%8C%80%ED%95%9C%20%EC%96%91%EB%8F%84%EC%86%8C%EB%93%9D%EC%84%B8%20%EC%8B%A0%EA%B3%A0%EB%82%A9%EB%B6%80%20%EC%95%88%EB%82%B4.html
- No production source defect identified; no defect-ledger entry. No Live/REAL_VTS/real account/order/provider API/new collection/collector restart/.env/token cache/scheduler/operating configuration changes. Root remains untouched at d21f6ab3450b58f03627feee05455cef1afd1cf6 with 204 dirty/untracked entries preserved.
- Stage 6-8 remains PARTIAL; overall VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE.
