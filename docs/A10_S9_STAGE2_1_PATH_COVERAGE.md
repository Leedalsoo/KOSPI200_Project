# A10 Stage 2-1 — S9 candidate path coverage (2026-12-02)

- Canonical scope: Stage 1-D user decision, S6 then S9; S9 is independently validated. Current decision is the independent overnight ATM PUT + ATM CALL BUY/BUY strategy, 15:00 KST entry, nearest tradable standard expiry, same-strike pair, and next-session official-open vs previous official-close absolute move threshold of 1.00%. Both legs close when the threshold is met; both held legs stop-loss close below it. S1 linkage, OTM PUT, trailing-profit logic and SELL entry are not part of current S9.
- This document is a coverage inventory, not a new execution, source-code certification, or Live-readiness statement. All cited S9 E2E reports are manifest-bound SYNTHETIC validation-only. Existing evidence is reused; no test was rerun in Stage 2-1.

## Candidate × path matrix

| Path cell | Existing evidence | Stage 2-1 result | Remaining gap / next owner |
|---|---|---|---|
| Natural signal / entry | No.1663; `S9_INDEPENDENT_ATM_OVERNIGHT_E2E_U22_CURRENT_20261120.json`; `track9_independent_policy.py` | PSB_PASS, synthetic only. Natural signal enters the independent pair path. | Official quote, session calendar and tradability provenance remain absent; recheck under Stage 2-2. |
| Mediation / StrategyHub / Decision | No.1663; No.1904–1905 | Existing natural StrategyHub callback and stale/duplicate terminal callback guards. | Process-local callback delivery fingerprint is not durable cross-process exactly-once. |
| Risk preflight | S9 report synthetic risk audit; `risk_profile.json` | Synthetic fixture allows Virtual only: max concurrent groups 1, gross premium/max loss KRW 5m, one contract per leg, quote age 5s. | Stage 1-C account risk values are null/fail-closed; fixture limits are not operating limits. |
| OMS / Router / Virtual execution | No.1663; No.1661; retry lifecycle tests | Normal path 4 routed / 4 filled; No.1661 defines 5m timeout → cancel confirmation → 5m wait → residual-only BUY retry. | Provider ACK/cancel semantics and broker-authoritative reconciliation are not proven. |
| Fill / retry / late fill | No.1903, No.1907–1911; No.1936–1938 | Synthetic regressions cover retry attempt identity, delayed-fill overfill rejection, fill fingerprint, mixed cumulative/canonical dedupe, pending report identity and quantity conservation. | No.1885 durable reservation source/restore, ownership, lease/fencing, durable outbox and restart ACK remain OPEN/UNAPPROVED. |
| PositionLot / PositionGroup | No.1663 normal, stop-loss, one-leg reject and restart reports | Normal/stop-loss paths finish with zero open lots. Restart restores 2 lots and closes them next session. One-leg rejection intentionally retains one PUT lot overnight; it is not FLAT. | No.1885 durable reservation recovery and authoritative account position reconciliation remain open. |
| Fee / PnL | Normal/stop-loss U22 reports | Gross synthetic PnL connected to VSSF account projection: +KRW 1,060,000 / -KRW 620,000. | E2E fee rows are 0.0 / assumed fees 0; fee-inclusive net PnL is NOT_PROVEN. |
| Exit rule | No.1661; `track9_independent_policy.py`; stop-loss report | Code policy uses official previous close vs next-session official open; abs move >=1% CLOSE_INSURANCE, below 1% STOP_LOSS. | Official source fields are missing in fixture; no real official open/close, calendar or tick certification. |
| Flat / terminal state | No.1663 normal, stop-loss and restart; No.1449 one-leg rejection | Flat confirmed for paired normal/stop-loss/restart examples. Partial one-leg hold is the explicit exception; next-day held-leg close is separately exercised. | No external broker terminal-close/ACK proof. |
| Trace / parity | U22 normal and stop-loss reports | Stop-loss report records FAST/DETAILED equivalence and connected detailed trace. Normal FAST report has trace disabled by mode. | Do not claim trace parity for every scenario; fill trace coverage gaps in Stage 2-2 if not already evidenced. |
| Strategy spec / SSOT consistency | No.1661 current user decision vs `strategy_9_event_overnight_insurance_spec_v0.2.md` | **MISMATCH FOUND (documentation only).** v0.2 is explicitly DRAFT / NOT APPROVED and describes 15:10, trailing logic and unresolved opening semantics; it is not the controlling P0 decision. | Stage 2-4 must reconcile active spec/code/SSOT to No.1661 and current A10; preserve v0.2 as historical draft, do not use it as acceptance authority. |

## Evidence integrity / source status

