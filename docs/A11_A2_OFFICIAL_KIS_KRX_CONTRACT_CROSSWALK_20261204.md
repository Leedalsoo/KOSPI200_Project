# A11 Phase A — A-2 공식 KIS/KRX 계약 기준 대조 (2026-12-04 KST)

## 판정

`A2-1: VALIDATION_ONLY_MULTIPLIER_RECONCILIATION_PASS_WITH_S9_SYNTHETIC_MISMATCH_EXPLICIT`

`A2-2: PARTIAL_PUBLIC_RULES_CROSSWALK_COMPLETE_API_ACCOUNT_FIELDS_UNVERIFIED`

`A2-3: FINDINGS_RECORDED_NO_PRODUCTION_DEFECT_REPRODUCED`

`NOT_READY_FOR_LIVE`

## 1. 승수 불일치 조사 (A-2-1)

| 항목 | 확인값 | 근거/코드 | 판정 |
|---|---:|---|---|
| KOSPI200 표준 옵션 | 250,000원/포인트 | KRX 상품명세, `contracts/kis_option_product_spec.py` | 공식 기준 확인 |
| Mini KOSPI200 옵션 | 50,000원/포인트 | KRX Mini 상품명세, 동일 코드 상수 | 공식 기준 확인 |
| S6 pair reserve/funding proxy | 607,266원 | No.2001, 표준 250,000 합성 fixture | Validation-only |
| S9 Stage 4-1 replay multiplier | 100,000원/포인트 | Stage 5/Shadow replay 보고서 | 합성값 |
| S9 synthetic profile multiplier | 100,000 | `config/validation_only/track9_independent_synthetic_contract_profile.json` | 임의 validation scale |

S9 profile에는 `provenance=SYNTHETIC`, `validation_only=true`, `multiplier_unit=SYNTHETIC_CURRENCY_PER_INDEX_POINT`가 명시되어 있다. `runtime_eligible`, `production_runtime_eligible`, KIS/REAL_VTS/Live/account API 및 order permission은 모두 false다. 시나리오의 `instrument_id`는 null이고 `instrument_identity_status=BLOCKED_IDENTITY_OWNER_UNRESOLVED`다.

따라서 100,000은 표준 또는 Mini 계약의 공식 승수라고 주장하는 값이 아니다. 실제 Option Master에서 S9 계약 계열/identity가 확인되기 전 임의로 250,000 또는 50,000으로 치환하지 않는다. 같은 PUT+CALL 프리미엄 합계 10.4포인트, 합성 수수료 reserve 500원이라는 비교 가정에서 S9 reserve 민감도는 100,000 기준 1,040,500원, 표준 250,000 반사실 계산 2,600,500원, Mini 50,000 반사실 계산 520,500원이다. 이 값들은 실제 S9 손실 한도나 증거금이 아니다.

**코드 조사 결과:** 표준/미니 공식 승수 함수는 250,000/50,000을 반환한다. S9 100,000은 명시적 validation-only profile/adapter와 synthetic replay에 한정된다. Production multiplier defect는 재현되지 않았다. S9 profile을 공식 profile로 승격하거나 기존 replay의 수치를 덮어쓰지 않았다.

## 2. 공식 공개 기준 대조표 (A-2-2)

확인 일자: 2026-12-04 KST. 공개 규격은 상품 수준의 기준이며 현재 계좌의 거래 가능성·브로커 응답 스키마를 증명하지 않는다.

