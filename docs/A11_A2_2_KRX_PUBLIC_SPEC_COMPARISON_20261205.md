# A11 A-2-1 / A-2-2 — KRX 공개 상품명세 대조 (2026-12-05 KST)

## 판정

- A-2-1 승수: **불일치 원인 분리 완료**. KRX 표준 KOSPI200 옵션은 250,000원, 미니는 50,000원이다. S9 shadow replay의 100,000원은 `track9_validation_only_contract_adapter`의 합성 프로필 입력값이며, KIS/KRX 현행 계약 승수로 볼 수 없다. KRX는 100,000원을 2012년 이전 구 표준 승수로 사용했고, 2012-03-09부터 500,000원으로 단계 상향한 뒤 2017-03-27부터 250,000원으로 낮췄다. 따라서 100,000원은 역사적 구 기준이 현재 KIS 영문 안내 페이지에도 남아 있는 오래된 정보와 일치한다. 실계약 식별·승수 대조 전에는 해당 fixture를 실거래 PnL/위험 예약 근거로 승격하지 않는다.
- A-2-2 공개문서: **PARTIAL**. 공개 KRX 규칙과 KIS 예제의 필드 이름·구독 구조는 확인했다. 실제 Option Master 응답, 계좌별 거래가능성, 실시간 응답값, IV 단위, 증거금·수수료·슬리피지, 실제 시가/종가 산출 기준은 API/계좌 단계에서 확인해야 한다.
- A-2-3 코드 대조: 현재 S6/공통 KRX 표준 identity gate는 250,000원을 요구한다. S9의 100,000원은 validation-only synthetic adapter 안에서만 허용되고 `runtime_eligible=false`, `production_runtime_eligible=false`, `kis_api_allowed=false`, `real_vts_allowed=false`, `live_api_allowed=false`, `account_api_allowed=false`, `orders_allowed=false`를 요구한다. 이 범위에서 실제 코드 결함은 재현되지 않아 production source는 변경하지 않았다.
- A-2-4: 전체 pytest **2,014 passed / 0 failed / 1 skipped**. 유일한 skip은 실 KIS 원본 증거 테스트로, Phase A 금지 경계상 합성으로 대체하지 않았다.

## 100,000원 값의 역사적 출처 확인

- KRX 2012년 공식 승수 변경안은 당시 기존 KOSPI200 옵션 승수가 100,000원이었고, 2012-03-09 신규 상장물부터 500,000원으로 단계 적용해 2012-06-15부터 전 계약에 500,000원을 적용했다고 명시한다.
- KRX 현행 규정은 KOSPI200 옵션 250,000원, 미니 50,000원으로 명시한다. KRX/Eurex 2019 자료는 2017-03-27에 KOSPI200 옵션 500,000원 → 250,000원, 미니 100,000원 → 50,000원으로 조정된 사실을 기록한다.
- KIS 영문 안내 페이지의 100,000원은 위 역사적 구 기준과 일치하지만 현행 KRX 규정과 충돌한다. 해당 페이지는 현재 계약 기준으로 사용하지 않는다.
- 따라서 S9 shadow replay의 100,000원은 역사적 legacy value와 동일한 숫자이나, 해당 fixture의 직접 유입 경로는 증거로 확인되지 않았다. 코드에서는 `SYNTHETIC` profile로만 격리되어 있으며 실계약 기준으로 승격하지 않는다.

## 필드별 대조표

