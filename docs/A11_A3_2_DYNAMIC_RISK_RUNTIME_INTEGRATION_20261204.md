# A11 A-3-2 — 동적 위험 엔진 Runtime/Risk/OMS 통합 (2026-12-04)

## 판정
`VALIDATION_ONLY_RUNTIME_RISK_GATE_PASS_NULL_POLICY_ZERO_PAIRS`

## 구현

- `ValidationOnlyDynamicRiskGateAdapter`를 추가하고 기존 `RiskGate`의 `admit_order` 경로에 연결했다.
- `AutomatedVirtualTradingLoop`와 `VirtualMultiLegExecutionBridge` 양쪽 RiskGate에 같은 adapter를 전달하도록 composition factory를 확장했다.
- `attach_a11_s6_fail_closed_validation_runtime`는 A11 기본값으로 S6만 허용하고 S9는 별도 승인 전 차단한다.
- 동적 위험 결과가 validation-only가 아니거나 주문 제출을 허용하면 fail-closed한다. S6/S9 BUY 진입은 계산 결과가 0이면 기존 RiskEngine/OMS 전에 거부한다. SELL/allow_reduction 청산 경로는 기존 RiskEngine 경로를 유지한다.
- adapter가 연결된 A11 runtime은 S6/S9 외 전략, 전략 ID 누락, 주문 side 누락/미지원도 우회 허용하지 않고 차단한다.

## 검증

- StrategyHub test driver → AutomatedVirtualTradingLoop → MultiLegExecutionBridge → RiskGate → virtual OMS E2E: S6 pair signal 1건, 전략 신호 결정 승인 1건, 동적 위험 `VALIDATION_ONLY_POLICY_UNSET`, `computed_contracts=0`, RiskGate `DENY`, routed orders 0, rejected groups 1.
- 합성 입력의 양수 정책 smoke: 요청 2계약 → 계산 1계약 → 기존 RiskEngine에 1계약 전달, 최종 `REDUCE` 결정.
- S6/S9 null policy 차단, S9 기본 보류, SELL 청산 경로 유지, side 누락 호환성/차단: A3-2 focused 10 passed.
- 최초 전체 회귀에서 3건 실패를 재현했다. 원인은 `RiskGate`의 필수 side 가정 1건과 PowerShell 저장으로 추가된 UTF-8 BOM으로 인한 AST 검사 2건이었다. 실제 RiskGate 소스를 수정하고 변경 Python 파일의 BOM을 제거했다.
- 최종 전체 pytest: **1,990 passed / 0 failed / 0 skipped** (188.57초). 최초 전체 실행의 3건 실패는 RiskGate side 누락 1건과 UTF-8 BOM으로 인한 AST 검사 2건이었으며, 소스 수정/BOM 제거 후 전량 통과했다.

## 한계

- E2E pair 신호는 StrategyHub test driver 기반이며 자연 신호/전략 수익성 검증을 대체하지 않는다. 기존 Stage 2 자연 S6 신호 증거를 재사용한다.
- 양수 정책 smoke는 단일 주문 수량 cap 검증이다. 승인된 계좌 위험값은 여전히 null이며, pair-level 실제 계좌 위험/증거금 산정은 KIS API·공식 기준 확인 전 승인되지 않는다.
- 실계좌, Live, REAL_VTS, provider API, 주문 API는 연결하지 않았다.

Evidence JSON SHA-256: `83014e45f262dcf6fe19407f54bcfdcbfff312b0574688c553ae6dbe9495f2d7`.

`NOT_READY_FOR_LIVE` 유지.
