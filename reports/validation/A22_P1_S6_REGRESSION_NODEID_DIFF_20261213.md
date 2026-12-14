# A22 P1 ? S6 regression node-id delta attachment (2026-12-13)

## Result: UNVERIFIED ? exact executed selections were not preserved

The A21 record reports 48 passed before the S6 change and 59 passed afterward. The exact two pytest commands and their collected/executed node-id lists are absent from the retained A21 artifacts. Therefore an exact 48-vs-59 node-id diff cannot be reconstructed without inventing a selection.

## Available source-control test-list delta

`git diff --name-status 4c9d602^ 4c9d602 -- tests` reports:

| Status | Test file |
|---|---|
| Modified | `tests/config/test_user_parameters.py` |
| Added | `tests/core/test_a21_s6_parameter_sensitivity.py` |
| Modified | `tests/interfaces/control_tower/test_user_parameters_ui.py` |
| Modified | `tests/interfaces/control_tower/test_validation_evidence_ui_contract.py` |

The added test file contains these four test node IDs:

- `tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_parameter_defaults_match_existing_literals_exactly`
- `tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_higher_take_profit_activation_multiple_delays_trailing_activation`
- `tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_higher_trailing_retain_ratio_triggers_close_at_a_smaller_pullback`
- `tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_standard_registry_reads_existing_parameter_defaults_and_new_rule_values`

This is a source diff, not the executed pytest selection. The four added tests do not account for the reported +11 by themselves; the three modified test files may also have changed collection or selection, and no inference is made.

| Metric | Preserved evidence |
|---|---|
| Before execution list | UNAVAILABLE |
| After execution list | UNAVAILABLE |
| Before count | 48 passed (reported only) |
| After count | 59 passed (reported only) |
| Delta | +11, attribution UNVERIFIED |

Keep the P1 finding `UNVERIFIED`. No tests were added to fabricate the missing historical selection.