| 필드 | KRX/KIS 공개 기준 | 현재 코드/데이터 대응 | 남은 확인 |
|---|---|---|---|
| 상품/계약 계열 | 표준 KOSPI200, Mini, 월물, 월요일/목요일 위클리 구분 | `kis_index_option_master_source.py`가 monthly/Thursday weekly/Monday weekly 및 STANDARD/MINI 계열 구분 | 현재 계좌의 전체 상장 Master 및 실거래 가능 상태는 API 필요 |
| 승수 | 표준 250,000; Mini 50,000 | 공식 상수 및 family resolver 존재; S9 synthetic profile은 100,000 | S9 실제 계약 identity 연결 후 재산정 |
| 표준 옵션 호가 단위 | 프리미엄 10 미만 0.01p; 10 이상 0.05p | `kis_option_price_tick()` 구현 | 실제 provider 호가 필드/가격단위 응답 대조 필요 |
| Mini 호가 단위 | 3p 미만 0.01p; 3~10p 미만 0.02p; 10p 이상 0.05p | S6/S9 후보는 STANDARD; Mini 전용 tick helper는 별도 확인 대상 | Mini는 이번 후보 범위 밖; 향후 후보 편입 시 추가 구현/검증 |
| 표준 월물 행사가격 간격 | 최근 3개 근월물 ±120p, 2.5p 간격; 4~8근월물 5p; 원월 3개 10p | 전략은 Master에 존재하는 strike 후보에서 선택; 별도 strike grid 생성은 하지 않음 | Master strike list와 상품별 interval의 날짜별 일치 검증은 API/스냅샷 필요 |
| 위클리 행사가격 간격 | ATM 기준 ±120p, 2.5p 간격 | Master parser가 product_series를 구분; S9 policy는 STANDARD 계열 중 가장 가까운 eligible expiry 선택 | 실제 series/expiry/contract identity의 Master 대조 필요 |
| 표준 월물 만기 | 결제월 두 번째 목요일; 휴일이면 직전 거래일 | `calculate_kis_monthly_option_expiry()`와 calendar port | 실제 KRX calendar snapshot/version과 특정 날짜 계약 대조 필요 |
| 위클리 만기 | 월요일/목요일 주간 만기; 2번째 목요일 월물 만기와 중복 위클리는 미상장; 휴일 이동 규칙 적용 | Master parser가 월/목 weekly series code 분리; S9는 Master expiry 사용 | exact contract expiry 및 휴장일은 최신 Master/calendar 필요 |
| 거래시간 | 정규 08:45~15:45; 최종거래일 15:20 종료; 야간 18:00~06:00 | S9는 정규장 진입/재시도, 야간 주문 없음 | 실제 계좌의 세션/거래 제한은 provider/account 필요 |
| 결제/행사 | 현금결제, European형 | 전략 exit는 실제 보유 lot을 닫는 validation path | provider의 실제 최종결제/잔고 반영은 API 필요 |
| 옵션 종목코드/만기/행사가/PUT-CALL | KIS Option Master와 KRX 상품 분류가 기준 | KIS Master parser 및 historical Master snapshot 사용 | 현재 시점의 authoritative Master, code mapping, tradability API 필요 |
| Quote/OrderBook/Execution 스키마 | 공개 상품 페이지로는 broker TR field schema와 timestamp semantics 확인 불가 | 보존 WS/REST field candidates와 validation parser 존재 | KIS developer API 문서 및 실제 조회 응답 필요; Phase B 전 API 호출 금지 |
| IV/Greeks 단위 | 공개 상품 규격에서 API 숫자 단위·연율화 기준 확인 불가 | 일부 raw 값/합성 Greeks는 source-native 또는 synthetic으로 분류 | 공식 field spec/실응답 필요; 임의 `/100`, `*100`, annualization 금지 |
| Official underlying close/open | S9 정책은 직전 공식 종가와 다음 거래일 공식 시가 사용 | 현재 scenario는 synthetic/proxy이며 official provenance 미확정 | 공식 원천 및 KIS/KRX 응답/타임스탬프 대조 필요 |
| 거래일/휴장일 | KRX 파생상품 거래일정/휴장일 공지 | KRX calendar files 및 calendar port 사용 | 날짜별 최신 공지·특별휴장/야간 세션 반영 여부 대조 필요 |
| 수수료/세금 | 공개 수수료표는 기본 안내; 실제 우대/계좌 유형별 요율은 상이 | 기존 validation fixture 및 공개 표 기준 일부 검증 | 사용자 계좌 유형/실제 체결 비용 필요 |
| 증거금 | 거래소/회원사 위험관리·계좌별 증거금 | 현재 reserve는 premium+fee funding proxy | 실계좌/브로커 증거금률 및 포지션별 산식 필요 |
| 슬리피지/시장충격 | 단일한 공식 상수 아님 | validation-only stress assumptions | 실호가/체결 기반 calibration 필요; API/계좌 검증 단계 |
| 주문 ACK/정정/취소/부분체결/late-fill/terminal-close | 상품 공개 페이지에서 broker provider semantics 확인 불가 | Virtual broker/validation-only adapters | B-3 실제 provider 조회·응답 검증 필요; 주문 API는 별도 승인 전 금지 |

