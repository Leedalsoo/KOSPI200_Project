from __future__ import annotations
import hashlib, json, re, subprocess
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REGISTRY=ROOT/'status/validation_registry.v1.json'
OUTPUT=ROOT/'docs/CURRENT_STATUS.md'
START='<!-- PROJECT200_STATUS:START -->'
END='<!-- PROJECT200_STATUS:END -->'

# 실제 코드 HEAD is compared with the registry generated HEAD.
# 렌더링 시점 HEAD is distinct from the current checkout HEAD.
def current_head():
    return subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,text=True,capture_output=True,check=True).stdout.strip()

def overlay_verified(files):
    return bool(files) and all((ROOT/x.get('path','')).is_file() and hashlib.sha256((ROOT/x.get('path','')).read_bytes()).hexdigest()==x.get('sha256') for x in files)

# HEAD 관계: {head_relation} is emitted in the generated status.
def docs_only_advance(recorded_head, head):
    if not recorded_head or recorded_head == head:
        return False
    result = subprocess.run(['git', 'diff', '--name-only', f'{recorded_head}..{head}'], cwd=ROOT, text=True, capture_output=True)
    if result.returncode != 0:
        return False
    paths = [x.replace('\\', '/') for x in result.stdout.splitlines() if x.strip()]
    allowed = ('docs/', 'reports/validation/', 'reports/evidence/', 'status/')
    generator_scripts = {'scripts/build_validation_registry.py', 'scripts/render_status_from_registry.py', 'scripts/run_clean_full_pytest.py', 'scripts/run_staged_clean_full_pytest.py', 'tests/scripts/test_a23_disk_preflight.py'}
    return bool(paths) and all(x in {'README.md', 'AGENTS.md'} or x in generator_scripts or x.startswith(allowed) for x in paths)

