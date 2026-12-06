from __future__ import annotations
import hashlib, itertools, json, sys
from decimal import Decimal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
OUT=ROOT/'reports/synth/A14_S1_S2_S7_S8_COST_SLIPPAGE_SENSITIVITY_20261207.json'
MANIFESTS={s:ROOT/f'reports/synth/A13_{s}_STRATEGY_MANIFEST_20261206.json' for s in ('S1','S2','S7','S8')}
TIERS=(Decimal('0'),Decimal('125'),Decimal('1000'))
SPREAD=(Decimal('0'),Decimal('125'),Decimal('500'))

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 rows=[]
 for sid,path in MANIFESTS.items():
  manifest=json.loads(path.read_text(encoding='utf-8-sig'))
  price=ROOT/manifest['price_path']['path']
  if not price.is_file() or sha(price)!=manifest['price_path']['sha256']: raise ValueError(f'{sid}_PRICE_PATH_HASH_MISMATCH')
  records=[json.loads(x) for x in price.read_text(encoding='utf-8').splitlines() if x.strip()]
  if not records: raise ValueError(f'{sid}_SYNTHETIC_PRICE_PATH_EMPTY')
  if sid=='S1': leg_count=len({r['role'] for r in records}); group_count=1
  elif sid=='S2': leg_count=len({r['leg_role'] for r in records}); group_count=1
  else:
   group_ids=sorted({r['scenario_metadata']['group_id'] for r in records})
   leg_count=len({r['scenario_metadata']['leg_id'] for r in records})
   group_count=len(group_ids)
  if leg_count<2: raise ValueError(f'{sid}_SYNTHETIC_LEG_COUNT_INVALID')
  if sid in {'S1','S2'} and any(r.get('source','SYNTHETIC:DERIVED_SCENARIO') not in {'SYNTHETIC:DERIVED_SCENARIO','SYNTHETIC'} for r in records): raise ValueError(f'{sid}_PROVENANCE_INVALID')
  if sid in {'S7','S8'} and any(r['scenario_metadata'].get('runtime_eligible') is not False for r in records): raise ValueError(f'{sid}_RUNTIME_AUTHORITY_INVALID')
  fills_per_round_trip=2*leg_count
  cases=[]
  for fee,slip,spread in itertools.product(TIERS,TIERS,SPREAD):
   fee_cost=fee*fills_per_round_trip
   slip_cost=slip*fills_per_round_trip
   spread_cost=spread*fills_per_round_trip
   cases.append({'fee_per_fill_krw':str(fee),'slippage_per_fill_krw':str(slip),'spread_cost_per_fill_krw':str(spread),'round_trip_fills':fills_per_round_trip,'fee_cost_krw':str(fee_cost),'slippage_cost_krw':str(slip_cost),'spread_cost_krw':str(spread_cost),'total_cost_krw':str(fee_cost+slip_cost+spread_cost),'break_even_gross_pnl_krw':str(fee_cost+slip_cost+spread_cost)})
  rows.append({'strategy_id':sid,'source_path':manifest['price_path']['path'],'source_sha256':sha(price),'source_rows':len(records),'synthetic_leg_count_per_group':leg_count,'synthetic_group_count':group_count,'assumed_quantity_per_leg':1,'fills_per_round_trip_per_group':fills_per_round_trip,'cases':cases,'source_type':'SYNTHETIC','runtime_eligible':False})
 payload={'schema_version':'a14-s1-s2-s7-s8-cost-sensitivity-v1','source_type':'SYNTHETIC + ASSUMED_SYNTHETIC','validation_only':True,'runtime_eligible':False,'production_runtime_eligible':False,'strategies':rows,'case_count_per_strategy':len(rows[0]['cases']),'assumed_cost_tiers':{'fee_per_fill_krw':list(map(str,TIERS)),'slippage_per_fill_krw':list(map(str,TIERS)),'spread_cost_per_fill_krw':list(map(str,SPREAD))},'kis_api_calls':0,'real_vts_enabled':False,'live_enabled':False,'order_submission_enabled':False,'operational_config_mutated':False,'limitations':['This isolates execution-cost sensitivity and break-even cost envelopes; it does not infer gross strategy PnL or replay natural strategy signals.','Fee, slippage, spread cost and quantity are ASSUMED_SYNTHETIC, not user decisions or official account tariffs.','Contract multipliers and identity namespaces are validation-only; S2 U17 remains unresolved.','S1/S2/S7/S8 production candidate/activation status is unchanged.'],'verdict':'VALIDATION_ONLY_PASS(scope=S1-S2-S7-S8-synthetic-execution-cost-envelope)'}
 OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'verdict':payload['verdict'],'case_count_per_strategy':payload['case_count_per_strategy'],'strategies':[{'strategy_id':r['strategy_id'],'legs':r['synthetic_leg_count_per_group'],'groups':r['synthetic_group_count'],'fills':r['fills_per_round_trip_per_group'],'min_cost':r['cases'][0]['total_cost_krw'],'max_cost':r['cases'][-1]['total_cost_krw'],'source_sha256':r['source_sha256']} for r in rows]},ensure_ascii=False,indent=2))
 return payload
if __name__=='__main__': run()
