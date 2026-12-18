# A23 T5 — Control Tower 적용 한도 Read-only UI 검증 (2026-12-16)

- UI: `http://127.0.0.1:8080/` (D:\A23\repo 실행 컨텍스트); Control Tower validation evidence tab.
- API: `GET /api/user-parameters` HTTP 200; `GET /api/validation/evidence` HTTP 200. POST/PUT/DELETE 호출 없음.
- 표시값: `max_order_qty=1 per order`; `max_margin_utilization_ratio=0.50`; 두 GLOBAL margin alias MATCH; S8 strategy-local threshold 0.85는 global cap이 아닌 별도 후보 임계값으로 표시.
- 편집 가능성: max_order_qty 및 두 margin alias는 API read model에서 `editable=false`; UI 영역은 read-only이며 입력·주문·안전 스위치 컨트롤 없음.
- Playwright: Python Playwright + installed Microsoft Edge; viewport 1440×1100.
- 브라우저 결과: HTTP 200; console messages 0; page errors 0; request failures 0.
- 화면 캡처: `reports/evidence/A23/T5_applied_limits_20261216.png` (SHA-256: `f4d1370b0e58cf39206233e56b9c84fa9e020c659216f049459d94787adab0b1`).
- Console/검증 기록: `reports/evidence/A23/T5_browser_console_20261216.json` (SHA-256: `f9f41f19dab67adb1085f58dbb3223d4bbca829082c646b230cbff7d38ab983b`).
- 수행하지 않은 작업: 주문 제출, 설정 저장, API 인증, KIS/KRX 호출, safety switch 변경.
