from __future__ import annotations
import hashlib, json, sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
PRESERVED_ROOT = Path(r'C:\Users\white\Desktop\MovingProject\KOSPI200_Project')
DATA_REL = 'data/synthetic_market_data/20261022_s5_daily_boundary/20261020.jsonl'
MANIFEST_REL = 'data/synthetic_market_data/20261022_s5_daily_boundary/manifest.json'
OUTPUT = ROOT / 'reports/synth/A14_S5_D2_D8_ASSUMED_SYNTHETIC_BOUNDARIES_20261207.json'
REPORT = ROOT / 'reports/synth/A14_S5_D2_D8_ASSUMED_SYNTHETIC_BOUNDARIES_20261207.md'
ASSUMPTIONS = {
 'D1_user_decision_reused': {'direction': 'gap-up CALL BUY 1; gap-down PUT BUY 1', 'pre_advance_adverse_hedge': 'opposite option BUY 1', 'mini_futures_new_entry': False},
 'D2': {'min_gap_points': 1.0, 'opening_gap_and_first_30m_intraday_paths_separate': True, 'gap_boundary_inclusive': True},
 'D3': {'adverse_reversal_points': 0.5, 'consecutive_confirmation_ticks': 2, 'advance_points': 1.0, 'hedge_only_before_advance': True, 'hedge_quantity': 1},
 'D4': {'option_entry_premium_points': 10.0, 'option_exit_premium_scenarios': [7.5, 10.0, 12.0, 15.0], 'multiplier_krw_per_point': 250000, 'profit_lock_retrace_points': 1.0},
 'D5': {'whipsaw_event_daily_stop_count': 2, 'event_id_deduplication': True, 'same_gap_episode_reentry': False},
 'D6': {'opening_window_minutes': 30, 'intraday_window_minutes': 30, 'session_end_action': 'CLOSE_ALL', 'overnight_carry': False},
 'D7': {'quote_max_age_seconds': 2, 'max_spread_points': 4.7, 'fee_per_fill_krw_tiers': [0, 125, 1000], 'slippage_per_fill_krw_tiers': [0, 125, 1000], 'spread_cost_per_fill_krw_tiers': [0, 125, 500]},
 'D8': {'close_quantity_source': 'actual_filled_minus_already_closed', 'blind_retry_after_restart': False, 'new_entry_before_reconciliation': False, 'require_authoritative_flat_before_reset': True},
}

