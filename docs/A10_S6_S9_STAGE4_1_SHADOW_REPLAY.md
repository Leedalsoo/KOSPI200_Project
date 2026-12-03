# A10 Stage 4-1 — S6/S9 shadow replay (2026-12-03)

## 판정

**STAGE4_1_COMPLETE / VALIDATION_ONLY_PASS(scope=S6 reused No.1954 + S9 preserved-index anchored synthetic overlay) / NOT_READY_FOR_LIVE**

현재 Stage 1-D 후보 S6 → S9, 1전략·1계약 순차 검증 범위다. S6의 과거 단독 리플레이를 S9 증거로 승격하지 않고, S6는 No.1954 근거를 재사용하고 S9만 추가 검증했다.

## S6 재사용 근거

- Notion No.1954: `VALIDATION_ONLY_PASS(scope=synthetic_premium_overlay_full_lifecycle)`
- 59,475 events / 4 signals / 4 fills / 0 rejects / 0 runtime failures / final flat.
- Dataset SHA-256: `72a04ed4e148885d046b14b7b927562ffc09a9b3077542549f3daba277291b1a`
- Trace SHA-256: `fcffd4b5a3c3822ef6f5f8869c80cf23c1d158d14c98f90bc3017608f133a8f0`
- 원본 Raw, manifest, Master SHA는 아래 S9 source audit와 동일하다.

## S9 보존 데이터 감사

- 보존 WS Raw: 142,161 records; SHA-256 `e1267bfe1e6d0638044f395f43a6ada525423c1c18920369f3ee0707ba2d8a40`
- Raw manifest SHA-256: `572245f40603b001b4791f8b8283966a4de79e0ae6188b09a4ba61ecbbd53cc2`
- KIS Index Master ZIP SHA-256: `eb78597df59de187cb198b2c65ea50bd5e4892ac92d1e2cc4577c98598b9e3c7`
- H0UPCNT0: 23,333 records 중 종료 sentinel 1건 제외, 유효 KOSPI200 관측 23,332건. Payload hash mismatch 0, 시간 역전 0, 중복 sequence 0.
- H0IOASP0 option quote records 118,828건. H0IOCNT0 option execution records 0건.
- Master/raw code cross-check: CALL `B01612825`, PUT `C01612825`, strike 825.00. 계약 expiry 2026-12-10은 월물 달력 기반 합성 선택이며 공식 거래 가능 만기 확정이 아니다.
- Entry anchor: 2026-11-13 14:59:59.257051 KST, observed index 825.27. 15:00:00 signal overlay는 마지막 pre-entry index snapshot만 사용해 look-ahead를 피했다.
- 마지막 관측 index: 2026-11-13 15:30:30.858857 KST, 824.82. 공식 종가로 인증하지 않고 합성 previous-close proxy로만 사용했다.

## S9 replay 결과

각 시나리오 46,668 events, FAST/DETAILED 의미 동등성 PASS. 자연 신호 2건(진입·청산), routed 4, fills 4, rejects 0, runtime failures 0, fee ledger 4건/총 KRW 500, 최종 PositionLot 0 및 account positions empty.

| 시나리오 | Opening move | Exit reason | Gross PnL | Synthetic fees | Net PnL |
|---|---:|---|---:|---:|---:|
| Close insurance | +1.20% | CLOSE_INSURANCE | KRW 290,674.40 | KRW 500 | KRW 290,174.40 |
| Stop loss | +0.50% | STOP_LOSS | KRW 88,593.50 | KRW 500 | KRW 88,093.50 |

- Close-insurance detailed trace SHA-256: `928ba447a56e8b79d647d4e4e2e934e2b74ad926a817ffa6c0eea042bd8eda84`
- Stop-loss detailed trace SHA-256: `c8b11ff1ce00f2d3975d96561fbf82a5422b190e88294c5b023f7fb0655f6300`
- Close-insurance dataset SHA-256: 35335e923c02c2e1832cd82863ca613b2a45e1c315d960b6de69b5bd7a562ff9
- Stop-loss dataset SHA-256: 2d44a788adc47d9dc2a12c77899dd1393462d2c2d4fdb19577a1c0e8514606e9
- Manifest file hash is intentionally omitted from the final evidence because its temporary output path is run-specific; deterministic dataset SHA and detailed trace SHA are retained.

## 합성 보완과 한계

- 원본 H0UPCNT0 지수 관측을 사용하고, 옵션 bid/ask/mid/IV/Greeks는 deterministic synthetic overlay(`intrinsic + 5.0 point time value`, spread ±0.1)다.
- 15:30 최종 index tick 824.82는 official close가 아닌 proxy다. 다음 거래일 2026-11-16 09:00 open은 +1.20% / +0.50% 합성 시나리오다.
- Multiplier 100,000, fee KRW 125/fill, expiry/calendar, risk limits, account, slippage, margin, tradability 모두 합성 또는 미검증이다.
- 실제 옵션 execution record가 없으므로 quote/exec linkage, official ATM identity, official open/close는 검증하지 않았다.
- 이 결과는 pipeline/shadow replay 배관 검증이며 수익성·체결 가능성·Live readiness를 의미하지 않는다.

## 산출물

- Evidence JSON: `reports/synth/A10_S6_S9_STAGE4_1_SHADOW_REPLAY_20261203.json`
- Evidence SHA-256: `1f56b20593c7cb083ef0d897bba6b178625b41cac3a619532371821fbc981fc3`
- Reproducer: `reports/synth/A10_S6_S9_STAGE4_1_SHADOW_REPLAY_20261203.py`
- Reproducer SHA-256: `D1E6D7609F62AF7870459DE9DAE31AB7DF61B7605D4395225F27936CE8B08374`
- Temporary datasets/manifests/traces were removed after run; original Root raw files were read-only and unchanged.

## 다음 단계

Stage 4-2: clean isolated worktree에서 전체 pytest를 연속 2회 실행하고 두 번 모두 skip 0을 확인한다. 데이터 의존 테스트가 누락되면 No.1534/보존본 SHA 확인 후 임시 복사로 보완하며 원본은 수정하지 않는다.

No Live/REAL_VTS/실계좌/주문 API/collector restart/new collection/.env/token/scheduler/operating-setting 변경은 수행하지 않았다. Stage 6은 별도 승인만 가능하다.

