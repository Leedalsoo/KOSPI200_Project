# A15 — 실데이터 수집 사양서

> **DRAFT / NOT AUTHORIZED TO EXECUTE**

작성일: 2026-12-07. 본 문서는 필요한 데이터·인증 유형·보존 규칙·합격 기준을 사전 정의하는 설계 문서다. 신규 수집, KIS/KRX API 호출, 인증·토큰·`.env` 접근, 계좌 조회, 주문, REAL_VTS 실행은 수행하지 않는다.

## 1. 결함별 필요 데이터와 합격 기준

| 결함 | 필요한 데이터 | 기간·종목 범위 | 필요한 인증·계정 종류 (공개 문서 기준) | 저장·보존 규칙 | 사전 합격 기준 |
|---|---|---|---|---|---|
| H-01 주문·체결 identity 부재 | 증권사 주문 접수/거부, 주문번호, 체결번호, 체결가·수량·시각, 정정·취소 이력, 부분체결, 잔고·포지션 대사. WS `H0IFCNI0` 통보 포함 | 전략별 주문과 모든 체결 이벤트. 실제 체결 표본은 전략별 30 completed round trips 목표 | 공개 KIS 예제는 `H0IFCNI0`가 실계좌·모의 모두 지원한다고 표기. 모의 통보는 VTS 계정/모의 App Key 범위의 simulator evidence. 실제 broker fill 증명은 실제 계좌와 live API 권한이 필요. REST demo 주문 예제 `VTTO1101U`는 모의 주문 경로 예시일 뿐 실행 승인 아님 | 주문 전송·응답·통보 원문을 Raw로 불변 저장. 계정 식별자는 마스킹. 수신/거래소 시각, TR/구독 ID, 환경, 코드 commit, byte/row 수, SHA-256, manifest 기록 | 모든 order ID와 execution/fill ID가 유일하고 client order와 연결. 부분체결·정정·취소·거부 상태를 순서대로 재구성. 체결 수량과 포지션·잔고 대사 100% 일치. 실제 성과 판단은 전략별 30 completed RT 이후에만 수행 |
| H-02 실제 호가 잔량·대기순번 미입증 | 옵션별 bid/ask 가격·잔량 레벨, 수신시각·이벤트시각, 종목/만기/행사가/CALL-PUT identity, 반복 snapshot, 가능한 경우 체결 통보와 시간 정렬 | H-04에서 정한 202611 월물 및 전략별 실제 거래 후보. 1개 시점 snapshot이 아니라 전체 수집 구간 | KIS 공개 WS sample의 `H0IOASP0`는 live-account-only / mock unsupported로 표시. 실계좌 read-only 시세 접근이 가능한지, 계좌 개설 전 가능한지, VTS REST 호가 지원 여부는 KIS 확인 필요 | 각 snapshot Raw+SHA-256+manifest. 파생 depth/feature는 별도 경로·별도 SHA. Raw 덮어쓰기 금지 | 실제 매수는 ask, 매도는 bid 기준으로 보수적 체결 재구성. 관측 depth 부족은 미체결. 연속 depth와 수량을 확인하기 전 queue position은 미입증으로 유지. 체결 ID와 호가 시각 연결이 가능해야 함 |
| H-03 옵션 WS feed의 VTS 지원 여부 충돌 | `H0IOCNT0` 체결/시세 feed 및 `H0IOASP0` 호가 feed의 환경별 지원 여부, 실제 구독 성공/실패 응답, source environment, TR/구독 ID, event timestamp | 동일 거래일에 REST/WS 양쪽을 비교할 수 있는 KOSPI200 옵션 체인. 우선 2026-10-12/13 보존 자료와 같은 범위로 재현 | 공개 KIS sample은 `H0IOCNT0` 및 `H0IOASP0`를 live-account-only / mock unsupported로 표시. 현재 지원 여부는 KIS 확인 전까지 미확인. `H0IFCNI0`의 mock 지원은 주문·체결 통보에 한정되며 옵션 체결/호가 feed 지원을 뜻하지 않음 | 환경을 `VTS`/`LIVE`로 명시하고 각 구독 요청·응답·시각·feed payload를 별도 Raw 저장. SHA-256 및 manifest. 환경 불명 feed는 REAL_PRESERVED로 승격 금지 | KIS의 현재 공식 확인 또는 동일 환경에서 재현 가능한 공식 지원 근거 확보. WS payload의 environment/TR/source provenance를 입증. 지원 여부가 미확정이면 `BLOCKED_*` 유지 |
| H-04 S2 U17 — REST/WS 옵션 체인 불일치 | 같은 거래일·같은 시각의 CALL/PUT quote와 IV, underlying anchor, 정확한 symbol/expiry/strike/type/multiplier, same-session Option Master snapshot+SHA, event/receive timestamp, timezone, IV 단위·연환산 근거 | 2026-10-12/13 거래 세션. REST 26 symbols 및 WS 53 unique symbols를 포함하고, 202611 월물 및 각 strike 양방향 CALL/PUT을 교차 확인 | 공개 Master/시세 API 문서의 환경 구분을 확인해야 함. 모의/실계좌에서 어떤 feed가 제공되는지는 H-03 확인 결과에 종속. API 자격증명은 이 문서에서 취득·사용하지 않음 | Master snapshot과 quote Raw를 같은 세션 ID로 묶고 각각 SHA-256. REST/WS 원본은 분리 보존. Canonical/IV 계산 산출물은 파생 폴더로 분리 | 100% contract identity가 같은 세션 Master와 일치. 비교 대상 CALL/PUT 쌍이 동일 timestamp granularity에서 정렬. underlying anchor 출처·시각 일치. IV field unit/annualization 공식 근거 확보. 하나라도 불일치하면 U17 해소로 판정하지 않음 |
| H-05 S9 공식 전일 종가·익일 시가 계보 부재 | KOSPI200 공식 전일 종가와 다음 거래일 공식 시가, 거래일·세션·시간대·지수 코드, 산출/정정 이력. 필요 시 KIS index query와 교차검증 | S9 검증 대상 각 전일/익일 거래일 쌍. 휴장일·주말을 포함한 공식 거래 캘린더 기준 | 1차 후보: KRX 공식 지수/시장 데이터 서비스. 2차 대조 후보: KIS 공개 지수 조회 API 문서. 공개 데이터 이용 조건과 API 접근 유형은 각 공식 문서에서 확인; 인증정보는 이 문서에서 접근하지 않음 | 공식 응답/다운로드 원문, 기준일·조회시각·출처·지수코드, SHA-256, manifest. 계산된 gap은 파생 데이터로 분리 | 전일 close와 익일 open의 거래일 연결이 공식 캘린더와 일치. KRX 공식값을 기준으로 KIS 대조값과 표시 정밀도 범위 내 일치. 지수/선물 가격을 혼용하지 않음. 출처 불명 값은 S9 실제 검증에 사용 금지 |

