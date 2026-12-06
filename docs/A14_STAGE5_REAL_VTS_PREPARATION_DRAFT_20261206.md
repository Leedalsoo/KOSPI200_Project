# A14 Stage 5 ? REAL_VTS preparation draft

Status: `DRAFT / NOT AUTHORIZED TO EXECUTE`
Scope: documentation and static endpoint inventory only. No authentication, API request, account lookup, REAL_VTS order, credential or `.env` access was performed.

## 1. Publicly documented endpoint inventory

| Function | API path / public sample | Notes |
|---|---|---|
| Option/futures quote | `/uapi/domestic-futureoption/v1/quotations/inquire-price` | Public KIS example supports `env_dv=demo` for REST query. Contract/product identity must be reconciled to same-session Master. |
| Orderbook | `/uapi/domestic-futureoption/v1/quotations/inquire-asking-price` | REST top-of-book/levels; timestamp and quantity semantics must be verified in response schema. |
| Intraday chart | `/uapi/domestic-futureoption/v1/quotations/inquire-time-fuopchartprice` | Context only; not a substitute for event-level tick/quote stream. |
| Orderable quantity | `/uapi/domestic-futureoption/v1/trading/inquire-psbl-order` | Official sample distinguishes `real` and `demo`; account scope remains gated. |
| Order submission | `/uapi/domestic-futureoption/v1/trading/order` | Public KIS example uses `env_dv=demo`, daytime demo TR `VTTO1101U`. Documented capability is not authorization to call it. |
| Order/fill history | `/uapi/domestic-futureoption/v1/trading/inquire-ccnl` | Use only after approval; reconcile order number, execution ID, quantity, price and event time. |
| Balance/positions | `/uapi/domestic-futureoption/v1/trading/inquire-balance` | Read-only account query is still Zone C and requires separate approval. |
| Amend/cancel | `/uapi/domestic-futureoption/v1/trading/order-rvsecncl` | Ambiguous cancel state must be reconciled before any retry. |
| Real-time order/fill notice | WS `H0IFCNI0` | Public KIS sample states order acceptance, fills, amend/cancel state changes; real and mock supported. Simulator notices remain simulator evidence only. |
| WS option trade / orderbook | `H0IOCNT0` / `H0IOASP0` | Public KIS WS sample marks these as live-account-only / mock unsupported. Do not assume REAL_VTS provides them. |
| Option Master | KIS official product master files / `stocks_info` parsing reference | Require same-session authoritative snapshot, market date, file hash and exact option identity. No unauthoritative alias promotion. |

Public references:
- KIS Open Trading API repository: https://github.com/koreainvestment/open-trading-api
- Domestic futures/options order example (demo `VTTO1101U`): https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_futureoption/order/order.py
- Domestic futures/options API catalogue: https://github.com/koreainvestment/open-trading-api/blob/main/MCP/Kis%20Trading%20MCP/configs/domestic_futureoption.json
- WS example / supported feed notes: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions_ws.py

## 2. Planned preservation layout (not created or populated)

`data/zone_c/stage5_real_vts/YYYYMMDD/`

- `raw/rest/` and `raw/ws/`: byte-preserved response/frame files, append-only.
- `master/`: same-session Option Master source file, original archive, SHA-256 and parser version.
- `canonical/`: deterministic derived records only; never overwrite Raw.
- `manifest.json`: collection ID, market date, endpoint/TR/subscription ID, `env=demo`, masked account scope, request/response timestamps, timezone, schema/code commit, source filename, byte count, row/frame count, SHA-256, parser version and quality verdict.
- Every file receives SHA-256; manifest is written atomically after verification. No deletion or in-place correction; corrections are additive new versions.
- Credentials and tokens are never written to Raw, logs, manifests or reports.

## 3. Stage 5 execution boundary ? only after explicit Notion approval

- Before any action, confirm user has recorded the exact phrase `5?? ??` in Notion. This draft itself is not approval.
- First permitted scope after approval: read-only capability/contract/quote checks. Order path remains disabled until a separately approved order sub-step; do not infer it from a general Stage 5 approval.
- If a later order sub-step is explicitly authorized: hard cap 1 contract per order, one outstanding order per contract/strategy, limit order only, no automatic retry, no overnight position, no S4 shared runtime, S9 held, and account capital/risk limits remain null until user supplies them.
- Stop immediately on unexpected environment/account identifier, contract/master mismatch, quote age >2 seconds, missing/zero/invalid depth, spread/mid >10%, stale event time, duplicate/conflicting execution ID, unknown order status, cancel/fill race, position mismatch, hash mismatch, or unexplained API response.
- Any ambiguous order/cancel/fill state enters `RECONCILIATION_REQUIRED`; no blind resubmit or automated recovery.
- After every authorized test, reconcile order requests, acknowledgements, executions, positions and cash; verify flatness; preserve all evidence and hashes.

## 4. Known mock limitations

- Public KIS WS sample identifies `H0IOCNT0` (index-option realtime conclusion) and `H0IOASP0` (index-option realtime quote) as live-account-only / mock unsupported. The separate `H0IFCNI0` order/fill notice is documented as supporting both real and mock. Thus REAL_VTS may test order/fill-notice state reconciliation, but cannot prove the actual option trade/orderbook feed used in U17 or S6/S9.
- REST demo examples establish documented demo API paths, not option-chain completeness, market-feed equivalence, realistic queue position, partial/late-fill fidelity, exchange matching priority, fees/margin equivalence or broker fill identity fidelity.
- `VTTO1101U` demonstrates a documented daytime demo order TR in the public sample; it does not guarantee this user's account/product eligibility or actual simulator behavior.
- Stage 5 fills are simulator evidence only, never REAL_PRESERVED market execution evidence.

## 5. Current safety state

`DRAFT / NOT AUTHORIZED TO EXECUTE`; `live_api_enabled=false`; `real_vts_api_enabled=false`; `order_submission_enabled=false`; `new_api_calls=false`; `credentials_or_env_accessed=false`; `operational_config_mutated=false`; account capital/risk null; `new_pairs_allowed=0`.

Stage 5 and Stage 7 remain separate approval gates. Overall `NOT_READY_FOR_LIVE`.
