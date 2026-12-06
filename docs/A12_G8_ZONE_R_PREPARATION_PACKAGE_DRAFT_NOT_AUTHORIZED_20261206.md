# DRAFT / NOT AUTHORIZED TO EXECUTE

# A12 G-8 — Zone R Preparation Package (2026-12-06 KST)

Planning documentation only. It does not grant credentials, data collection, configuration changes, kill-switch operations, account queries or orders. Each Zone R step requires its own separate written Notion approval. No step below was executed.

## R-2 read-only market-data capture plan — DRAFT

**Start condition:** separate written R-1 approval and user-managed credential preparation. Credentials and `.env` remain user-only and must never be committed.

Proposed read-only sources, subject to confirmation against actual KIS entitlement/current specification:

- Option Master / listed contract board: all available option symbols and identity fields. Exact endpoint/TR mapping remains `PSB_UNVERIFIED` until official workbook and account entitlement are checked.
- REST option quote sample: `FHMIF10000000`, `/uapi/domestic-futureoption/v1/quotations/inquire-price`.
- WebSocket option trade sample: `H0IOCNT0`.
- WebSocket option orderbook sample: `H0IOASP0`.
- Underlying KOSPI200 daily open/previous close and official trading calendar from separately verified read-only sources.
- No order, amend, cancel, account mutation or execution endpoint in R-2. Account/position snapshot is deferred to R-4.

Proposed storage layout (not created): `data/phase_b_read_only/YYYYMMDD/<source>/`. Preserve raw bytes append-only. Manifest fields: relative path, SHA-256, byte size, record count, source/API/TR, contract identity, source timestamp, local receive timestamp, timezone, capture interval, schema version and tool version. Never normalize or overwrite raw originals. Derived parsing outputs stay separate and hash-linked to originals.

## R-3 comparison plan — DRAFT

Compare `Option Master ↔ Quote ↔ OrderBook ↔ Execution` by symbol, expiry, strike, call/put, multiplier, product family, bid/ask/last, tick, volume/depth, source time, receive time and payload hash. Compare each synthetic assumption to the G-5 golden register. Unknown/mismatched fields remain `PSB_UNVERIFIED`; no guessed conversion or fabricated value.

## R-4 read-only provider/account snapshot plan — DRAFT

Only after R-3: read-only account, position, pending-order and balance snapshots; capture actual fee/margin/tax schedules and provider order-state evidence. No submit, amend or cancel call. Preserve raw payloads/timestamps with the same SHA/manifest rules.

## R-5 account risk values — DRAFT

No default numeric value is authorized. Account capital, per-pair risk, daily/weekly/monthly limits and drawdown threshold remain `null` until the user writes each value and unit. Historical test values are not account policy.

## R-6 X2 / external-anchor rehearsal — DRAFT

Prerequisites: R-5 values supplied and separately approved test environment. Confirm external anchor is on an independent physical device or approved remote durable store; same-PC D:/E: copies do not satisfy this. In an isolated validation profile rehearse healthy ARMED state, synthetic trip, durable DB/anchor persistence, restart, blocked admission, read-only reconciliation and explicit human reset evidence. Do not disable/reset a production latch. No real order is needed.

## R-7 legal, tax and independent review — DRAFT

Obtain human/third-party review of G-7 and written legal/tax review. Confirm applicable tax treatment, fees, margin and product eligibility from current authoritative sources. ChatGPT self-review is not independent review.

## R-8 final validation and Go/No-Go — DRAFT

Require R-1 through R-7 complete, High defects = 0, all core actual identity/provider/account/cost fields verified, independent review complete, and backup/restore plus X2 anchor controls accepted. Any critical `PSB_UNVERIFIED` item means No-Go.

## R-9 one-pair order probe plan — DRAFT

**Not authorized.** Requires R-8 Go and separate written Notion approval explicitly stating R-9. Proposed scope only: S6, one pair, one contract per leg, no S9. Limit orders only; no market orders, averaging, pyramiding or automatic retry. User must set maximum price, maximum slippage, maximum premium and stop conditions in writing. If any bound is missing, do not probe.

Immediate stop conditions: identity/multiplier mismatch; stale or unaligned quote; duplicate order identity; unexpected quantity; reject/timeout/partial/late fill; missing/conflicting ACK; X2 trip; account-position mismatch; price or fee beyond the user-approved bound. Stop new entry and preserve raw events for reconciliation. No automated recovery/retry without its own authorization.

S9 requires its own separate written order authorization and is not included in this S6 probe. The 2026-12-06 S9 validation-only candidate approval is not order approval.

## R-10 pilot plan — DRAFT

Not authorized. Requires R-9 result review and separate written R-10 approval. No pilot quantity, capital or duration is assumed.

## Approval ledger

At preparation time, R-1 through R-10 are not authorized/executed. This draft must not be used as an operational runbook until each step's separate written approval is recorded.