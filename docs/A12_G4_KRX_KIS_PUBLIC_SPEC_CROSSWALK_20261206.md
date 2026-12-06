# A12 G-4 — KRX/KIS Public Specification Crosswalk (2026-12-06 KST)

## Scope and verdict
Offline/public-document comparison only. No credentials, account, API request, market-data collection or order endpoint was used. `PSB_PASS(scope=public KRX product rules)` for the published rules below; `PSB_UNVERIFIED` for actual Option Master rows, account/provider behavior, response units and account costs.

## KRX public product rules

| Item | Standard KOSPI200 option | Mini KOSPI200 option | Status / implementation rule |
|---|---|---|---|
| Contract multiplier | KRW 250,000 per premium point | KRW 50,000 per premium point | `PSB_PASS(scope=published multiplier)`; S9 KRW 100,000 is synthetic fixture only |
| Premium tick | below 10 points: 0.01; 10 or more: 0.05 | below 3: 0.01; 3 to below 10: 0.02; 10 or more: 0.05 | `PSB_PASS(scope=published tick)`; product family must be known |
| Regular session | 08:45-15:45; final trading day 08:45-15:20 | same | `PSB_PASS(scope=published hours)` |
| Night session | 18:00-06:00 next day; quote receipt begins 17:50 | same | `PSB_PASS(scope=published night session)`; date/calendar mapping still required |
| Settlement | European exercise; cash settlement; final settlement next trading day | same | `PSB_PASS(scope=published settlement)` |
| Monthly expiry | second Thursday; moved to the preceding trading day when holiday | second Thursday; moved to the preceding trading day when holiday | rule-level pass; exact 2026 rows `PSB_UNVERIFIED` until calendar capture |
| Weekly expiry | Monday and Thursday weekly; no weekly product when expiry coincides with monthly second Thursday | cited Mini page does not publish Mini weekly series | standard rule-level pass; exact holiday rows unverified |
| Strike schedule | KRX public page: ATM ±120 points with product/tenor-specific intervals; standard nearest 3 months ±120 at 2.5, months 4-8 at 5, far 3 at 10; weekly ±120 at 2.5 | KRX Mini page is separate; KIS Korean guide: nearest 3 months ATM ±80 at 2.5, months 4-6 at 5 | Public conflict (A11-F08): KIS Korean guide differs for standard nearest 3 months (±80 vs KRX ±120) and weekly (±40 vs ±120); Mini KIS ranges also differ. Use actual listed Option Master strikes; never synthesize a grid |

## KIS API/public sample crosswalk

Existing public sample references in repository crosswalk:

- KIS Option Master sample names: `display_board_option_list`, `display_board_callput`; exact current output schema and entitlement remain `PSB_UNVERIFIED`.

- REST option quote sample: `FHMIF10000000`, `/uapi/domestic-futureoption/v1/quotations/inquire-price`.
- WebSocket option trade sample: `H0IOCNT0`.
- WebSocket option orderbook sample: `H0IOASP0`.
- KIS public API portal provides REST quote APIs and WebSocket trade/orderbook/notice streams plus specification workbooks.

These sample IDs and example payloads do not prove current account entitlements or complete payload contracts. `PSB_UNVERIFIED` remains for exact REST response schema, WebSocket source/receipt timestamp semantics, IV units/scale, Option Master identity mapping, order/ACK/cancel/partial-fill/late-fill semantics and account API behavior.

## Code assumption crosswalk

| Area | Current code/fixture assumption | Public evidence | Status |
|---|---|---|---|
| Multiplier | standard 250,000; Mini 50,000; S9 fixture 100,000 | KRX product pages publish 250,000 / 50,000 | `PSB_PASS(scope=standard/Mini)`; S9 100,000 `PLUMBING_ONLY` |
| Tick | premium tick by standard/Mini bands | KRX publishes bands | `PSB_PASS(scope=published tick)`; actual family/quote scale required |
| Strike spacing | source must provide actual listed strikes; older KIS/KRX range descriptions differ | KRX publishes schedules; prior A11 crosswalk records KIS discrepancy | `PSB_UNVERIFIED` for actual listed chain; no grid generation |
| Expiry/calendar | some fixtures use synthetic weekday calendar | KRX publishes expiry rules and annual calendar | rule-level pass; exact holiday/expiry rows `PSB_UNVERIFIED` |
| IV | one provider path assumes KIS IV in percentage points and divides by 100 | public sample identifies IV field but does not establish units/scale | `PSB_UNVERIFIED`; do not infer from field name |
| Quote response scale | raw REST/WS numeric fields parsed as Decimal by comparison tooling | public sample does not prove scale/normalization/precision | `PSB_UNVERIFIED`; no `/100`, `*100` or guessed conversion |
| Open/close | virtual fallback and synthetic daily context supply values | product rules do not identify project's authoritative underlying daily feed | `PSB_UNVERIFIED` |
| Fees/tax/margin/slippage | validation-only proxy/reserve models | product pages do not confirm user's actual account schedule or margin | `PSB_UNVERIFIED` |

## Source links

- KRX KOSPI200 options: https://open.krx.co.kr/contents/OPN/01/01040202/OPN01040202.jsp
- KRX Mini KOSPI200 options: https://open.krx.co.kr/contents/OPN/01/01040205/OPN01040205.jsp
- KRX derivatives night-session guide: https://open.krx.co.kr/contents/OPN/01/01041401/Guide_to_Night_Session_in_KRX_Derivatives_Market.pdf
- KIS Korean domestic futures/options product guide: https://m.koreainvestment.com/main/bond/domestic/_static/TF03bd010100.jsp
- KIS Developers API portal: https://apiportal.koreainvestment.com/apiservice
- KIS public REST examples: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions.py
- KIS public WebSocket examples: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions_ws.py
- Existing A11 crosswalks: `docs/A11_A2_2_UPDATED_PUBLIC_CROSSWALK_20261205.md`; `docs/A11_A2_OFFICIAL_KIS_KRX_CONTRACT_CROSSWALK_20261204.md`.

No actual market master, account, API or broker fact is inferred from public pages. Overall `NOT_READY_FOR_LIVE`.