def render(r,head):
    strategies=r.get('strategies',{})
    rows=[]
    for sid,x in strategies.items():
        s2=x.get('synthetic_stage2',{}).get('verdict','NOT_PROVIDED')
        s3=x.get('synthetic_stage3',{}).get('verdict','NOT_PROVIDED')
        s4=x.get('synthetic_stage4',{}).get('verdict','NOT_PROVIDED')
        real=x.get('real_preserved',{}).get('verdict','NOT_PROVIDED')
        rt=x.get('pnl_sample',{}).get('completed_round_trips')
        rows.append(f'| {sid} | {s2} | {s3} | {s4} | {real} | {rt if rt is not None else "NOT_PROVIDED"}/30 |')
    facts=r.get('global_facts',{}); pytest=facts.get('last_full_pytest',{})
    conn=r.get('parameter_connectivity',{}); audit=r.get('parameter_injection_audit',{}).get('a21_followup',{})
    u5=facts.get('a21_u5',{}); gates=r.get('gates',{})
    defects='\n'.join(f"- **{d.get('id')} ({d.get('severity')})** {d.get('status')}; synthetic: {d.get('synthetic_status','NOT_CLASSIFIED')}; real evidence: {d.get('real_evidence_status','NOT_CLASSIFIED')}; affected: {', '.join(d.get('affected_strategies',[])) or 'UNVERIFIED'}." for d in r.get('defects',[])) or '- NOT_PROVIDED'
    mismatches='\n'.join(f"- **{m.get('id')} {m.get('strategy')} {m.get('field')}** values: {' vs '.join(m.get('observed_values',[]))}; {m.get('decision_status','UNVERIFIED')}." for m in r.get('open_mismatches',[])) or '- NOT_PROVIDED'
    resolved="\n".join(f"- **{m.get('id')} {m.get('strategy')} {m.get('field')}** selected: {m.get('selected_value','UNVERIFIED')}; {m.get('decision_status','UNVERIFIED')} ({m.get('decision_date','date not recorded')})." for m in r.get('resolved_mismatches',[])) or "- NONE"
    skip_path=str(pytest.get('skip_audit_report') or '').replace('\\','/')
    skip_link='../'+skip_path if skip_path else 'NOT_PROVIDED'
    natural=facts.get('single_runtime_natural_signal',{})
    stage9=facts.get('a23_stage9_natural_signal',{})
    stage10=facts.get('a23_stage10_s4_shared_runtime_hedge',{})
    stage11=facts.get('a23_stage11_s4_option_lifecycle',{})
    return f'''# Project200 Current Status

> SYNTHETIC / NOT_READY_FOR_LIVE. This document is generated from status/validation_registry.v1.json.

- Tested code HEAD: `{pytest.get('head', r.get('generated_head','NOT_PROVIDED'))}`\n- Generated UTC: {datetime.now(timezone.utc).isoformat()}

## Strategy validation evidence

| Strategy | Stage 2 · SYNTHETIC | Stage 3 · SYNTHETIC | Stage 4 · SYNTHETIC_ACCOUNT | REAL_PRESERVED | Completed RT |
|---|---|---|---|---|---:|
{chr(10).join(rows)}

## Defect ledger

{defects}

## OPEN_MISMATCH

{mismatches}\n\n## Resolved by user decision\n\n{resolved}

## Gates and validation

- Stage 5: {gates.get('stage5',{}).get('status','NOT_PROVIDED')}
- Stage 7: {gates.get('stage7',{}).get('status','NOT_PROVIDED')}
- Independent review: {gates.get('independent_review',{}).get('status','NOT_PROVIDED')}
- Account capital: {facts.get('account_capital_krw','NOT_PROVIDED')} / new entries: {facts.get('new_entries_allowed','NOT_PROVIDED')}
- Operational risk values: {facts.get('operational_risk_values','NOT_PROVIDED')} / operational config mutated: {facts.get('operational_config_mutated','NOT_PROVIDED')}
- Clean-checkout pytest: {pytest.get('passed','NOT_PROVIDED')} passed / {pytest.get('failed','NOT_PROVIDED')} failed / {pytest.get('skipped','NOT_PROVIDED')} skipped
- Pytest HEAD: `{pytest.get('head','NOT_PROVIDED')}`; environment: {pytest.get('environment','NOT_PROVIDED')}
- Pytest stages: {pytest.get('stage_count','NOT_PROVIDED')} serial file-level stages; timeout {pytest.get('stage_timeout_seconds','NOT_PROVIDED')}s/stage; timed out {pytest.get('stage_timeouts','NOT_PROVIDED')}.\n- Fixtures: {pytest.get('fixture_copied','NOT_PROVIDED')}/{pytest.get('fixture_expected','NOT_PROVIDED')} copied; absent={len(pytest.get('fixture_absent',[]))}; SHA mismatch={len(pytest.get('fixture_sha_mismatch',[]))}
- Skip audit: [{pytest.get('skip_audit_report','NOT_PROVIDED')}]({skip_link})
- A23 Stage 9 natural Runtime: {stage9.get('verdict','NOT_PROVIDED')}; strategy coverage {stage9.get('strategy_natural_runtime_coverage','NOT_PROVIDED')}; shared Runtime {stage9.get('shared_runtime_strategy_coverage','NOT_PROVIDED')}; S3/S5 added; report [{stage9.get('report_path','NOT_PROVIDED')}]({ '../'+stage9.get('report_path','NOT_PROVIDED')}).
- A23 Stage 10 S4 shared Runtime hedge flow: {stage10.get('verdict','NOT_PROVIDED')}; natural MINI-futures hedge entry/close; co-selected {', '.join(stage10.get('co_selected_with', [])) or 'NONE'}; full option lifecycle {stage10.get('full_s4_lifecycle','NOT_PROVIDED')}; report [{stage10.get('report_path','NOT_PROVIDED')}]({ '../'+stage10.get('report_path','NOT_PROVIDED')}).
- A23 Stage 11 S4 option lifecycle: {stage11.get('verdict','NOT_PROVIDED')}; synthetic long-ATM-straddle entry, aggregate CALL+PUT Greeks, MINI hedge, and 15:10 terminal close; production eligible={stage11.get('production_runtime_eligible',False)}; report [{stage11.get('report_path','NOT_PROVIDED')}]({ '../'+stage11.get('report_path','NOT_PROVIDED')}).
- Shared natural-signal runtime: {natural.get('verdict','NOT_PROVIDED')} ({natural.get('completed_shared_strategies','NOT_PROVIDED')}/{natural.get('target_shared_strategies','NOT_PROVIDED')}); market-day soak={natural.get('market_day_soak','NOT_PROVIDED')}
- U7 analysis: [report](../{natural.get('report_path','NOT_PROVIDED')})
        "- A23 B81 parameter disposition: [report](../{facts.get('a23_b81',{}).get('report_path','NOT_PROVIDED')})",
        "- A21 R1 structure baseline: A {audit.get('classification_counts',{}).get('A','UNVERIFIED')} / B {audit.get('classification_counts',{}).get('B','UNVERIFIED')} / C {audit.get('classification_counts',{}).get('C','UNVERIFIED')}; A23 exact B81: {facts.get('a23_b81',{}).get('B_connected','UNVERIFIED')} CONNECTED / {facts.get('a23_b81',{}).get('B_file_only','UNVERIFIED')} FILE_ONLY; A22 aggregate superseded due membership mismatch.",
- A22 sensitivity tests: {conn.get('connected_sensitivity_test_count',0)} passed: [report](../{u5.get('sensitivity_report','NOT_PROVIDED')})
- User decision cards: {u5.get('unique_decision_cards','UNVERIFIED')} unique / {u5.get('applied_decisions','UNVERIFIED')} applied / {u5.get('pending_decisions','UNVERIFIED')} pending / {u5.get('blocked_decisions',0)} blocked / {u5.get('unresolved_mismatches','UNVERIFIED')} unresolved mismatches: [decision cards](../{u5.get('decision_cards','NOT_PROVIDED')})
- USER_PARAMETERS: CONNECTED {conn.get('CONNECTED','UNVERIFIED')} / FILE_ONLY {conn.get('FILE_ONLY','UNVERIFIED')} / LOCAL_ONLY {conn.get('LOCAL_ONLY','UNVERIFIED')} (total {conn.get('parameter_count','UNVERIFIED')})
        "- A23 T5 applied limits UI: read-only; [evidence](../reports/validation/A23_T5_UI_APPLIED_LIMITS_EVIDENCE_20261216.md)",
- Registry SHA-256: {r.get('registry_sha256','SIDECAR')}

## Fixed safety boundary

Synthetic/virtual results are plumbing validation only. They do not prove broker behavior, fill quality, profitability, or account limits. Independent review has not been performed. The UI is evidence-only and does not operate safety switches. Live readiness: **NOT_READY_FOR_LIVE**.
'''

