# A14 Stage 5 — REAL_VTS 준비 초안

상태: DRAFT / NOT AUTHORIZED TO EXECUTE

## 조사 대상
- 국내선물옵션 Option Master/list
- 옵션 가격·호가 REST
- H0IOCNT0 체결 시세 / H0IOASP0 호가
- broker execution notice, 주문·정정취소·체결내역
- 선물옵션 수수료 및 증거금 관련 조회

## 승인 후 원본 보존 규칙
- 날짜·endpoint·TR·environment별 immutable raw payload
- source timestamp, received_at, timezone, account/environment, schema version
- 파일 SHA-256 sidecar 및 일별 manifest
- Raw/Canonical 분리, canonical 재생성 시 코드 commit과 Master snapshot 고정

## 모의투자 한도·중단 초안
- 최대 1계약, 계좌 자본/위험값은 null 유지
- S4 DISABLED, S9 기본 held
- source identity mismatch, stale/missing quote, duplicate/conflicting fill, cancel ACK ambiguity, position/order mismatch, unexpected environment/account ID, SHA mismatch 즉시 중단
- 불명확한 cancel/fill 상태에서 자동 재시도 금지

## 제한
- 옵션 TR의 REAL_VTS 지원 범위, 실제 모의 체결 방식, partial/late fill fidelity 미확정
- 모의투자 fill은 실제 시장 체결 품질과 동일하지 않음
- KIS 인증, 신규 API 호출, REAL_VTS 주문은 별도 서면 승인 전 금지