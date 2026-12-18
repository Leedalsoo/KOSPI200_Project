from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/'reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.json'


def test_file_only_195_triage_counts_and_pending_facts() -> None:
    report=json.loads(REPORT.read_text(encoding='utf-8'))
    items=report['items']
    assert report['file_only_total']==195
    assert len(items)==195
    assert len({x['id'] for x in items})==195
    assert Counter(x['triage'] for x in items)==Counter(report['triage_counts'])
    assert report['requires_new_user_input_count']==2
    assert report['requires_new_user_input']==['S3.base_round_trip_cost','S6.margin_included']


def test_s3_priority_classifies_only_one_pending_fact() -> None:
    report=json.loads(REPORT.read_text(encoding='utf-8'))
    assert report['s3_priority']['file_only_total']==36
    assert report['s3_priority']['requires_new_user_input']==['S3.base_round_trip_cost']
    assert report['s3_priority']['no_new_user_input_count']==35