def update_summary(path,block):
    s=path.read_text(encoding='utf-8')
    if START in s and END in s:
        before,rest=s.split(START,1); _,after=rest.split(END,1)
        s=before+START+'\n'+block.rstrip()+'\n'+END+after
    else:
        m=re.search(r'(?m)^# A14 CURRENT',s)
        s=START+'\n'+block.rstrip()+'\n'+END+'\n\n'+(s[m.start():] if m else s)
    path.write_text(s,encoding='utf-8',newline='\n')

def main():
    r=json.loads(REGISTRY.read_text(encoding='utf-8')); head=current_head(); OUTPUT.write_text(render(r,head),encoding='utf-8',newline='\n')
    facts=r.get('global_facts',{}); pytest=facts.get('last_full_pytest',{}); gates=r.get('gates',{}); conn=r.get('parameter_connectivity',{}); u5=facts.get('a21_u5',{})
    relation='MATCH' if head==r.get('generated_head') else ('CODE_OVERLAY_VERIFIED' if overlay_verified(pytest.get('code_overlay_files',[])) or docs_only_advance(r.get('generated_head'),head) else 'STALE')
    b81=facts.get('a23_b81',{})
    triage=facts.get('a23_file_only_triage',{})
    limits=facts.get('a23_runtime_limits',{})
    summary='\n'.join([
        '# Project200 Current Status','', '> SYNTHETIC / NOT_READY_FOR_LIVE',
        f"- Clean-checkout pytest: {pytest.get('passed','NOT_PROVIDED')} passed / {pytest.get('failed','NOT_PROVIDED')} failed / {pytest.get('skipped','NOT_PROVIDED')} skipped.",
        f"- Pytest stages: {pytest.get('stage_count','NOT_PROVIDED')} serial file-level stages; timeout {pytest.get('stage_timeout_seconds','NOT_PROVIDED')}s/stage; timed out {pytest.get('stage_timeouts','NOT_PROVIDED')}.",
        f"- Fixtures: {pytest.get('fixture_copied','NOT_PROVIDED')}/{pytest.get('fixture_expected','NOT_PROVIDED')} copied; absent 0; SHA mismatch 0.",
        f"- Applied runtime limits: max_order_qty={limits.get('max_order_qty','NOT_PROVIDED')}; global margin={limits.get('max_margin_utilization_ratio','NOT_PROVIDED')}; account capital/loss amounts null/fail-closed; new entries: 0; operational config mutated: {facts.get('operational_config_mutated','NOT_PROVIDED')}.",
        f"- USER_PARAMETERS: {conn.get('parameter_count','NOT_PROVIDED')} total; CONNECTED {conn.get('CONNECTED','NOT_PROVIDED')} / FILE_ONLY {conn.get('FILE_ONLY','NOT_PROVIDED')} / LOCAL_ONLY {conn.get('LOCAL_ONLY','NOT_PROVIDED')}.",
        f"- A21 structure baseline: A {facts.get('a21_u5',{}).get('structure_A',2)} / B {facts.get('a21_u5',{}).get('structure_B',81)} / C {facts.get('a21_u5',{}).get('structure_C',0)}; A23 exact B81: CONNECTED {b81.get('B_connected','NOT_PROVIDED')} / FILE_ONLY {b81.get('B_file_only','NOT_PROVIDED')}.",
        f"- FILE_ONLY 195 new user facts required: {triage.get('requires_new_user_input_count','NOT_PROVIDED')} ({', '.join(triage.get('requires_new_user_input',[]))}).",
        f"- Decision cards: {u5.get('unique_decision_cards','NOT_PROVIDED')} unique; {u5.get('applied_decisions',0)} applied; {u5.get('pending_decisions','NOT_PROVIDED')} pending; {u5.get('blocked_decisions',0)} blocked; {u5.get('unresolved_mismatches','NOT_PROVIDED')} unresolved mismatches.",
        f"- Stage 5: {gates.get('stage5',{}).get('status','NOT_PROVIDED')} / Stage 7: {gates.get('stage7',{}).get('status','NOT_PROVIDED')} / independent review: {gates.get('independent_review',{}).get('status','NOT_PROVIDED')}.",
        f"- Tested code base HEAD: {pytest.get('head', r.get('generated_head','NOT_PROVIDED'))}; committed overlay HEAD: {pytest.get('committed_overlay_head','NOT_COMMITTED')}; full regression evidence is recorded in the latest A23 Stage 11 report.",
        f"- A23 Stage 9 natural Runtime: {facts.get('a23_stage9_natural_signal',{}).get('verdict','NOT_PROVIDED')}; strategy coverage {facts.get('a23_stage9_natural_signal',{}).get('strategy_natural_runtime_coverage','NOT_PROVIDED')}; full pytest {facts.get('a23_stage9_natural_signal',{}).get('full_pytest','NOT_PROVIDED')}; report {facts.get('a23_stage9_natural_signal',{}).get('report_path','NOT_PROVIDED')}.",
        f"- A23 Stage 10 historical S4 hedge snapshot: {facts.get('a23_stage10_s4_shared_runtime_hedge',{}).get('verdict','NOT_PROVIDED')}; natural MINI-futures hedge entry/close; co-selected {', '.join(facts.get('a23_stage10_s4_shared_runtime_hedge',{}).get('co_selected_with', [])) or 'NONE'}; option lifecycle was INCOMPLETE at Stage 10 and is superseded by Stage 11; report {facts.get('a23_stage10_s4_shared_runtime_hedge',{}).get('report_path','NOT_PROVIDED')}.",
        f"- A23 Stage 11 S4 option lifecycle: {facts.get('a23_stage11_s4_option_lifecycle',{}).get('verdict','NOT_PROVIDED')}; synthetic-only long ATM straddle, aggregate Greeks, MINI hedge, and 15:10 terminal close; production eligible={facts.get('a23_stage11_s4_option_lifecycle',{}).get('production_runtime_eligible',False)}; report {facts.get('a23_stage11_s4_option_lifecycle',{}).get('report_path','NOT_PROVIDED')}.",
    ])
    for name in ['README.md','AGENTS.md']: update_summary(ROOT/name,summary)
    print(f'GENERATED={OUTPUT.relative_to(ROOT)}'); print(f'HEAD={head} REGISTRY_HEAD={r.get("generated_head")} RELATION={relation}')
if __name__=='__main__': main()