## 2. H-02/H-03 데이터 취득 경로 비교 (실행하지 않음)

| 경로 | 장점 | 제한·확인 사항 | 현재 판정 |
|---|---|---|---|
| 실계좌 read-only WS 시세 | 이벤트 기반 수신, 연속 시각 정렬, 호가 변화 추적에 유리 | `H0IOCNT0`/`H0IOASP0`가 공개 sample상 live-only/mock unsupported. 실계좌 개설 및 live API 접근 필요 여부, 주문 없이 구독 가능한지, 시장데이터 이용 조건을 KIS에 확인해야 함. 주문·체결을 하지 않으면 broker fill identity는 확보하지 못함 | `DRAFT`; KIS 확인 전 미확인 |
| REST 호가 반복 조회 | WS 미지원 시 snapshot 기반 비교 가능, 요청·응답 단위 저장과 재현이 쉬움 | polling 간격 사이 변동 누락, rate limit, 시각 정밀도·호가 depth 범위, VTS/실계좌별 endpoint/TR 지원 여부 확인 필요. 연속 feed·queue priority를 입증하지 못함 | `DRAFT`; endpoint·환경 지원 확인 필요 |

어느 경로도 현재 실행하지 않는다. 공개 sample의 feed capability 표기만으로 실제 계정에서의 지원을 단정하지 않는다.

