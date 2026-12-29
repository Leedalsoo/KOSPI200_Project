# Control Tower UI

## 목적

4개 Environment를 하나의 Control Tower에서 선택·조작하되 UI가 Broker/VMS/VSSF/KIS를 직접 호출하지 않는다.

## 단일 제어 경로

```plain text
UI → ControlTowerRuntimeAPI → RuntimeController → EnvironmentHub → EnvironmentBundle → Standard Contracts/Core

Live production assembly: `LiveRuntimeLifecycleCoordinator` is the authoritative technical lifecycle owner. Live Control Tower status uses the same controller through `LiveControlTowerRuntimeAPI`; UI/application lifecycle input is carried by `LiveLifecycleCommand`, and adapter-level async serialization keeps concurrent start/stop/restart requests on one coordinator command sequence.
```

## 표시 범위

- Active Environment / Runtime lifecycle

- Market status 및 stale/freshness

- Account / Position / PnL / Orders

- Risk / Kill Switch

- Permission / Live approval / Credential readiness

- High-Speed speed multiplier / Scenario

- 오류 및 실행 중단 상태

## 기능

- Environment 선택

- Start / Stop / Restart

- 상태 조회

- Safety 상태 조회

- 실행 중인 Environment가 있을 때 이중 실행 방지

## Legacy 보존 원칙

기존 option_program/control 및 web_interface의 기능은 신규 View Model로 이전 가능한 항목을 먼저 매핑한다. 기존 UI는 Phase 14 reference tracing 전까지 삭제하지 않는다.

## Local server security boundary

The bundled `interfaces.control_tower.server` uses Python's single-threaded stdlib `HTTPServer` and defaults to `127.0.0.1:8080`. It is a **local development/test UI only**: it does not provide user authentication or production-grade request concurrency. Do not bind it to `0.0.0.0`, expose it to a LAN/public network, or use it as a production endpoint. A remotely accessible deployment requires an authenticated, hardened server boundary first. Importing `interfaces.control_tower.server` must not create the runtime; the Virtual bootstrap is initialized lazily when a request handler is instantiated.

## Synthetic event preview

The Virtual Market panel exposes a read-only `Synthetic Event Replay Preview`. It calls `GET /api/synthetic/preview` and reuses `verification.a23_synthetic_data_generator` with the configured optimistic, baseline, or stress assumptions and a deterministic seed. Rows and manifest are generated in memory; the endpoint does not write datasets, submit broker orders, or change Runtime state. Every response is marked `ASSUMED_SYNTHETIC` / `SYNTHETIC_VALIDATION_ONLY`; its manifest explicitly sets `performance_evidence=false` and `real_data_evidence=false`. This preview is a data/provenance inspection surface, not an end-to-end strategy execution simulator. Existing Runtime strategy validation remains separately represented by the Option Program and Validation Evidence panels.


## S4 synthetic lifecycle validation in the UI

The Virtual Market panel provides a dedicated action that runs the existing Stage 11 S4 shared-Standard-Runtime integration test in a separate pytest process. It exercises synthetic ATM CALL/PUT entry, natural MINI-futures hedge entry and unwind, and the 15:10 terminal liquidation. The UI displays JUnit properties emitted by the integration test, including final S4 open lots and pending legs. The run is limited to the fixed test node, uses a temporary directory under D-drive A23 Temp, and never invokes a real broker, KIS/API, REAL_VTS, or Live order path. The local Control Tower bootstrap also uses an empty in-memory Option Master and does not initialize the KIS production master. Concurrent duplicate runs fail closed.

## A23 Stage 12 per-strategy Runtime evidence

The Validation Evidence tab includes a read-only per-strategy evidence table backed by `GET /api/validation/stage12-runtime`. The application read model reads the Stage 12 JSON reports and compares each report SHA-256 with its committed Git HEAD blob at request time. It displays S2/S4/S6/S7/S8/S9 Stage 12 standalone results, S3/S5 historical Stage 9 results, and S1's signal-only/execution-disabled policy. Missing or invalid reports are shown as unavailable; the view does not infer success from absent data.

This is not a combined S1-S9 portfolio result. The UI must not add portfolio capital sweeps, minimum-capital claims, strategy rankings, or cross-strategy margin claims without a separately authorized and completed validation. The legacy validation registry can remain `STALE` until its own baseline is regenerated; the Stage 12 report view is an independent read-only evidence projection.

The Synthetic Event Replay Preview remains a 13-event, deterministic, in-memory, read-only `ASSUMED_SYNTHETIC` preview. It is not an end-to-end strategy Runtime execution result. Paper/Live tabs and panic-halt actions remain disabled in this validation-only UI.

## Virtual Synthetic Runtime Feed

The Run Control panel exposes a separate, opt-in synthetic feed connected to the active Virtual Runtime tick handler. Read state with `GET /api/virtual-test`; submit actions to `POST /api/virtual-test/action`. Actions are `ARM`, `START`, `PAUSE`, `RESUME`, `NEXT_TICK`, `ADVANCE`, `SET_SCENARIO`, and feed-local `KILL_SWITCH`. `ADVANCE` accepts 1 to 100 ticks.

Run creation from this UI accepts exactly one strategy and the Virtual environment only. Feed actions reject historical-store runs, non-Virtual sessions, zero/multiple strategies, and stopped Runtime. The feed is `VirtualMarketSimulatorRuntime.generate_tick_stream`, one synthetic session of 1,000 ticks using ScenarioEngine seed 42; prices are `ASSUMED_SYNTHETIC`, instrument identity comes from Option Master, and executions route only to Virtual Broker. This is not the Stage12 three-month common-market dataset.

AUTO PLAY is off by default and requires an explicit click. The UI selects batch sizes 1/10/25/50/100 and intervals 250/500/1,000/2,000 ms. PAUSE stops auto-play while allowing manual ADVANCE; HALT FEED stops only this feed and does not operate the global kill switch. No tick is advanced automatically on page load.