def sha(path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()
def source_path(rel: str) -> Path:
 p=ROOT/rel
 if p.is_file(): return p
 return PRESERVED_ROOT/rel

def gap_option(gap: Decimal) -> str | None:
 if gap == 0: return None
 return 'CALL' if gap > 0 else 'PUT'

def hedge_decision(gap_sign: int, moves: tuple[Decimal, ...], *, adverse: Decimal, advance: Decimal, confirmations: int):
 adverse_run=0
 for index, move in enumerate(moves):
  favorable=move*gap_sign
  if favorable >= advance: return {'hedge': False, 'reason':'ADVANCE_REACHED_FIRST', 'index':index}
  if favorable <= -adverse: adverse_run += 1
  else: adverse_run=0
  if adverse_run >= confirmations: return {'hedge':True,'reason':'PRE_ADVANCE_ADVERSE_CONFIRMED','index':index}
 return {'hedge':False,'reason':'NO_CONFIRMED_PRE_ADVANCE_REVERSAL','index':None}

def option_net_pnl(entry: Decimal, exit_: Decimal, multiplier: Decimal, qty: int, fills: int, fee: Decimal, slip: Decimal, spread: Decimal):
 return (exit_-entry)*multiplier*qty - Decimal(fills)*(fee+slip+spread)

def run():
 data=source_path(DATA_REL); manifest_path=source_path(MANIFEST_REL)
 manifest=json.loads(manifest_path.read_text(encoding='utf-8-sig'))
 if sha(data)!=manifest.get('dataset_sha256'): raise ValueError('S5_SYNTHETIC_DATASET_HASH_MISMATCH')
 if manifest.get('source_type')!='SYNTHETIC' or manifest.get('runtime_eligible') is not False or manifest.get('validation_only') is not True: raise ValueError('S5_SOURCE_PROVENANCE_GUARD_FAILED')
 rows=[json.loads(line) for line in data.read_text(encoding='utf-8').splitlines() if line.strip()]
 if len(rows)!=155 or any(r.get('provenance')!='SYNTHETIC' or (r.get('scenario_metadata') or {}).get('runtime_eligible') is not False for r in rows): raise ValueError('S5_SYNTHETIC_ROW_PROVENANCE_INVALID')
 d2=[]
 for gap in (Decimal('-5'),Decimal('-3'),Decimal('-2'),Decimal('-1'),Decimal('0'),Decimal('1'),Decimal('2'),Decimal('3'),Decimal('5')):
  d2.append({'gap_points':str(gap),'primary_option_buy':gap_option(gap),'eligible_at_min_gap':abs(gap)>=Decimal(str(ASSUMPTIONS['D2']['min_gap_points']))})
 d3=[
  hedge_decision(1,(Decimal('-0.2'),Decimal('-0.5'),Decimal('-0.6')),adverse=Decimal('0.5'),advance=Decimal('1.0'),confirmations=2),
  hedge_decision(1,(Decimal('-0.5'),Decimal('-0.55')),adverse=Decimal('0.5'),advance=Decimal('1.0'),confirmations=2),
  hedge_decision(1,(Decimal('1.0'),Decimal('-0.6'),Decimal('-0.7')),adverse=Decimal('0.5'),advance=Decimal('1.0'),confirmations=2),
  hedge_decision(-1,(Decimal('0.5'),Decimal('0.6')),adverse=Decimal('0.5'),advance=Decimal('1.0'),confirmations=2),
 ]
 d4=[]
 for exit_premium in map(Decimal,map(str,ASSUMPTIONS['D4']['option_exit_premium_scenarios'])):
  for fee in map(Decimal,map(str,ASSUMPTIONS['D7']['fee_per_fill_krw_tiers'])):
   for slip in map(Decimal,map(str,ASSUMPTIONS['D7']['slippage_per_fill_krw_tiers'])):
    for spread in map(Decimal,map(str,ASSUMPTIONS['D7']['spread_cost_per_fill_krw_tiers'])):
     d4.append({'entry_premium_points':'10.0','exit_premium_points':str(exit_premium),'qty':1,'fills':2,'fee_per_fill_krw':str(fee),'slippage_per_fill_krw':str(slip),'spread_cost_per_fill_krw':str(spread),'net_pnl_krw':str(option_net_pnl(Decimal('10'),exit_premium,Decimal('250000'),1,2,fee,slip,spread))})
 # D5: event IDs deduplicate; second unique event stops the same synthetic day.
 event_ids=['S5-WHIP-001','S5-WHIP-001','S5-WHIP-002']; seen=set(); count=0; states=[]
 for event in event_ids:
  if event not in seen: seen.add(event); count+=1
  states.append({'event_id':event,'unique_count':count,'new_entry_allowed':count<2})
 # D6: the same gap episode cannot create a new entry after the 30-minute synthetic window.
 d6=[{'elapsed_minutes':m,'entry_window_open':m<=30,'session_end_close_all':m>=390} for m in (0,1,29,30,31,389,390)]
 # D7: two-sided/fresh/spread checks under provisional values.
 d7=[{'bid':b,'ask':a,'age_seconds':age,'eligible':b>0 and a>=b and age<=2 and (a-b)<=4.7} for b,a,age in ((10,10.5,1),(10,14.7,2),(10,14.71,2),(10,10.5,3),(0,1,1))]
 # D8: only actual fills may be closed; restart snapshot does not permit retry or entry.
 close_qty=max(0,3-1); d8={'filled_quantity':3,'already_closed_quantity':1,'remaining_close_quantity':close_qty,'restart_allows_blind_retry':False,'restart_allows_new_entry_before_reconciliation':False,'flat_required_before_reset':True}
 try:
  from core.strategy.track5_gap_divergence import Track5GapDivergence
  policy_gate=Track5GapDivergence.CURRENT_EXECUTION_POLICY_APPROVED
 except Exception: policy_gate=None
 payload={'schema_version':'a14-s5-assumed-synthetic-boundaries-v1','source_type':'SYNTHETIC + ASSUMED_SYNTHETIC','validation_only':True,'runtime_eligible':False,'production_runtime_eligible':False,'source_dataset':DATA_REL,'source_dataset_sha256':sha(data),'source_manifest_sha256':sha(manifest_path),'source_rows':len(rows),'assumptions_status':'TEMPORARY_EXPERIMENTAL_ONLY_NOT_USER_DECISIONS','assumptions':ASSUMPTIONS,'d2_gap_direction_matrix':d2,'d3_hedge_boundary_cases':d3,'d4_d7_option_pnl_cost_sensitivity':d4,'d5_whipsaw_idempotency':states,'d6_session_boundaries':d6,'d7_quote_boundaries':d7,'d8_restart_reconciliation':d8,'production_s5_entry_policy_approved':policy_gate,'kis_api_calls':0,'real_vts_enabled':False,'live_enabled':False,'order_submission_enabled':False,'summary':{'d2_cases':len(d2),'d3_cases':len(d3),'d4_cost_cases':len(d4),'d5_events':len(states),'d6_cases':len(d6),'d7_cases':len(d7),'d8_cases':1,'net_pnl_positive_cases':sum(Decimal(c['net_pnl_krw'])>0 for c in d4),'net_pnl_negative_cases':sum(Decimal(c['net_pnl_krw'])<0 for c in d4)},'limitations':['D2-D8 assumptions are experimental knobs, not user decisions or production policy.','D1 gap-up CALL BUY 1 / gap-down PUT BUY 1 and opposite-option BUY 1 are reused only as recorded structural decisions; no automatic simultaneous hedge.','Premium, multiplier, fees, slippage, spread, quote age, threshold and session rules are synthetic only.','The 155-row source fixture is itself SYNTHETIC and only anchors deterministic validation; no actual market or KIS identity claim.','Production S5 entry gate remains closed; no Production Runtime or order route invoked.'],'verdict':'VALIDATION_ONLY_PASS(scope=S5-D2-D8-assumed-synthetic-boundary-and-cost-harness)'}
 OUTPUT.parent.mkdir(parents=True,exist_ok=True); OUTPUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(payload,ensure_ascii=False,indent=2))
 return payload
if __name__=='__main__': run()\n