## 3. 전략별 30회 왕복 표본 수집 기간 추정

아래는 계획 수립용 추정치이며 실제 신호 빈도나 수익률 예측이 아니다.

계산식: `필요 거래 세션 수 = ceil(전략별 목표 completed RT 30건 / 전략별 평균 completed RT per session)`.

| 가정한 전략별 completed RT 빈도 | 필요 거래 세션 | 월 20 거래일 가정 시 대략 기간 |
|---:|---:|---:|
| 0.25 RT/일 | 120 sessions | 약 6개월 |
| 0.5 RT/일 | 60 sessions | 약 3개월 |
| 1 RT/일 | 30 sessions | 약 1.5개월 |
| 2 RT/일 | 15 sessions | 약 0.75개월 |

실제 기간은 가장 신호 빈도가 낮은 전략이 결정한다. 신호만 발생하고 양쪽 체결이 완료되지 않은 건, synthetic fill, simulator fill은 실제 30 RT 표본에 포함하지 않는다.

## 4. 사용자 결정 목록 (값 미입력)

| 결정 항목 | 가능한 선택지 | 장점 | 제한·비용·위험 | 결정값 |
|---|---|---|---|---|
| API 발급 | 미발급 유지 / KIS VTS API / KIS Live API / VTS+Live | VTS는 주문·체결 통보 흐름을 모의 검증. Live API는 실계좌 read-only 시장자료 접근 가능성 확인 | VTS는 H0IOCNT0/H0IOASP0 feed 동등성을 보장하지 않음. Live는 실계좌·권한·운영 위험 및 별도 승인 필요 | ______ |
| 계정 유형 | 미개설 유지 / VTS 계정 / 실계좌 read-only / 별도 실계좌 | VTS는 simulator lifecycle 확인. read-only 실계좌는 실제 feed provenance 검토 가능성 | 실제 fill identity·성과 입증에는 실제 체결이 필요할 수 있음. 주문 권한은 별도 통제 필요 | ______ |
| 수집 범위 | 옵션 Master / CALL·PUT quote·IV / underlying / orderbook / order·fill notice / KRX close-open | 최소 범위부터 출처·정합성 확인 가능 | 범위가 넓을수록 저장·검증·개인정보/계정정보 관리 부담 증가 | ______ |
| 자본·위험 값 | 미설정 유지 / 별도 사용자 지정 | 운영 한도와 손실 한도를 명시적으로 통제 가능 | 현재 계좌·자본·위험 값은 null/fail-closed. 본 사양서에서 값을 추정하거나 입력하지 않음 | ______ |

## 5. 기존 문서와의 관계

- Stage 5 공개 KIS endpoint/실행 전 준비사항: [`A14_STAGE5_REAL_VTS_PREPARATION_DRAFT_20261206.md`](A14_STAGE5_REAL_VTS_PREPARATION_DRAFT_20261206.md). 이 문서 내용을 중복 작성하지 않고 H-01~H-05의 데이터 필요조건만 확장했다.
- S2 U17 보존 데이터 상세: [`A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.md`](../reports/synth/A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.md).
- KIS 공개 샘플: https://github.com/koreainvestment/open-trading-api
- KIS demo 주문 예제 `VTTO1101U`: https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_futureoption/order/order.py
- KIS 국내선물옵션 API catalogue: https://github.com/koreainvestment/open-trading-api/blob/main/MCP/Kis%20Trading%20MCP/configs/domestic_futureoption.json
- KIS 국내선물옵션 WS sample: https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions_ws.py

**안전 상태:** `new_collection=false`; `new_api_calls=false`; `credentials_or_env_accessed=false`; `real_vts_enabled=false`; `live_api_enabled=false`; `order_submission_enabled=false`; `scheduler_executed=false`; `operational_config_mutated=false`; account capital/risk `null`; `new_pairs_allowed=0`.
