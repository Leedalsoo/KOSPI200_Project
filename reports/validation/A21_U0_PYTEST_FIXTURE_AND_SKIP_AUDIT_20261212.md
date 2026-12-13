# A21 clean-checkout pytest and skip audit (2026-12-13)

- HEAD: `3eb2c826c3ba3160daba3409701d8af90a23ed7e` (`Project200`)
- Result: **2,197 passed / 0 failed / 5 skipped** in 502.06s.
- Clean checkout: fresh local clone with SHA-verified A21 source overlay.
- Preserved fixtures: **103/103 copied**, 0 absent, 0 SHA mismatch.
- All five skips have explicit reasons; no reasonless skip.



| Test | Line | Reason |
|---|---:|---|
| tests/application/composition/test_validation_only_s2_source_evidence_providers.py | 275 | original read-only KIS source fixture is not mounted |
| tests/application/composition/test_validation_only_s2_x2_latch_persistence.py | 89 | original KIS source inventory is not mounted |
| tests/application/composition/test_validation_only_s2_x2_latch_persistence.py | 154 | original KIS source inventory is not mounted |
| tests/application/composition/test_validation_only_s2_x2_latch_persistence.py | 170 | original KIS source inventory is not mounted |
| tests/application/composition/test_validation_only_s2_x2_latch_persistence.py | 193 | original KIS source inventory is not mounted |