| 항목 | KRX/KIS 공개 근거 | 코드·fixture 대조 | 상태 |
|---|---|---|---|
| 표준 KOSPI200 옵션 승수 | KRX 상품명세: premium point × KRW 250,000 | 공통 표준 multiplier 상수 및 S6 identity gate는 250,000 요구 | 공개 기준 확인 |
| 미니 KOSPI200 옵션 승수 | KRX 미니 상품명세: premium point × KRW 50,000 | S6/S9 후보가 미니 계약을 선택한다는 근거 없음 | 공개 기준 확인; 상품구분 실제 응답 필요 |
| S9 shadow multiplier 100,000 | KRX historical pre-2012 standard multiplier; not current | Synthetic validation-only profile; not authoritative contract identity | Keep isolated; replace only with verified current contract master |
| 표준/주간 tick | premium < 10: 0.01 point; premium ≥ 10: 0.05 point | 실제 KIS option master/quote에서 tick/price scale 검증 전 | 규칙 확인; 응답 미검증 |
| 미니 tick | premium < 3: 0.01; 3 ≤ premium < 10: 0.02; premium ≥ 10: 0.05 | 미니 상품 식별·실응답 미검증 | 규칙 확인; 응답 미검증 |
| 정규 거래시간 | 08:45–15:45; 최종거래일 08:45–15:20 | 실제 세션 적용·브로커 운영시간 미검증 | 공개 규칙 확인 |
| 야간 거래시간·거래일 | 18:00–익일 06:00; 거래일은 종료일(T+1) 기준, 휴장일은 개시 시점 기준 | 기존 시간대/세션 fixture와 실제 거래일 결합 미검증 | 공개 규칙 확인; 코드 대조 필요 |
| 월물 만기 | 매월 두 번째 목요일; 휴일이면 앞당김 | 실계약 expiry와 KRX 거래달력 대조 미수행 | 규칙 확인; 날짜별 확인 필요 |
| 위클리 만기 | 월요일물 매주 월요일(휴일 시 순연); 목요일물은 두 번째 목요일 제외 매주 목요일(휴일 시 앞당김) | 월/목 위클리 구분과 실제 종목코드 연결 미검증 | 규칙 확인; 종목 Master 필요 |
| 행사/결제 | European, 최종거래일 행사, 현금결제 | 전략의 expiry/settlement handling은 합성 fixture 기반 | 공개 규칙 확인; 실제 contract identity 필요 |
| 휴장일 | KRX 휴장일 조회 페이지에서 시장별 조회 가능 | 정적 연도별 캘린더와 현재 KRX 일정의 SHA/버전 정합성 미확인 | 공개 출처 확인; 날짜별 재대조 필요 |
| 옵션 월물/콜풋 조회 | KIS 예제: `display_board_option_list`, `display_board_callput`; CO/PO 및 만기 입력 | 실제 output1/output2 필드와 코드 매핑은 미확인 | API 단계 필요 |
| 옵션 체결 스트림 | KIS 예제 `H0IOCNT0`: `optn_shrn_iscd`, `bsop_hour`, `optn_prpr`, `optn_oprc`, `optn_hgpr`, `optn_lwpr`, `last_cnqn`, `acml_vol`, Greeks/IV fields | 필드명은 확인, 실제 값/scale/수신순서/누락률 미검증 | 공개 예제 확인; API 응답 필요 |
| 옵션 호가 스트림 | KIS 예제 `H0IOASP0`: 5단계 ask/bid price, count, remaining quantity | 실제 호가 단위·잔량 scale·0.2초 필터링 및 타임스탬프 정합성 미검증 | 공개 예제 확인; API 응답 필요 |
| 주문/체결 통보 | KIS 예제 `H0IFCNI0`: `oder_no`, `ooder_no`, `cntg_qty`, `cntg_unpr`, `rfus_yn`, `cntg_yn`, `acpt_yn` 등 | 예제 필드 중 `stck_shrn_iscd`처럼 옵션 시세 필드와 이름이 다른 항목이 있어 실응답 계약 필요. `acnt_no`, `cust_id`는 로그 마스킹 필수 | 공개 예제 확인; provider 미연결 |
| Strike range / grid | KRX public page: monthly/weekly ATM?120p with product/tenor-specific intervals; KIS Korean product page: front monthly ?80p, later monthly ?120p, weekly ?40p | S6 uses listed identities and S9 selects from supplied candidates; no strike grid is invented | Public-page conflict; actual Option Master required before any strike-range assumption |
| IV 단위 | KIS 예제에 `hts_ints_vltl`, `avrg_vltl` 등 존재 | 단위/scale 및 Greeks 부호·시점 미확인 | 계좌/API 필요 |
| 시가·종가 기준값 | KIS 예제에 `optn_oprc` 등 field 존재 | 필드의 기준 시점, 정규/야간 세션 구분, 공식 종가 출처 미확인 | API/거래소 데이터 대조 필요 |
| 수수료·증거금·슬리피지 | KRX 공개 상품명세만으로 계좌별 금액 확정 불가 | No.2001/2002의 reserve는 synthetic proxy; 실계좌 값 아님 | 계좌/API 필요 |