### 공개 문서 간 strike-range 차이

- KRX 거래소 상품명세는 표준 월물 최근 3개 근월물 strike range를 ATM±120p/2.5p 간격, 위클리도 ATM±120p/2.5p 간격으로 표시한다.
- KIS 증권사 상품소개 페이지는 표준 월물 최근 3개 근월물 ATM±80p/2.5p, 위클리 ATM±40p/2.5p로 표시한다.
- 이는 동일 항목에 대한 공개 문서 간 불일치다. 거래소 원천인 KRX 공개 규격을 잠정 우선 기준으로 기록하되, 코드에서 strike grid를 생성하거나 ±80/±40/±120을 임의로 강제하지 않는다. 실제 상장 strike는 거래일별 KIS Option Master가 최종 입력이어야 한다.
- 이 문서 차이는 A11-F08로 추적한다. S6/S9의 현재 resolver는 Master에 실제 존재하는 strike를 선택하므로, 공개 strike-range 문서 차이만으로 production source defect를 주장하지 않는다.
## 3. A-2-3 불일치/미지원 결함 대장

| ID | 심각도/유형 | 관찰 | 조치/의존성 |
|---|---|---|---|
| A11-F01 | Medium / validation-only assumption | S9 shadow replay multiplier 100,000 is not current KRX standard; 100,000 was the pre-2012 standard value; current standard is 250,000 and Mini is 50,000 | Keep 100,000 fixture synthetic-only; recalculate PnL/reserve only after verified contract Master identity |
| A11-F02 | High / API 필요 | 현재 계좌의 exact option identity·expiry·strike·PUT/CALL·tradability 미확인 | B-2 조회 API/실 Master 필요 |
| A11-F03 | High / API 문서 필요 | Quote/OrderBook/Execution field schema, source-time/receive-time, freshness semantics 공식 대조 미완료 | KIS developer spec 및 B-2/B-3 실응답 필요 |
| A11-F04 | High / 출처 미확정 | S9 official underlying close/open provenance 미확정 | B-2에서 official source, session date, timestamp 대조 |
| A11-F05 | High / 계좌 기준 미확정 | IV unit, actual fees/tax, margin, slippage 및 account risk values 미확정 | B-2/B-4; 1-C는 null/fail-closed 유지 |
| A11-F06 | High / 사용자 승인 필요 | S9 spec v0.3는 A11 기준 DRAFT/USER REVIEW REQUIRED/NOT APPROVED FOR RUNTIME | A1c 미결 기본값으로 S9 보류, S6만 후보 |
| A11-F07 | CLOSED_FOR_A11_VALIDATION_RUNTIME | M-001 common cross-strategy admission lease is wired into the A11 S6-to-S9 validation-only runtime; second process fails closed | `4dc8f7336590743ae930ee39e34bdcdb911756ef`; generic production/provider runtime is not certified |

이 항목들은 현재 공식 외부 입력의 부재 또는 scope boundary다. A2 단계에서 Production source defect는 재현되지 않았으며, 합성 데이터를 공식 기준으로 승격하지 않았다.

## 4. A-2-4 수정 및 검증 원칙

- 공식 표준 승수 및 표준 tick/monthly expiry 구현과 공개 KRX 규격을 대조한다.
- S9의 100,000은 명시적으로 synthetic profile에만 유지한다. 실제 계약 family/identity가 확보되지 않은 상태에서 수치 치환은 금지한다.
- Mini tick과 계좌별 fee/margin은 현재 S6/S9 후보의 공식 입력으로 간주하지 않는다.
- API/계좌/provider 필드는 Phase B 승인 전 호출하지 않고 `UNVERIFIED / API_REQUIRED`로 남긴다.
- S6/S9 validation-only 범위에 한해 발견된 코드 결함이 있을 때만 test-first로 소스를 수정한다. 외부 기준 부재는 코드 임의 보정 사유가 아니다.

