SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 current governing status ? No.2015/2016 and final strategy matrix (2026-12-07)

- Governing decisions: No.2015 (S4 isolated synthetic activation; S5 D2-D8 user policy) and No.2016 (policy runner, regression and Stage 4 portfolio re-run). These supersede historical S4 DISABLED and S5 user-decision-pending statements. Historical checkpoint text is retained, not current policy.
- S4: enabled only in `ISOLATED_SYNTHETIC_VALIDATION`; `capital_gate_min=null`, `risk_limits_available=false`; shared/default/Production Runtime, REAL_VTS, Live and orders remain disabled. S4 is intentionally excluded from the shared portfolio by user scope.
- S5 D2-D8: user-approved for SYNTHETIC validation only; authoritative JSON `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json`. Not production calibration or authorization.
- Stage 4 shared synthetic portfolio: 8 active strategies, S4 isolated/excluded; peak reserve 3,997,766/5,000,000 KRW; gross 330,000; costs 15,750; net 314,250; max DD 303,000; 42 execution IDs; flat. `SYNTHETIC_ACCOUNT` only.

## Final strategy matrix

| Strategy | Required data | REAL_PRESERVED sufficiency / Stage 2-4 | SYNTHETIC Stage 2 | SYNTHETIC Stage 3 | SYNTHETIC Stage 4 | PnL sample verdict | Recommendation |
|---|---|---|---|---|---|---|---|
| S1 | synchronized option/underlying quote, IV/Greeks, depth, hedge/fill lineage | ??; `BLOCKED_DATA_INSUFFICIENT` | A8 R2 bounded lifecycle: 1 signal, 3 entry + 3 close fills | 27 cost cases; max RT cost 15,000 KRW | shared ledger | `PSB_UNVERIFIED` (<30 completed RT) | Continue synthetic; hold real |
| S2 | same-time CALL/PUT IV, same-session Master, event time, exact identity | disjoint REST/WS chain; `BLOCKED_U17` | 2,072 events, 1 signal, 4 entry fills; separate U18 1 stop-close scenario | 27 cost cases; max RT cost 20,000 KRW | shared ledger | `PSB_UNVERIFIED` (1/30 synthetic close scenarios; full replay 0 completed RT) | Hold real pending U17; continue synthetic |
| S3 | spread-leg quote/depth, underlying/futures basis, margin/cost | ??; `BLOCKED_DATA_INSUFFICIENT` | 486 basis/cash-proxy cases; no natural historical signal replay | 486 basis/cost cases (324 positive / 162 negative) | shared ledger | `PSB_UNVERIFIED` (no natural-signal sample) | Continue synthetic; hold real |
| S4 | official Greeks, option and hedge identity/multiplier, owned lots, fill/depth | ??; `BLOCKED_DATA_INSUFFICIENT` | isolated Greeks/hedge harness; 5 Mini-futures hedge close path; partial natural signal | isolated Greeks/hedge PnL and cost sensitivity | isolated only; excluded from shared runtime | `PSB_UNVERIFIED` (no 30 completed RT) | Continue isolated synthetic; hold real |
| S5 | official prior close/open, gap, option quote and policy | ??; `BLOCKED_DATA_INSUFFICIENT` | user-approved D2-D8 boundaries: 10+4+3+7+5+1 cases | 108 premium/cost cases | shared policy scenario | `PSB_UNVERIFIED` (boundary harness, not 30 RT) | Continue synthetic; hold real |
| S6 | exact option identity, executable depth, underlying/regime, fees/fills | ??; `BLOCKED_DATA_INSUFFICIENT` | 59,475 events, 4 signals, 4 fills, flat | 12 regime stress cases; reserve 607,266 KRW | shared ledger | `PSB_UNVERIFIED` (<30 completed RT) | Continue synthetic; hold real |
| S7 | weekly chain/expiry, quote/depth, underlying/IV, fee/fill | ??; `BLOCKED_DATA_INSUFFICIENT` | 6 signals, 8 fills, 0 rejects | 27 cost cases; max RT cost 10,000 KRW | shared ledger | `PSB_UNVERIFIED` (<30 completed RT) | Continue synthetic; hold real |
| S8 | monthly chain/regime/IV, depth, grouped fills/cost | ??; `BLOCKED_DATA_INSUFFICIENT` | NORMAL/HIGH_VOL, 216 events each, 2 fills each | 27 cost cases; max RT cost 10,000 KRW | shared ledger | `PSB_UNVERIFIED` (<30 completed RT) | Continue synthetic; hold real |
| S9 | official previous close/next open, paired options, same-date Master, multiplier | ??; `BLOCKED_DATA_INSUFFICIENT` | 23,332 index observations + two 46,668-event synthetic overlay branches; 4 fills each | 12 regime stress cases; reserve 1,040,500 KRW | shared ledger | `PSB_UNVERIFIED` (<30 completed RT) | Continue synthetic; hold real |

The 30-round-trip minimum is not met by synthetic samples and is not waived. Synthetic scenario counts are not market observations and cannot be used as REAL performance, signal-accuracy, or profitability evidence.

## Remaining evidence limitations

- Broker execution/fill identity: 0. Public market prints and synthetic execution fixtures are not account fills.
- Continuous real depth/queue position: not established; 323 preserved H0IOASP0 snapshots are sparse observations only; accepted depth quantities are synthetic.
- U17: REST/WS contract sets disjoint (0/26 exact overlap); same-session Master and underlying anchor provenance unresolved; event-time/timezone and IV units unresolved.
- Fees/tax/margin: public fee and exchange-rule references exist, but user's actual account fee schedule, collateral and margin values remain unknown.
- S4: actual owned option lot/official Greeks/hedge fill evidence absent; isolated synthetic enablement does not enable shared runtime.
- S9: official prior-close/next-open lineage and actual multiplier mapping absent.
- Independent review not performed. Stage 5 is DRAFT only; Stage 7 separate written gate.

## Additional focused regression

- S4 isolated profile tests: 46 passed / 0 failed / 0 skipped.
- Combined S2/S4/S5 focused regression: 656 passed / 0 failed / 0 skipped (40.54s).
- These focused runs are supplemental; the full repository pytest result remains 2,134 passed / 0 failed / 0 errors / 0 skipped (240.66s). No source code changed in this follow-up.

## Stage 5 readiness

`docs/A14_STAGE5_REAL_VTS_PREPARATION_DRAFT_20261206.md` is updated from public KIS documentation. KIS REST sample includes demo order TR `VTTO1101U`, but public WS H0IOCNT0/H0IOASP0 are live-account-only/mock-unsupported; separate H0IFCNI0 order/fill notice supports real and mock. No authentication, API request, account lookup, or order was performed. Stage 5 remains `DRAFT / NOT AUTHORIZED TO EXECUTE`.

## Final safety and conclusion

`live_api_enabled=false`; `real_vts_api_enabled=false`; `order_submission_enabled=false`; `new_api_calls=false`; `new_collection=false`; `credentials_or_env_accessed=false`; `scheduler_executed=false`; `operational_config_mutated=false`; account capital/risk `null`; `new_pairs_allowed=0`. Standard multiplier 250,000 KRW; Mini 50,000 KRW; S9 100,000 remains synthetic fixture only.

1~4?6??? ??? ??? Stage 6 ???? ??? ???? ??. 5?7??? ??? ?? ?? ??. ?? ?? ??, ??? ??, ???? ??? ?????? ??? ???? ???. ?? ??? ?? ??? ?? ??? ???? ???. ??? ?? ??: `NOT_READY_FOR_LIVE`.