## 수정 여부 / 결함 처리

1. 표준 KOSPI200 옵션의 공개 승수는 250,000원, 미니는 50,000원으로 분리한다.
2. S9 100,000원 shadow fixture는 synthetic-only로 유지한다. 100,000원은 KRX의 pre-2012 historical standard multiplier와 일치하지만 현재 계약 기준은 아니다. S9 runtime adapter는 production/KIS/REAL_VTS/account/order 경로가 모두 false인 validation-only profile만 허용한다. 이 값을 250,000원으로 기계적으로 바꾸면 과거 synthetic evidence와의 연속성이 깨지므로, 실계약 Master가 확보되는 Phase B에서 contract identity와 함께 교체·재검증한다.
3. S6 표준 multiplier gate는 250,000원 기준을 유지한다. 실계약이 standard인지 mini인지 확인하지 못하면 contract identity를 fail-closed 처리한다.
4. tick/expiry/holiday/IV/provider field mapping에 대해서는 현재 production defect를 확정할 실응답이 없다. 이 항목은 결함 확정이 아니라 `OPEN_API_EVIDENCE_REQUIRED`로 추적한다.
5. 실제 API 호출·계좌 접속·신규 수집은 수행하지 않았다.

## 공식 출처 (2026-12-05 확인)

- KRX 코스피200 옵션 상품명세: https://open.krx.co.kr/contents/OPN/01/01040202/OPN01040202.jsp
- KRX 미니 코스피200 옵션 상품명세: https://open.krx.co.kr/contents/OPN/01/01040205/OPN01040205.jsp
- KRX 파생상품 야간거래 주요제도: https://open.krx.co.kr/contents/OPN/01/01041402/OPN01041402.jsp
- KRX 휴장일 조회: https://open.krx.co.kr/contents/MKD/01/0110/01100305/MKD01100305.jsp
- KIS 공개 국내선물옵션 REST 예제: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions.py
- KIS 공개 국내선물옵션 WebSocket 예제: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions_ws.py
- KIS Korean domestic futures/options product page (current public strike-range comparison): https://m.koreainvestment.com/main/bond/domestic/_static/TF03bd010100.jsp
- KRX 2012년 옵션 승수 변경안(100,000 → 500,000): https://global.krx.co.kr/contents/GLB/02/0201/0201040202/changeofKOSPI200OPTIONSmultiplierguideline.pdf
- KRX 현행 파생상품시장 규정(표준 250,000 / 미니 50,000): https://law.krx.co.kr/las/RefBon.jsp?lawid=000114&lawkd=B&pubdt=20240625&pubno=0000022400&reflinkchk=Y
- Eurex-KRX factsheet(2017-03-27 승수 500,000 → 250,000 변경): https://www.eurex.com/resource/blob/2716212/e517ad23a32b441a2f345dcb188de871/data/F24_Eurex-KRX%20Link%20Products%20KOR_1.pdf
- KIS 영문 KOSPI200 옵션 안내(구 100,000원 값이 남아 있는 페이지): https://m.koreainvestment.com/eng/guide/stock03.shtm
- KIS 공개 선물옵션 체결통보 예제: https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_futureoption/fuopt_ccnl_notice/fuopt_ccnl_notice.py

## 최종 범위 판정

`A-2-1 = VALIDATION_ONLY_PASS(multiplier_scope)`; `A-2-2 = PARTIAL_PUBLIC_SPEC_REVIEWED`; `A-2-3 = NO_CONFIRMED_PRODUCTION_DEFECT`; `A-2-4 = 2014 passed / 0 failed / 1 external-evidence skip`. 실계좌·Live 준비도는 변경하지 않으며 `NOT_READY_FOR_LIVE` 유지.