## 4-A. A-2 검증 실행 결과

- 신규 승수/프로필/민감도 테스트: 3 passed.
- KIS product spec, S9 contract adapter/durable store, S6 state store 포함 집중 회귀: 46 passed.
- 전체 저장소 회귀: **1,977 passed / 0 failed / 0 skipped** (145.46초).
- `py -m compileall -q contracts infrastructure/kis tests/environments/high_speed verification`: PASS.
- Ruff 신규 test/runner: PASS. `git diff --check`: PASS.
- 전체 pytest 최초 preflight는 격리 worktree에 registry 입력 97개가 없어 실패했다. No.1534/1535, No.1992, No.1991, `tests/data_registry.json`을 대조한 뒤 보존 source `Q25_A10_D024_FULLRUN_20261202_03` (HEAD `b6ed75833648acf210c1e81f50d154fdc3ce1d38`, clean)에서 97개를 개별 SHA-256 검증 후 임시 복사했다. 99/99 registry entries가 일치했고 기존 2개는 그대로 유지했다.
- 최종 전체 테스트 후 97개 임시 복사본을 다시 SHA 검증한 뒤 제거했다. 보존 source와 Root 원본은 수정하지 않았다. 현재 worktree에는 원래부터 있던 2개 registry 파일만 남아 있으며 모두 SHA 일치.
- 초기 병렬 실행 시도에서 SQLite fixture 파일 잠금 오류가 있었으나 해당 시도는 최종 증거로 사용하지 않았다. 데이터 복원 후 단일 pytest 프로세스 1회 실행 결과만 최종 판정에 사용했다.
- Production source defect는 재현되지 않아 Production strategy/Runtime/order source는 수정하지 않았다. 수정된 것은 새 validation-only test/runner의 import/정적 검사 문제뿐이다.
## 5. 공식 출처 (2026-12-04 조회)

1. KRX KOSPI200 옵션 상품명세: https://open.krx.co.kr/contents/OPN/01/01040202/OPN01040202.jsp
2. KRX Mini KOSPI200 옵션 상품명세: https://open.krx.co.kr/contents/OPN/01/01040205/OPN01040205.jsp
3. KRX Global KOSPI200 Options (monthly/weekly contract, multiplier, tick, trading hours, expiry): https://global.krx.co.kr/contents/GLB/02/0201/0201040202/GLB0201040202.jsp
4. KRX 휴장일/거래일정 조회: https://open.krx.co.kr/contents/MKD/01/0110/01100305/MKD01100305.jsp
5. KIS 국내 상품 안내: https://m.koreainvestment.com/main/bond/domestic/_static/TF03bd010100.jsp

## 6. 최종 안전 경계

이 대조는 공개 상품 규격과 코드 가정의 문서 기반 부분 검증이다. 현재 계좌의 거래 가능 계약, 실제 KIS 응답, broker ACK, 실수수료, 실증거금, 실체결·슬리피지 또는 수익성을 검증하지 않는다. Phase B 서면 승인 전 Live/REAL_VTS/실계좌/API/주문/신규 수집은 계속 금지한다. 최종 판정은 `NOT_READY_FOR_LIVE`다.

Evidence JSON SHA-256: 615e2d70325db4bba2b9ce243c376b511f384bd9d5aaba50dd8b04365a452c2e.


## A11 A-2 / A-3 superseding reconciliation (2026-12-05)

