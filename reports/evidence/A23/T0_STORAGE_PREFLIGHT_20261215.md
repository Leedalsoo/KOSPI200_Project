# A23 T0 저장 위치 및 디스크 선점검 (2026-12-15)

## 기준
- Base HEAD: `5704c38c57489347ae0bf17821a5f7715bf4cd46`
- Remote `origin/Project200`: `5704c38c57489347ae0bf17821a5f7715bf4cd46` (read-only `git ls-remote` 확인)
- A23 작업 체크아웃: `D:\A23\repo` (clean clone, untracked 0 at creation)
- 기존 작업 폴더: `C:\Users\white\Desktop\MovingProject\KOSPI200_Project` (이동/수정 안 함; 221 untracked preserved)

## 저장 위치 현황
| 항목 | 기존 위치 | A23 적용 위치 | 조치 |
|---|---|---|---|
| 기존 작업 폴더 | C:\ | 유지 | 이동하지 않음 |
| A23 clean checkout | 없음 | D:\A23\repo | 생성, HEAD 확인 |
| 수집/프로젝트 백업 루트 | D:\KOSPI200_Project_Backup | 유지 | 내용 이동·수정 안 함 |
| 추가 백업 루트 | E:\KOSPI200_Project_Backup_2nd | 유지 | 내용 이동·수정 안 함 |
| TEMP/TMP (User) | C:\Users\white\AppData\Local\Temp | D:\A23\Temp | 사용자 환경변수 변경 |
| TEMP/TMP (Machine) | C:\Windows\Temp | 유지 | 시스템 환경변수 변경 안 함 |
| pytest temp | C: 기본 임시 경로 | D:\A23\Temp\pytest-* | runner `--basetemp` 및 TEMP/TMP D: |
| pytest cache | 기존 C: repo 위치 여부는 별도 상태표 JSON 참조 | D:\A23\repo\.pytest_cache | 새 체크아웃에서 D: |
| pip cache | C:\Users\white\AppData\Local\pip\Cache 존재 | D:\A23\Cache\pip | `PIP_CACHE_DIR` 설정 |
| Playwright browser cache | C:\Users\white\AppData\Local\ms-playwright 존재 | D:\A23\Cache\playwright | `PLAYWRIGHT_BROWSERS_PATH` 설정 |
| npm cache | C:\Users\white\AppData\Local\npm-cache 존재 | D:\A23\Cache\npm | `NPM_CONFIG_CACHE` 설정 |
| SQLite/DB | 기존 작업 폴더 내 탐색 결과는 `focused_result.json` 참조 | 테스트 DB/tmp_path는 D: | 원본 DB 이동·수정 안 함 |
| A23 로그·증거·캡처 | C:에 쓰지 않음 | D:\A23\evidence 및 D:\A23\repo\reports\evidence\A23 | 신규 산출물 D: |

## 여유 공간 (선점검 시)
- C: 작업 폴더 드라이브: 약 250MB (기준 500MB 미달)
- D: 쓰기/산출물 드라이브: 약 1.38TB (기준 5GB 충족)
- E: 약 265GB

## 적용한 D: 경로
- `TEMP`, `TMP` = `D:\A23\Temp`
- `PIP_CACHE_DIR` = `D:\A23\Cache\pip`
- `NPM_CONFIG_CACHE` = `D:\A23\Cache\npm`
- `PLAYWRIGHT_BROWSERS_PATH` = `D:\A23\Cache\playwright`
- `PROJECT200_A23_ROOT` 기본값 = `D:\A23`
- 기존 C: 캐시 및 D:/E: 백업은 이동·삭제하지 않음.

## 선점검 및 테스트
- runner preflight: `INSUFFICIENT_DISK_SPACE: C:\\, 261935104`; exit 2. 전체 pytest 시작 전 중단되어 임시 체크아웃/테스트 실행 없음.
- focused test: `tests/scripts/test_a23_disk_preflight.py::test_disk_preflight_refuses_when_workspace_is_below_minimum` — 1 passed.
- compileall: PASS; `git diff --check`: PASS.
- 전체 pytest: `BLOCKED_DISK_SPACE` — C: 여유 공간이 500MB 미만. 우회·삭제·C: 정리 수행 안 함.

## 증거
- focused XML/node-id/stdout/result/SHA: `D:\A23\evidence\T0_disk_preflight\`
- repo SHA index: `reports/evidence/A23/T0_SHA256SUMS.txt`
- runner SHA-256: `510d58438a6eda5eb01e611f56d1963fc34a01b8e89bafc4d8b89839d122cf6f`
- test SHA-256: `64fa9e0cda7ec553b9b75ff025ff9557d553f4c3150c158f9df528c4e153bd56`