- Project200 live `origin/Project200` at audit: `0696ea14373b44924b50ace2efdeb00a28bacd85` (confirmed with `git ls-remote`). This is newer than the stale HEAD `8807b67` cited in the original 2026-11-30 A10 text.
- Root checkout remains `d21f6ab3450b58f03627feee05455cef1afd1cf6`, 204 dirty/untracked entries preserved. No Root reset, stash, clean, fast-forward or file mutation.
- Four current U22 S9 E2E JSON artifacts and their `.sha256` sidecars matched byte-for-byte:
  - normal: `C09BA9FD8A8A8B5BA595FFB9712490D5DF46A7E6883E5DC2A0A7C3254A12CAE9`
  - stop-loss: `39724BC60EDFB3AD7AD35F31B63C0BDC6790684C0C2D140BA142469C6AB1840B`
  - one-leg reject: `1093CF1037461437F19DD9934C4240051F37BF2415B1C26082604DEEE49D97B7`
  - restart: `F2F6B5D77EC72C1FF8BC99A9F0B5D5AC6A4B1DDE144073B89576B214F46BBFA2`
- The existing S9 spec v0.2 is an older draft; the controlling strategy definition is the latest user decision in No.1661, later reaffirmed in A10 Stage 1-D. No source-code defect was established in this read-only coverage stage.

## Stage 2-1 decision

**COVERAGE_MATRIX_COMPLETE / S9_ACCEPTANCE_PARTIAL / VALIDATION_ONLY_SCOPE.** Existing S9 path cells are linked to evidence; the remaining gaps above are explicit. No.1663 and later S9 fault/replay results are reused, not repeated. Stage 2-2 is the next stage; it must fill only the remaining candidate-path gaps with natural signals and preserved/manifest-bound synthetic inputs. Stage 2-4 owns the specification reconciliation. No Live, REAL_VTS, real account, order/provider API, collector restart, new collection, `.env`, token cache, scheduler or operating-setting change was performed.
## Stage 2-2 completion — natural-signal fee/PnL and source audit (No.1979)

**PSB_PASS(validation-only; bounded S9 natural-signal path) / S9_ACCEPTANCE_PARTIAL.** S6 Stage 2-2 is already `PSB_PASS(validation-only)` in No.1940. S9 natural-signal evidence now covers the remaining fee-inclusive PnL and FAST/DETAILED parity gap.

- Natural S9 runtime scenario: 4 events, 2 signals, 4 routed / 4 filled / 0 rejected; strategy state `OVERNIGHT_INSURANCE_CLOSED`; open lots 0; account positions `{}`.
- Synthetic fee assumption: KRW 125 per execution fill x 4 = KRW 500. Gross PnL -KRW 620,000; fee-inclusive net PnL -KRW 620,500. FAST and DETAILED outputs and the detailed `replay_finished` trace agree.
- Defect D-030: runner `net_pnl` omitted account-balance fee debits. Reproduced before fix; fixed in `environments/high_speed/virtual_runtime_replay.py`. Code commit `db3006fb83521ec81599203c665c156e2511fb9a`.
- Regression: S9 focused 74 passed; `tests/validation_only` 179 passed; shared StrategyHub 15 passed after 63 preserved R10 dataset files and the KRX anchor were SHA-verified, temporarily restored to the isolated worktree, and removed after the run. Ruff/compileall/diff-check PASS.
- Fee/PnL artifact SHA-256 `13414D776469CE50FEA0B9D34BDC439F071D1188E01D14CAAAFBCBBF27A15577`; DETAILED trace SHA-256 `f18443aa6cb747fa56a9835b5085d13bdaaa1438eed402656a30898d24bd0df7`.
- No.1534 original-source audit: 2026-11-06/09 raw includes H0IOASP0 + H0UPCNT0, no H0IOCNT0 fills. On 11-06 at 15:00, nearest 790 strike had no same-strike PUT/CALL quote pair; only a complete 800 pair was present. 11-09 had a 790 pair but is not the entry date. H0IOASP0 source time is unverified, KIS Master multiplier is absent, and sampled expiry cache did not contain the 11-06 pair. Therefore raw inputs were retained as audit evidence, not promoted to execution truth; manifest-bound synthetic data remains the complete E2E input.
- Detailed fee report: `docs/A10_S9_STAGE2_2_FEE_RECONCILIATION.md`; source audit: `reports/synth/A10_S9_STAGE2_2_PRESERVED_SOURCE_AUDIT_20261202.json` (SHA-256 `9B100320E74EDC74274623FF210592A3357C0499ECA7D90BB5C6C10F6B42E2AB`).

### Remaining boundaries after Stage 2-2

- Stage 2-2 candidate natural-signal criterion: S6 (No.1940) and S9 (No.1979) both `PSB_PASS(validation-only)`.
- Overall S9 acceptance remains PARTIAL: official KIS identity/multiplier/tick/tradability/quote timestamp/calendar/official close-open, account-specific fees/margin, Stage 1-C risk values, No.1885 durable reservation restore/ownership/lease/fencing/outbox/broker ACK, external provider terminal-close/ACK and S9 spec reconciliation remain OPEN.
- Next: Stage 2-4 spec/code/SSOT alignment to No.1661. Stage 2-3 is N/A because S5 is not in the Stage 1-D candidate set. Stage 2-5 allocator decisions still depend on 1-C; no operating values are inferred.
- No Live/REAL_VTS/real account/order/provider API/new collection/collector restart/.env/token cache/scheduler/operating-setting changes. Root remains at `d21f6ab3450b58f03627feee05455cef1afd1cf6` with 204 dirty/untracked entries preserved.