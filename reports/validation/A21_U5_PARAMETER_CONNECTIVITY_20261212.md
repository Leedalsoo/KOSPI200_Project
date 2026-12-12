# A21 U5 — 파라미터 연결 요약 (2026-12-12)

- USER_PARAMETERS: 220
- CONNECTED: 2 / FILE_ONLY: 218 / LOCAL_ONLY: 0
- 감도 테스트 통과로 CONNECTED 승격: 2개 (S6 이익보호 시작 배수, S6 고점 유지 비율)
- 구조 변경 83건: A 2 / B 81 / C 0. B 81건의 항목별 사유는 `A21_R1_STRUCTURE_BLOCKER_RECLASSIFICATION_20261212.md` 참조.
- S6: 2 CONNECTED / 2 FILE_ONLY.
- S9: 구조 변경 연결 대상 0건 / 관련 회귀 100 passed.
- 별도 동작 변경 후보: 23건. OPEN_MISMATCH: 3건. 고유 결정 카드: 24장.
- 실제 적용: 0건. 값 변경: 0건. 운영 설정 변경: 0건.
- 실투자 준비 상태: `NOT_READY_FOR_LIVE`.

근거: `A21_R2_S6_S9_PARAMETER_SENSITIVITY_20261212.md`; 구조 사유: `A21_R1_STRUCTURE_BLOCKER_RECLASSIFICATION_20261212.md`; 사용자 결정: `docs/USER_DECISION_CARDS_20261212.md`.


## USER DECISION ADDENDUM ? 2026-12-13

The user explicitly confirmed S9 entry evaluation time as 15:00 KST. The legacy manifest ENTRY_TIME was aligned from 15:10 to 15:00; the executable policy was already 15:00 and was not changed. OM-01 is resolved by user decision. Remaining open mismatches: 2. Applied decisions: 1. This does not authorize operational activation or live trading.
