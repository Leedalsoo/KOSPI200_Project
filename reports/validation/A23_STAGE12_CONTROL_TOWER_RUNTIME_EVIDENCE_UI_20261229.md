# A23 Stage 12 — Control Tower per-strategy Runtime evidence UI (2026-12-29)

## Verdict

`CONTROL_TOWER_STAGE12_PER_STRATEGY_EVIDENCE_UI_PASS_SYNTHETIC_ONLY`

The existing Control Tower HTML/CSS/JavaScript UI now displays a read-only, Git-HEAD-matched report evidence per-strategy Runtime evidence table in the Validation Evidence tab. This is not a combined S1-S9 portfolio result.

## Implementation

- New read model: `application/a23_stage12_runtime_evidence_read_model.py`.
- New endpoint: `GET /api/validation/stage12-runtime`.
- UI: `interfaces/control_tower/web/index.html`, `app.js`, `style.css`.
- The endpoint reads Stage12 JSON reports, computes SHA-256 for each report and compares the working file with the committed Git HEAD blob, and exposes the current Git HEAD. Missing/invalid reports are returned as `EVIDENCE_UNAVAILABLE`.
- Nine rows: S2/S4/S6/S7/S8/S9 Stage12 standalone evidence; S3/S5 historical Stage9 standalone synthetic Runtime evidence; S1 No.1920 signal-only/execution-disabled policy.

## Important distinctions

- S6 has one policy-blocked group; the existing 622,500 KRW validation premium cap was not relaxed.
- S8 natural signal was blocked by the existing 2,300,000 KRW validation premium cap before order submission.
- S3/S5 results are Stage9 historical evidence only, not Stage12 common-market passes.
- The legacy ValidationRegistry read model remains `STALE` because its generated HEAD predates the current implementation. This UI change does not rewrite or certify that registry.
- No portfolio dashboard was added. All-nine Runtime, cross-strategy margin contention, capital sweep, minimum capital and strategy ranking remain NOT RUN.

## Verification

- Control Tower tests: **19 passed**.
- `GET /api/validation/stage12-runtime`: **9 strategy rows**.
- Synthetic preview: **13 deterministic events**, `ASSUMED_SYNTHETIC`, read-only.
- Local UI: HTTP **200**.
- Node syntax check, changed-file compileall, Ruff F63/F7/F82 and `git diff --check`: **PASS**.
- My_Playwright screenshot/visual inspection: **NOT VERIFIED** because the browser connection was unavailable.
- Full repository pytest: **NOT RUN**.

## Safety

No KIS API, REAL_VTS, Live account, or real order was used. Paper/Live tabs and panic-halt action remain disabled/read-only. Overall status: `SYNTHETIC / NOT_READY_FOR_LIVE`.

## Git

- Implementation commit: `09275d2728a63e875ffe75d2c79c9af8f169c6e1`
- Branch: `Project200`; push to `origin/Project200` verified.