- **Historical multiplier chain:** KRX used 100,000 as the old standard KOSPI200 option multiplier before 2012; 500,000 was phased in from 2012-03-09 and applied to all contracts from 2012-06-15; on 2017-03-27 standard options were reduced from 500,000 to 250,000 and Mini from 100,000 to 50,000. Current KRX rule is 250,000 / 50,000. KIS English page still showing 100,000 is stale. The direct origin of the S9 fixture is not proven; it remains synthetic-only.
- **A11-F01** is a validation-only assumption/evidence limitation, not a production multiplier defect. The S9 synthetic adapter requires explicit synthetic provenance and denies production/KIS/REAL_VTS/account/order eligibility.
- **A11-F07 / M-001:** common cross-process admission lease is now acquired by the A11 S6?S9 validation-only runtime wrapper; second process fail-closed is tested. Closed for this wrapper only. Generic production runtime, broker-authoritative ownership, provider ACK and standalone S9 adapter use are not certified.
- **A11-F08:** remains open pending actual Option Master; code must use listed identities and never synthesize a strike grid.
- A-2-2 public spec review remains `PARTIAL_PUBLIC_SPEC_REVIEWED`; account/API field scales, IV units, fees, margin, slippage and open/close authority remain Phase B evidence.
- Final full pytest: **2,014 passed / 0 failed / 1 skipped**; the only skip is external real-KIS raw evidence. Ten No.1534 SHA-pinned inputs were temporarily copied and removed; 99/99 registry entries matched across worktree/preserved sources.
- A-3-4/A-3-5/A-3-6 code commit `4dc8f7336590743ae930ee39e34bdcdb911756ef` was non-force pushed to `origin/Project200` and remote HEAD verified.
- Overall `NOT_READY_FOR_LIVE` remains.

## A11 full-regression evidence update (2026-12-05 KST)

- The clean A11 worktree initially lacked 97 of 99 SHA-registry inputs. All 97 were restored temporarily from the D: backup and preserved `Q25_A10_D024_FULLRUN_20261202_03` source only after exact `tests/data_registry.json` SHA-256 matches. The 99/99 registry entries matched before the run; the 97 temporary copies were removed after the run. Root and preserved sources were not modified.
- Full regression: `2015 passed / 0 failed / 0 skipped` in 188.05 seconds. The historical `2026-10-02` KIS VTS raw JSONL and its manifests were included in the SHA-pinned restore; the test verified 87,741 records and the recorded file hash. This is historical VTS artifact consistency only, not Live, REAL_VTS, account, ACK, or provider-capability validation. No API call or new collection was made.
- This result supersedes the earlier one-skip report for the clean checkout. It does not change the Phase B boundary or `NOT_READY_FOR_LIVE` decision.
## A11 Phase A A-2-2 / A-2-3 current public-source update (2026-12-05 KST)

### Public sources checked

1. KIS domestic futures/options product guide: https://m.koreainvestment.com/main/bond/domestic/_static/TF03bd010100.jsp
2. KRX derivatives trading hours and night session: https://regulation.krx.co.kr/contents/RGL/03/03050100/RGL03050100T4.jsp
3. KRX annual derivatives calendar (2026 download option is present): https://open.krx.co.kr/contents/MKD/01/0110/01100303/MKD01100303.jsp
4. KIS official Open Trading API REST sample: https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_futureoption.json
5. KIS official WebSocket sample: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions_ws.py
6. KIS official index-option master archive URL (not downloaded in this validation): https://new.real.download.dws.co.kr/common/master/fo_idx_code_mts.mst.zip

### Updated field-by-field crosswalk

