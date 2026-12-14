# A22 P1 ? S6 regression delta audit (2026-12-13)

## Result: UNVERIFIED

A21 reports S6-related regression increasing from 48 passed to 59 passed (+11), but the two execution node-id lists and exact pytest command were not stored with the A21 report. The 11-test delta therefore cannot be attributed reliably to newly added tests versus a changed selection scope.

## Available source-level comparison

The A21 implementation commit `4c9d602` added `tests/core/test_a21_s6_parameter_sensitivity.py` with four test functions:

- `test_s6_parameter_defaults_match_existing_literals_exactly`
- `test_s6_higher_take_profit_activation_multiple_delays_trailing_activation`
- `test_s6_higher_trailing_retain_ratio_triggers_close_at_a_smaller_pullback`
- `test_s6_standard_registry_reads_existing_parameter_defaults_and_new_rule_values`

The same commit also changed `tests/config/test_user_parameters.py`, `tests/interfaces/control_tower/test_user_parameters_ui.py`, and `tests/interfaces/control_tower/test_validation_evidence_ui_contract.py`. These source changes do not prove which 11 tests were included in the 48/59 S6 regression selections.

A current repository-wide `pytest --collect-only -q tests -k s6` collects 136 tests; this is a different selection and cannot be used as the missing 59-test post-change list. No baseline execution list is available to produce an honest before/after node-id diff. Keep the 48 to 59 explanation `UNVERIFIED`; do not infer that all 11 are new tests.

- Before: 48 passed (node-id list not preserved; command not recorded).
- After: 59 passed (node-id list not preserved; command not recorded).
- Delta: +11; classification `UNVERIFIED`.
- Available source-level additions: four tests listed above; remaining delta attribution unknown.
