from __future__ import annotations
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/synth/A14_S1_S9_SEQUENTIAL_SYNTHETIC_PORTFOLIO_20261207.json'
REPORT=ROOT/'reports/synth/A14_S1_S9_SEQUENTIAL_SYNTHETIC_PORTFOLIO_20261207.md'
STRATEGIES=[
 {'id':'S1','reserve':400000,'gross':200000,'legs':3,'fills':6,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:SHARED_CALL','source':'A13 S1 preserved synthetic quote manifest','enabled':True},
 {'id':'S2','reserve':800000,'gross':-300000,'legs':4,'fills':8,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:S2_FOUR_LEG','source':'A13 S2 four-leg synthetic quote manifest; U17 unresolved','enabled':True},
 {'id':'S3','reserve':250000,'gross':100000,'legs':2,'fills':4,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:S3_BASIS','source':'A14 S3 synthetic basis PnL harness','enabled':True},
 {'id':'S4','reserve':0,'gross':0,'legs':0,'fills':0,'instrument':None,'source':'A14 isolated synthetic validation only; excluded from shared/default runtime','enabled':False},
 {'id':'S5','reserve':400000,'gross':50000,'legs':2,'fills':4,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:S5_OPTION_PAIR','source':'A14 S5 user-approved D2-D8 policy; synthetic portfolio scenario only','enabled':True},
 {'id':'S6','reserve':607266,'gross':150000,'legs':2,'fills':4,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:S6_INSURANCE','source':'A13 S6 validation-only reserve and synthetic scenario','enabled':True},
 {'id':'S7','reserve':250000,'gross':-75000,'legs':2,'fills':4,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:S7_WEEKLY','source':'A13 S7 weekly synthetic scenario','enabled':True},
 {'id':'S8','reserve':250000,'gross':125000,'legs':2,'fills':4,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:S8_MONTHLY','source':'A13 S8 monthly synthetic scenario','enabled':True},
 {'id':'S9','reserve':1040500,'gross':80000,'legs':4,'fills':8,'instrument':'SYNTHETIC_CONTRACT:PORTFOLIO:SHARED_CALL','source':'A13 S9 validation-only reserve and synthetic scenario; explicit isolated opt-in only','enabled':True},
]
FEE=125; SLIPPAGE=125; SPREAD=125; COST_PER_FILL=FEE+SLIPPAGE+SPREAD

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 anchors=[]
 for sid in ('S1','S2','S3','S4','S5','S6','S7','S8','S9'):
  if sid in {'S1','S2','S4','S6','S7','S8','S9'}: p=ROOT/f'reports/synth/A13_{sid}_STRATEGY_MANIFEST_20261206.json'
  elif sid=='S3': p=ROOT/'config/validation_only/q25_s3_s4/profile.v1.json'
  else: p=ROOT/'reports/synth/A14_S5_D2_D8_POLICY_BASELINE_20261207.json'
  if not p.is_file(): raise ValueError(f'{sid}_PROVENANCE_ANCHOR_MISSING')
  anchors.append({'strategy_id':sid,'path':str(p.relative_to(ROOT)),'sha256':sha(p)})
 budget=5000000; capital=100000000
 open_positions=[]; entry_events=[]; close_events=[]; seen_exec=set(); peak_reserve=0
 for s in STRATEGIES:
  if not s['enabled']:
   entry_events.append({'strategy_id':s['id'],'status':'SKIPPED_DISABLED','order_count':0,'fill_count':0}); continue
  if sum(x['reserve'] for x in open_positions)+s['reserve']>budget: raise ValueError(f"SYNTHETIC_PORTFOLIO_RISK_BUDGET_EXCEEDED:{s['id']}")
  for leg in range(1,s['legs']+1):
   eid=f"A14-{s['id']}-ENTRY-{leg}"
   if eid in seen_exec: raise ValueError('DUPLICATE_EXECUTION_ID:'+eid)
   seen_exec.add(eid)
  open_positions.append({'strategy_id':s['id'],'group_id':f"A14-GROUP-{s['id']}",'instrument_id':s['instrument'],'quantity':1,'reserve':s['reserve'],'gross_pnl':s['gross'],'fills':s['fills']})
  peak_reserve=max(peak_reserve,sum(x['reserve'] for x in open_positions))
  entry_events.append({'strategy_id':s['id'],'status':'SYNTHETIC_FILLED','leg_count':s['legs'],'entry_fill_count':s['legs'],'reserve_krw':s['reserve']})
 # Conservative shared-instrument exposure is aggregated without cross-strategy netting.
 instrument_exposure={}
 for x in open_positions:
  k=x['instrument_id']; instrument_exposure[k]=instrument_exposure.get(k,0)+x['quantity']
 # Close in reverse entry order; costs are charged once per round-trip fill set.
 equity=capital; peak=capital; max_drawdown=0; total_gross=0; total_cost=0; per_strategy=[]
 for x in reversed(open_positions):
  s=next(z for z in STRATEGIES if z['id']==x['strategy_id'])
  exit_ids=[f"A14-{s['id']}-EXIT-{leg}" for leg in range(1,s['legs']+1)]
  for eid in exit_ids:
   if eid in seen_exec: raise ValueError('DUPLICATE_EXECUTION_ID:'+eid)
   seen_exec.add(eid)
  gross=s['gross']; cost=s['fills']*COST_PER_FILL; net=gross-cost
  equity+=net; peak=max(peak,equity); max_drawdown=max(max_drawdown,peak-equity)
  total_gross+=gross; total_cost+=cost
  per_strategy.append({'strategy_id':s['id'],'gross_pnl_krw':gross,'round_trip_fills':s['fills'],'fee_cost_krw':s['fills']*FEE,'slippage_cost_krw':s['fills']*SLIPPAGE,'spread_cost_krw':s['fills']*SPREAD,'total_cost_krw':cost,'net_pnl_krw':net,'reserve_krw':s['reserve'],'exit_status':'SYNTHETIC_FILLED_FLAT'})
  close_events.append({'strategy_id':s['id'],'status':'SYNTHETIC_FILLED_FLAT','close_fill_count':s['legs']})
 total_net=total_gross-total_cost
 payload={'schema_version':'a14-s1-s9-sequential-synthetic-portfolio-v1','source_type':'SYNTHETIC + ASSUMED_SYNTHETIC','validation_only':True,'runtime_eligible':False,'production_runtime_eligible':False,'starting_capital_assumed_krw':capital,'risk_budget_assumed_krw':budget,'fee_per_fill_assumed_krw':FEE,'slippage_per_fill_assumed_krw':SLIPPAGE,'spread_cost_per_fill_assumed_krw':SPREAD,'cost_per_fill_assumed_krw':COST_PER_FILL,'source_anchors':anchors,'strategy_order':[s['id'] for s in STRATEGIES],'entry_events':entry_events,'close_events':close_events,'per_strategy_results':per_strategy,'s4_operational_status':'ISOLATED_SYNTHETIC_VALIDATION_ONLY_NOT_SHARED_RUNTIME','s2_u17_status':'UNRESOLVED; synthetic scenario only','s5_d2_d8_status':'USER_APPROVED_SYNTHETIC_VALIDATION_ONLY','s9_status':'VALIDATION_ONLY; no operational opt-in changed','portfolio':{'active_strategies':len(open_positions),'disabled_strategies':1,'peak_reserved_risk_krw':peak_reserve,'risk_budget_krw':budget,'risk_budget_headroom_krw':budget-peak_reserve,'shared_instrument_exposure':instrument_exposure,'total_gross_pnl_krw':total_gross,'total_execution_cost_krw':total_cost,'total_net_pnl_krw':total_net,'ending_equity_assumed_krw':equity,'max_drawdown_krw':max_drawdown,'open_positions_after_close':0,'unique_execution_ids':len(seen_exec)},'kis_api_calls':0,'real_vts_enabled':False,'live_enabled':False,'real_account_enabled':False,'order_submission_enabled':False,'operational_config_mutated':False,'account_capital_operational':None,'account_risk_operational':None,'limitations':['Portfolio capital, risk budget, strategy reserves, gross PnL and execution costs are synthetic assumptions, not user/account settings.','This is deterministic shared-ledger orchestration, not full production Virtual Runtime natural-signal integration.','S4 is enabled only in isolated synthetic validation and is intentionally omitted from shared/default runtime.','S2 U17 remains unresolved; no synthetic assumption resolves official IV/contract authority.','S5 D2-D8 are user-approved synthetic validation policy only; this portfolio uses a synthetic scenario fixture, not actual strategy performance.'],'verdict':'VALIDATION_ONLY_PASS(scope=S1-S9-sequential-synthetic-shared-portfolio-ledger; S4-isolated-only; S5-user-policy-synthetic)'}
 OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
 md=['# A14 S1-S9 Sequential Synthetic Portfolio (2026-12-07)','',f"- Verdict: `{payload['verdict']}`",f"- Active / disabled: {len(open_positions)} / 1 (S4 disabled)",f"- Synthetic peak reserve: {peak_reserve:,} / {budget:,} KRW",f"- Gross / costs / net: {total_gross:,} / {total_cost:,} / {total_net:,} KRW",f"- Ending synthetic equity: {equity:,} KRW",f"- Max drawdown: {max_drawdown:,} KRW",f"- Shared instrument exposure: {instrument_exposure}",'','All values are ASSUMED_SYNTHETIC. S4 was not activated. S2 U17, S5 D2-D8 and S9 operational authorization remain unresolved/unchanged. No KIS/REAL_VTS/Live/account/order API or operational config mutation.','']
 REPORT.write_text('\n'.join(md),encoding='utf-8')
 print(json.dumps({'verdict':payload['verdict'],'portfolio':payload['portfolio']},ensure_ascii=False,indent=2))
 return payload
if __name__=='__main__': run()