| Field | Public rule / official sample | Code comparison | Disposition |
|---|---|---|---|
| Standard option multiplier | 250,000 KRW per point | Core OptionMaster and product-spec helper use 250,000 | Public rule aligned; actual account master still unverified |
| Mini option multiplier | 50,000 KRW per point | Core OptionMaster/new master parser classify Mini; legacy resolver defect D-036 fixed | Public rule aligned; Mini remains outside S6/S9 scope |
| Standard option premium tick | Below 10 points: 0.01; 10 or more: 0.05 | kis_option_price_tick implements this standard schedule | Standard helper aligned |
| Mini option premium tick | Below 3: 0.01; 3 to below 10: 0.02; 10 or more: 0.05 | No Mini-specific tick helper found | OPEN: add before Mini is ever enabled |
| Monthly standard strikes | KIS guide: nearest 3 months ATM ±80 / 2.5 spacing; 4th-8th month ±120 / 5; far 3 months ±120 / 10 | Code selects listed strikes from Option Master; no grid generation | A11-F08 remains OPEN because KRX and KIS public strike-range pages differ; never synthesize a grid |
| Weekly standard strikes/expiry | KIS guide: ATM ±40 / 2.5; Monday and Thursday weekly expiries; same expiry as monthly series is not listed | New parser separates Monday/Thursday weekly series | Exact expiry and listed strikes still require current master/calendar evidence |
| Mini strikes | KIS guide: nearest 3 months ±80 / 2.5; 4th-6th month ±80 / 5 | No Mini runtime candidate | Documented only; not enabled |
| Monthly expiry | Second Thursday of settlement month; advance to preceding trading day if holiday | calculate_kis_monthly_option_expiry uses injected calendar | Rule implemented; exact current calendar version/date evidence still required |
| Regular session | 08:45-15:45; equity derivatives on final trading day 08:45-15:20 | Runtime time policy is validation-only | Public hours confirmed; account/product eligibility not confirmed |
| Night session | 18:00-next day 06:00; order acceptance begins 17:50 | Session-date attribution and exact holiday behavior still require calendar tests | Public hours confirmed; date-by-date calendar not yet validated |
| REST option quote | KIS sample: /uapi/domestic-futureoption/v1/quotations/inquire-price, TR FHMIF10000000; FID_COND_MRKT_DIV_CODE=O and option symbol input | Public sample establishes request path/inputs, not complete response schema | Exact response fields and units remain API-document-required |
| REST option orderbook | Public sample does not establish a definitive option-specific REST orderbook mapping | Do not infer support from futures examples | OPEN / API-document-required |
| WebSocket option orderbook | KIS sample TR H0IOASP0; five ask/bid levels and quantities | Adapter candidates exist in contracts/kis_option_market_ws_adapter.py | Field mapping candidate only; actual subscription/response not validated |
| WebSocket option trade | KIS sample TR H0IOCNT0; option symbol/time, price/OHLC, last quantity, cumulative volume/value, Greeks/IV fields | Existing parser maps raw fields; source-time/receive-time semantics remain unresolved | Field names partially crosswalked; live response not verified |
| IV/Greeks | KIS sample includes hts_ints_vltl; public sample does not establish scale/unit/annualization semantics | Current code preserves source-native decimal; no /100 or *100 inferred | OPEN / official field schema required |
| Open/close and settlement | KIS/KRX product guide specifies cash settlement and European exercise; price-field semantics require API docs | Current evidence includes synthetic/proxy paths | Official source field and timestamp required |
| Fees, margin, slippage | Public product guide does not determine account-specific discounted fees, margin, or realized slippage | Current reserves are synthetic/validation-only | Account/provider evidence required |
| 2026 holidays and exact expiries | KRX annual derivatives calendar page offers a 2026 download | No calendar file downloaded or date rows parsed in this phase | OPEN; no new collection or API call performed |

### A-2-3 code comparison and D-036

D-036 (Medium): infrastructure/kis/krx_kis_option_identity_resolver.py accepted KIS Mini type codes D/E but assigned the standard multiplier 250,000 to every parsed identity. The defect was reproduced RED with synthetic master rows: Mini expected 50,000, actual parser returned 250,000. The source now determines instrument_family from D/E and calls kis_option_contract_multiplier(family); it also stores product_series. Regression verifies standard 5/6 remain 250,000 and Mini D/E become 50,000.

- Test-first RED: 1 failed with actual 250,000 vs expected 50,000.
- After source fix: new parser test 1 passed; combined KIS master/WebSocket/product spec/Track6 option identity regression 53 passed / 0 failed / 0 skipped.
- compileall, changed/related Ruff F63/F7/F82, and diff-check PASS.
- The legacy resolver is called by kis_vts_weekday_collector, but the current weekday target planner selects STANDARD monthly rows. No collector restart, master download, or new collection was performed.
- Code commit a28ad5835c20474a72431f27e36d1206f0551de9 is pushed to work/q25-a12-strategy-validation-20261205 only. Project200 promotion remains withheld because the full-suite gate is still blocked.

### Remaining A-2 evidence

A-2-2 remains PARTIAL_PUBLIC_RULES_CROSSWALK_COMPLETE_API_ACCOUNT_FIELDS_UNVERIFIED. Required later evidence: current KIS master snapshot and hash, exact listed symbol/expiry/tradability, API response field schemas and units, official IV scale, 2026 holiday/calendar file, account fee/margin schedule, and actual provider lifecycle semantics. These require a separate approved phase; this update does not authorize Phase B.