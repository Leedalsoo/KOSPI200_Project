# USER_PARAMETERS.yaml 사용 안내

## 1. 수정할 파일

사용자가 직접 수정할 파일은 **config/USER_PARAMETERS.yaml 하나**입니다.

- 수치·시간·선택형 값은 기존 자료형을 유지한 채 값만 수정합니다.
- 키 이름, 들여쓰기, 따옴표, 자료형은 바꾸지 않습니다.
- 모르는 값은 현재값을 유지합니다.
- 수정_불필요_참고 구역은 측정값(C) 참고용이므로 수정하지 않습니다.
- 계좌자본은 사용자만 입력합니다. 미입력 상태인 null은 신규 진입 0 pair(fail-closed)를 유지합니다.
- 안전 스위치, 전략 활성화 플래그, 인증·토큰, 실거래·주문 설정은 이 파일에 없습니다.

220개 항목 모두 의미·상향·하향·단위/범위·출처·연결 주석을 갖습니다. 코드 사용 방식으로 영향 방향을 확인한 항목은 45개이며, 나머지 175개는 영향 미확인으로 명시했습니다. OPEN_MISMATCH와 SCOPE_DIFFERENT는 현재 원본값을 분리해 두었으며 임의로 통합하지 않았습니다.

## 2. 현재 적용 범위와 주의점

A16 레지스터의 A/B 결정 항목 중 안전 스위치·실거래 수량 차단·전략 자본 게이트 등 26개를 제외한 236개를 수록했습니다. C 측정값은 테스트 fixture와 안전 스위치를 제외한 164개를 읽기 전용으로 수록했습니다.

A17 위임 위험 비율은 USER_DELEGATED_QUANT_CONVENTION에 따른 문서 기준값이며, 운영 risk config에 적용된 값이 아닙니다. A17의 변경 후보는 아직 실제 설정에 반영하지 않았으므로 이 파일의 최초 전략 값은 실제 소스의 현재값을 유지합니다.

**현재 제한(A19):** 하드코딩 파라미터 131개 중 기존 manifest 주입 경로 17개와 A19에서 확인한 안전 경로 8개(신규 mapping 7개 + S7 canonical mapping 1개)는 연동 가능합니다. 나머지 83개는 구조 변경 필요, 23개는 동작 변경 위험으로 보류합니다. T4 count는 complete 25 / blocked 106입니다. 전체 sync 정책은 mapped 58개 그룹(69개 대상 값), local-only 9개 그룹, blocked 153개 그룹입니다. config/risk/ 운영 설정 35개도 sync 대상에서 제외됩니다. 상세 목록은 docs/A18_T4_HARDCODED_BLOCKERS_20261207.md 및 reports/synth/A19_HARDCODED_PARAMETER_INJECTION_AUDIT_20261208.md를 참조합니다.

설정은 프로세스 시작 시 읽는 구조를 목표로 합니다. 실행 중 파일을 수정해도 실행 중인 프로세스에는 반영되지 않으며, 설정 이관이 완료된 항목은 재시작 후 적용됩니다.

## 3. 수정 후 ChatGPT에 전달할 문장

> config/USER_PARAMETERS.yaml을 수정했어. A18 표준 절차로 검증하고 영향 범위와 적용 가능 여부를 확인해줘.

ChatGPT는 다음 순서로 처리합니다.

1. validate — 자료형·범위·누락·금지 키·위험 단조성 검사
2. 영향 보고 — 직전 커밋과 비교해 변경 항목·영향 전략·재검증 범위 출력
3. sync --dry-run — 변경 대상과 원본 충돌 확인
4. sync --apply — 검증 통과 및 허용된 대상만 값 치환
5. 영향 전략 T1~T8 재검증
6. 깨끗한 체크아웃에서 전체 pytest
7. docs/PARAMETER_CHANGE_LOG.md 변경 이력 기록
8. 변경 파일만 커밋·non-force push
9. 로컬 HEAD와 origin/Project200 HEAD 일치 확인

sync는 기본적으로 dry-run이며, --apply를 명시해야 파일을 씁니다. 주석·키 구조·들여쓰기를 보존하고 값만 바꿉니다. 하드코딩·운영 risk config·매핑되지 않은 항목은 임의로 변경하지 않고 차단 사유를 출력합니다.

## 4. 되돌리는 방법

- 커밋 전: 변경한 숫자를 이전 값으로 되돌리거나, 이 파일만 변경한 것이 확실할 때 git restore -- config/USER_PARAMETERS.yaml을 사용합니다.
- 커밋 후: 이전 값을 다시 기록하는 별도 되돌림 커밋을 만듭니다.
- 저장소 전체 reset, clean, force push는 사용하지 않습니다.

이 파일은 수치 조율 도구이며 값의 적절성이나 전략의 수익성을 보증하지 않습니다. 수치를 바꿔도 안전 스위치는 열리지 않으며 계좌 자본이 비어 있으면 신규 진입은 0건입니다. 실투자 준비 판정: NOT_READY_FOR_LIVE.

## 5. Control Tower 설정 화면

1. 프로젝트 루트에서 PowerShell을 열고 다음 명령을 실행합니다.

   ```powershell
   py -m interfaces.control_tower.server
   ```

2. 브라우저에서 http://127.0.0.1:8080/ 을 엽니다.
3. 상단의 USER PARAMETERS를 선택합니다.
4. 기본 화면은 읽기 전용입니다. Edit를 선택하면 허용된 A/B 항목만 편집할 수 있습니다. C 측정 항목과 안전·운영 설정은 읽기 전용입니다.
5. 값 입력 후 Validate / Impact / Sync Dry-run Preview를 확인합니다. 확인 대화상자에 동의하면 config/USER_PARAMETERS.yaml 한 파일에만 저장됩니다.
6. 저장 후 sync --apply, 영향 전략 회귀, 전체 pytest, 변경 이력, commit/push는 별도 A16/A18 절차에 따라 ChatGPT가 수행합니다. UI 자체는 sync apply 또는 git push를 실행하지 않습니다.

화면 상단에는 SYNTHETIC / NOT_READY_FOR_LIVE가 항상 표시됩니다. 전략 USE/ENTRY/EXIT, PANIC HALT, Live/REAL_VTS, 주문, 인증, scheduler는 UI에서 조작할 수 없습니다. 계좌자본 null이면 신규 진입 0건을 유지합니다.
