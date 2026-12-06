# A12 G-5 — Synthetic Assumption Audit (2026-12-06 KST)

## Verdict and use boundary
`PLUMBING_ONLY`. This is the golden comparison register for a future separately approved read-only capture. Numeric values below are fixtures or software defaults, not live market/account truth. None may populate user account settings. Account capital/risk remains `null`, fail-closed, and new entries remain 0 pairs.

## Assumption register

| Assumption | Current synthetic/software value and source | Future real-data verification | Permitted before verification |
|---|---|---|---|
| S9 multiplier | `100000` KRW/point in `config/validation_only/track9_independent_synthetic_contract_profile.json`; explicitly arbitrary synthetic scale | Match official Option Master product family, symbol, expiry, type, strike and multiplier to KRX/KIS product definition | Manifest-bound S9 fixture only; never standard/Mini authority |
| Standard/Mini multiplier | 250,000 / 50,000 from KRX public pages | Confirm actual master row and product family | Public-rule crosswalk only; no broker tradability inferred |
| S9 synthetic capital/risk | initial capital 10,000,000; max premium/loss 5,000,000; one concurrent group; one contract/leg; max quote age 5s | Compare user-entered values with read-only account snapshot, margin and approved risk policy after R1-R5 | Fixture only; never write into account config; live values stay null |
| S9 fee | zero KRW/contract (`SYNTHETIC_ZERO_FEE_ASSUMPTION`) | Obtain account-specific brokerage/exchange/clearing schedule and reconcile actual fills | Zero-fee scenario only; no net-PnL claim |
| Track2 fee/slippage | 1,000 KRW/leg; one tick/leg; synthetic tick 0.05 in Track2 profiles | Compare raw order/fill price to executable bid/ask and actual fee ledger | Track2 fixture only; do not transfer to S6/S9 |
| Track6 fee/slippage/margin/tax | Entry + conservative exit fee reserve included; slippage, margin and tax explicitly false/unmodeled | Verify account fee statement, exchange/clearing charges, margin, taxes and fill-vs-quote slippage | Reserve projection only; unmodeled items remain unknown, not zero |
| Historical S6 risk stress fixture | CP36 used 0.5% pair, 2% daily, 5% weekly, 1% concurrent and 10% drawdown values in synthetic boundary tests | User must explicitly enter account values and unit; compare with read-only account equity and approved policy | Historical synthetic test values only; current account policy remains null |
| Generic virtual latency/spread | `latency_ms=50`, `base_spread=0.05`, slippage multiplier 1.0, fee multiplier 1.0, volatility scale 1.0, option quote quantity 100 | Capture provider receive, broker ACK and execution times, quote depth and actual queue/fill records | Generic virtual defaults only; not broker SLA or executable depth |
| S9 timeout/retry | Historical A10 decision-card draft describes 5-minute timeout/cancel confirmation and 5-minute wait before retry; current S9 runtime timing is not established by CP48 | Verify actual timeout/retry configuration and compare ACK/cancel/fill timestamps after approved read-only/probe phases | Draft assumption only; not an operational or verified runtime value |
| S9 entry/opening trigger/partial recovery | Entry evaluation 15:00 KST; absolute next-session opening move threshold 1.00%; policy reads previous official close and next-session official open; partial open lots use OVERNIGHT_INSURANCE_PARTIAL recovery | Verify KST session/calendar, official previous close and next-session open source, and actual partial-fill quantities against read-only records | Manifest-bound synthetic validation only; S9 spec v0.3 remains DRAFT; no official open/close evidence |
| IV units | `synthetic_runtime_sources.py` generates decimal-fraction values around 0.18/0.20; another provider path assumes KIS percentage points then divides by 100; isolated fixtures include values such as 24.5 | Capture same contract/time from raw REST and WS, retain raw bytes, verify official schema and round-trip canonical conversion | Preserve source-specific units; no global conversion or PnL/strategy claim |
| Response scale / field map | H0IOCNT0 comparison tool uses a 58-field record layout and IV field index 33; numeric fields parsed as Decimal | Retain raw frames; compare REST/WS and adapter by exact instrument/time; verify units/precision against official schema | Raw fixture comparison only; no `/100`, `*100` or guessed scaling |
| Quote age/spread | Track2 profiles: max age 5s, max spread 0.20, tick 0.05; S9 profile: max quote age 5s | Pair raw quote with source/receipt times, identity, bid/ask and sequence | Existing explicit synthetic profiles only |
| Mark/fill price | Some virtual marks use bid/ask midpoint; executable-side models use BUY ask / SELL bid | Compare actual fill to contemporaneous executable ask for BUY / bid for SELL; preserve partial fills and fees | Synthetic ledger projection only; midpoint is not a fill |
| Open/previous close | Virtual provider fallback uses first replay tick / preceding replay tick; synthetic source may set open to first spot and previous close to spot minus configured gap | Capture official KRX/KIS underlying daily open/previous close with trading date, timestamp, source and calendar alignment | Manifest-bound scenario only; never label synthetic values official |
| Next-session open | S9 replay supplies synthetic next-session opening value | Compare to official next-session underlying open and verified calendar | Synthetic replay only |
| Trading calendar / DTE | Some fixtures use `SyntheticTradingCalendar` or weekday-only DTE | Obtain official KRX calendar and actual expiry/holiday adjustment rows | No production expiry calculation; explicit synthetic dates only |
| Contract chain / strike | Synthetic Option Master/candidate fixture supplies symbol, expiry, type and strike | Compare each candidate to captured authoritative Option Master and quote identity | No strike-grid generation; synthetic IDs only |
| Late fill / cancel race | Virtual broker and S9 tests inject deterministic partial/cancel/retry/late-fill events | Capture provider ACK, cancel ACK, each execution ID/quantity/time, final order state and account-position reconciliation | Synthetic state-machine proof only; broker semantics `PSB_UNVERIFIED` |
| Market path / volatility regime | Derived scenario manifest supplies underlying path, spread, quote/depth proxies and regime | Compare manifest rows with raw source hashes and time-aligned official observations | Deterministic replay only; no extrapolation to real distributions |

## Explicit validation rules

1. Preserve raw originals; never overwrite, normalize in place or delete source evidence.
2. Future captures retain raw payload, instrument identity, source time, receive time, timezone, endpoint/TR, schema version, source name, file hash and manifest.
3. Reconcile `Option Master ↔ Quote ↔ OrderBook ↔ Execution` by symbol, expiry, strike, call/put, multiplier, source/receive time, payload hash and execution-fill lineage.
4. Do not infer IV units, response scale, calendar, open/close authority, fees, margin, tax, slippage or late-fill semantics from synthetic values.
5. Compare mismatches only after separately approved read-only capture. Code changes require RED reproduction, source fix, regression and fast-forward publication.
6. Synthetic output is never real execution, profitability, provider proof or Live-readiness evidence.

## Golden status
All rows remain `PLUMBING_ONLY` until matched to authoritative captured evidence. Future verification procedures are Zone R tasks and are not authorized by this audit. Overall `NOT_READY_FOR_LIVE`.