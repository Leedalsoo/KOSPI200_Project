# A23 Stage 12 - Control Tower strategy evidence and Virtual Synthetic Runtime Feed UI (2026-12-29)

## Verdict

`CONTROL_TOWER_STAGE12_PER_STRATEGY_EVIDENCE_UI_PASS_SYNTHETIC_ONLY`

The existing Control Tower HTML/CSS/JavaScript UI now displays report-backed per-strategy Runtime evidence and exposes an explicit, single-strategy Virtual Synthetic Runtime feed. No portfolio dashboard was added.

## Per-strategy evidence panel

- Read model: `application/a23_stage12_runtime_evidence_read_model.py`.
- Endpoint: `GET /api/validation/stage12-runtime`.
- Stage12 standalone common-market reports: S2/S4/S6/S7/S8/S9.
- Historical Stage9 standalone synthetic Runtime evidence only: S3/S5. These are not Stage12 common-market passes.
- S1: No.1920 signal-only / execution-disabled policy.
- The read model computes SHA-256 and compares the working report with its committed Git HEAD blob. Missing, changed, or invalid evidence is not marked PASS.
- S8 remains blocked by the existing 2,300,000 KRW validation premium cap. S6 retains one fail-closed blocked group.
- The legacy ValidationRegistry remains `STALE` because its generated HEAD predates the current implementation. This panel does not rewrite or certify the legacy registry.

## Virtual Synthetic Runtime Feed

- Endpoints: `GET /api/virtual-test` and `POST /api/virtual-test/action`.
- Connected to `VirtualTestController` and `RuntimeHub.on_tick`.
- Feed source: `VirtualMarketSimulatorRuntime.generate_tick_stream`, one synthetic session of 1,000 ticks, ScenarioEngine seed 42. Prices are `ASSUMED_SYNTHETIC`; instrument identity is sourced from Option Master; execution scope is Virtual Broker only.
- This is not the Stage12 three-month common-market dataset and not a Stage12 E2E result.
- Control Tower run creation is restricted to Virtual environment and exactly one strategy. Feed actions reject historical-store runs, non-Virtual sessions, zero/multiple selected strategies, stopped Runtime, and advance batches outside 1 to 100.
- Actions: ARM, START, PAUSE, RESUME, NEXT_TICK, ADVANCE, SET_SCENARIO, and feed-local KILL_SWITCH.
- AUTO PLAY is opt-in and OFF by default. Intervals: 250/500/1,000/2,000 ms. Batch sizes: 1/10/25/50/100. PAUSE stops auto-play while manual stepping remains available. HALT FEED is local to this feed and is not the global kill switch.
- Live API smoke: default bootstrap run was READY with zero selected strategies; ARM correctly returned HTTP 400 until a one-strategy run is created. No feed tick was advanced and no order was submitted during verification.

## Synthetic preview distinction

The existing Synthetic Event Replay Preview remains a separate, deterministic, in-memory, read-only 13-event `ASSUMED_SYNTHETIC` preview. It is not the Virtual Runtime tick stream and not an end-to-end strategy execution result.

## Verification

- Control Tower + Virtual feed tests: **30 passed**.
- `/api/validation/stage12-runtime`: **9 strategy rows**.
- `/api/virtual-test`: **READY**, zero selected strategies; ARM returned expected HTTP **400**.
- Synthetic preview: **13 events**, `ASSUMED_SYNTHETIC`, read-only.
- Local UI: HTTP **200**; feed controls present.
- Node syntax, changed-file compileall, Ruff F63/F7/F82, and `git diff --check`: **PASS**.
- My_Playwright screenshot/visual inspection: **NOT VERIFIED** because the browser connection was unavailable.
- Full repository pytest: **NOT RUN**.

## Safety and scope

No tick was advanced during verification and no order was submitted. No KIS API, REAL_VTS, Live account, or real order was used. Paper/Live tabs remain disabled/read-only. All-nine Runtime, cross-strategy margin contention, capital sweep, minimum capital, and strategy ranking remain NOT RUN. Overall status: `SYNTHETIC / NOT_READY_FOR_LIVE`.

## Git

- Implementation commit: `13c2d957238358997f5c81c2df8237b725abe5fa`.
- Branch: `Project200`; push to `origin/Project200` verified.
