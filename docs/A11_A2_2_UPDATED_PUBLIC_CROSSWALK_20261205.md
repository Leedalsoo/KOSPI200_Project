# A11 A-2-2 updated public crosswalk and A-2-3 finding (2026-12-05 KST)

## Decision

A-2-2: PARTIAL_PUBLIC_RULES_CROSSWALK_COMPLETE_API_ACCOUNT_FIELDS_UNVERIFIED.
A-2-3: D-036 reproduced and fixed in the legacy KIS index-option identity resolver.
Overall: NOT_READY_FOR_LIVE.

## Public specification crosswalk

- KIS product guide: standard option multiplier 250,000; Mini 50,000. Standard premium tick: below 10 points 0.01, 10 or more 0.05. Mini premium tick: below 3 points 0.01, 3 to below 10 points 0.02, 10 or more 0.05.
- KIS product guide strike schedules: standard monthly nearest 3 months ATM ±80 / 2.5 spacing, 4th-8th month ±120 / 5, far 3 months ±120 / 10; weekly ATM ±40 / 2.5; Mini nearest 3 months ±80 / 2.5, 4th-6th month ±80 / 5. Existing KRX/KIS public strike-range difference remains A11-F08; code must use listed Option Master strikes and never generate a strike grid.
- Monthly expiry: second Thursday, moved to the preceding trading day when holiday. Weekly Monday/Thursday expiry rules and collision with monthly expiry are documented in the KIS product guide.
- KRX regular hours: 08:45-15:45; domestic equity derivatives on final trading day end at 15:20. KRX night session is 18:00-next day 06:00, with quote acceptance from 17:50.
- KRX 2026 derivatives calendar page exposes a 2026 annual download option, but exact date rows were not extracted. Specific holidays and contract expiries remain unverified.

## KIS API sample crosswalk

- REST option quote sample: /uapi/domestic-futureoption/v1/quotations/inquire-price, TR FHMIF10000000, market code O, option symbol input.
- WebSocket option orderbook/trade sample TRs: H0IOASP0 and H0IOCNT0. Sample fields include option symbol and time, option price/OHLC, last quantity, cumulative volume/value, five-level ask/bid prices and quantities, and hts_ints_vltl.
- Exact REST response schema, REST option orderbook mapping, source/receive-time semantics, IV units, and scaling/annualization are not established by public samples. No /100 or *100 conversion is assumed.
- Actual account fees, margin, slippage, provider ACK/amend/cancel/partial-fill/late-fill/terminal-close semantics remain account/API-required.

## D-036 — legacy Mini multiplier classification

- Test-first RED: synthetic KIS master rows showed Mini D/E records receiving 250,000 instead of 50,000.
- Source fix: classify D/E as MINI and call kis_option_contract_multiplier(family); record family/series metadata.
- Regression: new parser test 1 passed; combined KIS master/WebSocket/product spec/Track6 option identity tests 53 passed / 0 failed / 0 skipped.
- compileall, targeted Ruff F63/F7/F82, diff-check PASS.
- Commit a28ad5835c20474a72431f27e36d1206f0551de9 pushed to the A12 work branch only. Project200 unchanged at 657866ce5867cf120fa87961460152a024fce805 because the full-suite gate remains blocked.
- The legacy resolver is used by the VTS weekday collector, whose current target planner selects standard monthly rows. No collector restart, master download, or new collection was performed.

## Remaining limits

Mini tick helper is not implemented and Mini remains excluded from S6/S9. Exact current Option Master, account tradability, 2026 calendar dates, API response field definitions/units, IV units, actual fees/margin/slippage and broker lifecycle are not verified. No Phase B, Live, REAL_VTS, real account, order API, credential, .env, scheduler, collector restart, or new collection was accessed.