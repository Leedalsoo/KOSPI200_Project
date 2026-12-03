import argparse
import hashlib
import json
import sys
import tempfile
import zipfile
from collections import Counter
from datetime import date, datetime, time
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from application.composition.virtual_multi_leg_execution import (
 VirtualMultiLegExecutionBridge,
)
from environments.high_speed.replay_trace import ReplayLogMode
from environments.high_speed.virtual_runtime_replay import (
 HighSpeedVirtualRuntimeReplayRunner,
)
from environments.virtual.authoritative_vssf.execution_engine import ExecutionEngine

R=Path(__file__).resolve().parents[2]; K=ZoneInfo("Asia/Seoul"); S="track9_event_overnight_insurance"
CP=R/"config/validation_only/track9_independent_synthetic_contract_profile.json"
RP=R/"config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json"
OUT=R/"reports/synth/A10_S6_S9_STAGE4_1_SHADOW_REPLAY_20261203.json"
POL={"entry_evaluation_time":"15:00:00","entry_evaluation_timezone":"Asia/Seoul",
"entry_instrument_selection":"NEAREST_EXPIRY_SAME_STRIKE_ATM_PUT_CALL","pair_quantity_per_leg":1,
"opening_move_threshold":"0.01","opening_move_metric":"ABS((next_session_open-previous_close)/previous_close)",
"at_or_above_threshold_action":"CLOSE_INSURANCE","below_threshold_action":"STOP_LOSS","trailing_profit_exit":"NOT_USED"}
MISS={k:"MISSING" for k in ("kis_live_order_access","official_contract_multiplier","official_next_session_open",
"official_option_quotes","official_option_executions","official_previous_close","official_tradability",
"official_trading_calendar","official_virtual_account")}
def h(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def source(raw,man,zpath):
 raw,man,zpath=map(Path,(raw,man,zpath)); m=json.loads(man.read_text(encoding="utf-8"))
 if h(raw).lower()!=m["file_sha256"].lower() or h(zpath)!="eb78597df59de187cb198b2c65ea50bd5e4892ac92d1e2cc4577c98598b9e3c7": raise RuntimeError("SOURCE_SHA_MISMATCH")
 idx=[]; codes=set(); tr=Counter(); n=bad=0
 for line in raw.open(encoding="utf-8"):
  x=json.loads(line); n+=1; tr[x["tr_id"]]+=1
  if hashlib.sha256(x["payload"].encode()).hexdigest()!=x["payload_sha256"]: bad+=1
  if x["tr_id"]=="H0IOASP0": codes.add(x["instrument"])
  if x["tr_id"]!="H0UPCNT0" or x["instrument"]!="2001": continue
  f=x["payload"].split("|")[-1].split("^")
  if len(f)<3 or len(f[1])!=6 or not f[1].isdigit() or f[1]=="888888": continue
  ts=datetime.fromisoformat(x["received_at"]).astimezone(K)
  if ts.date()!=date(2026,11,13) or not time(9)<=ts.time().replace(tzinfo=None)<=time(15,31): continue
  px=Decimal(f[2])
  if px<=0: raise RuntimeError("BAD_INDEX_PRICE")
  idx.append({"ts":ts,"px":px,"seq":int(x["sequence"])})
 if n!=m["record_count"] or bad or len(idx)!=23332: raise RuntimeError(f"RAW_CHECK_FAILED:{n}:{bad}:{len(idx)}")
 rev=sum(b["ts"]<a["ts"] for a,b in pairwise(idx)); dup=len(idx)-len({x["seq"] for x in idx})
 if rev or dup: raise RuntimeError("INDEX_ORDER_DUPLICATE")
 with zipfile.ZipFile(zpath) as z:
  member=next(a for a in z.namelist() if a.endswith("fo_idx_code_mts.mst"))
  lines=z.read(member).decode("cp949").splitlines()
 opts=[]
 for line in lines:
  p=line.split("|")
  if len(p)<9 or p[7].strip()!="2001" or p[0] not in ("5","6") or "202612" not in p[3]: continue
  side="CALL" if p[3].strip().startswith("C ") else "PUT" if p[3].strip().startswith("P ") else None
  if side: opts.append({"side":side,"code":p[1].strip(),"strike":Decimal(p[5].strip()),"label":p[3].strip()})
 pre=[x for x in idx if x["ts"].time().replace(tzinfo=None)<time(15)]
 pairs={}
 for x in opts: pairs.setdefault(x["strike"],{})[x["side"]]=x
 cand=[(abs(k-pre[-1]["px"]),k,v) for k,v in pairs.items() if set(v)=={"PUT","CALL"}]
 _,strike,pair=min(cand,key=lambda x:(x[0],x[1]))
 if any(pair[s]["code"] not in codes for s in ("PUT","CALL")): raise RuntimeError("MASTER_RAW_CODE_MISMATCH")
 return {"idx":idx,"entry":pre[-1],"last":idx[-1],"strike":strike,"expiry":date(2026,12,10),
 "codes":{s:pair[s]["code"] for s in ("PUT","CALL")},"labels":{s:pair[s]["label"] for s in ("PUT","CALL")},
 "raw_sha":h(raw),"manifest_sha":h(man),"master_sha":h(zpath),"records":n,"tr":dict(tr),"bad":bad,
 "rev":rev,"dup":dup,"member":member}

def make_row(ts,spot,side,src,seq,scenario,group,underlying_source):
 strike,expiry=src["strike"],src["expiry"]; intrinsic=max(strike-spot,Decimal(0)) if side=="PUT" else max(spot-strike,Decimal(0))
 mid=Decimal(5)+intrinsic*Decimal(".35"); sym=f"SYNTHETIC_CONTRACT:S9-{expiry:%Y%m%d}-{side}-{strike}"
 expdt=datetime.combine(expiry,time(15,30),tzinfo=K); secs=max(1,int((expdt-ts).total_seconds()))
 return {"schema":"reference-canonical-market-tick-v1","provenance":"DERIVED_SCENARIO","synthetic":True,
 "scenario_metadata":{"contract_identity_authority":"SYNTHETIC_ONLY","dte_trading_days":18,"group_id":group,
 "identity_source_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED","instrument_family":"STANDARD","product_series":"MONTHLY",
 "regime":"NORMAL","scenario_id":scenario,"source_master_short_code":src["codes"][side],"validation_only":True},
 "tick":{"ask_price":float(mid+Decimal(".1")),"bid_price":float(mid-Decimal(".1")),"contract_class":"monthly",
 "contract_month":expiry.strftime("%Y%m"),"contract_multiplier":100000.0,"delta":-.5 if side=="PUT" else .5,
 "expiry":expiry.strftime("%Y%m%d"),"gamma":.01,"implied_volatility":.2,"instrument_id":None,
 "instrument_identity_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED","intrinsic_value":float(intrinsic),
 "last_price":float(mid),"option_observed_hour":ts.strftime("%H:%M:%S"),"option_source":"SYNTHETIC:DERIVED_SCENARIO",
 "option_type":side,"seq_id":seq,"source_instrument_code":sym,"strike_price":float(strike),"symbol":sym,
 "synthetic_contract_id":sym,"theoretical_mid_price":float(mid),"theta":-.01,"time_to_expiry_seconds":secs,
 "time_value":5.0,"timestamp":ts.isoformat(),"underlying_observed_hour":ts.strftime("%H:%M:%S"), "underlying_price":float(spot),"underlying_source":underlying_source,"underlying_symbol":"KOSPI200","vega":.1,"volume":100}}

def branch_run(name,open_px,src,tmp):
 scenario=f"A10_S9_STAGE4_1_{name.upper()}_20261203"; group=f"S9-OVERNIGHT-20261113-{name.upper()}"
 rows=[]; seq=1
 for x in src["idx"]:
  for side in ("PUT","CALL"):
   rows.append(make_row(x["ts"],x["px"],side,src,seq,scenario,group,"OBSERVED:KIS_H0UPCNT0")); seq+=1
 # Exact 15:00 overlay is anchored to the last source tick received before 15:00 (causal).
 for side in ("PUT","CALL"):
  rows.append(make_row(datetime(2026,11,13,15,0,tzinfo=K),src["entry"]["px"],side,src,seq,scenario,group,
  "SYNTHETIC:15_00_OVERLAY_FROM_LAST_PRE_ENTRY_INDEX_SNAPSHOT")); seq+=1
 for side in ("PUT","CALL"):
  rows.append(make_row(datetime(2026,11,16,9,0,tzinfo=K),open_px,side,src,seq,scenario,group,
  "SYNTHETIC:NEXT_SESSION_OPEN_SCENARIO")); seq+=1
 rows.sort(key=lambda x:(x["tick"]["timestamp"],x["tick"]["seq_id"]))
 data="".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in rows).encode(); ds_sha=hashlib.sha256(data).hexdigest()
 ds=tmp/("dataset_"+name); ds.mkdir(); (ds/"20261113.jsonl").write_bytes(data); close=src["last"]["px"]
 manifest={"schema_version":"q25-a2-1-s6-syn-evt-manifest-v1","source_type":"DERIVED_SCENARIO","provenance":"DERIVED_SCENARIO",
 "synthetic":True,"validation_only":True,"runtime_eligible":False,"production_runtime_eligible":False,"orders_allowed":False,
 "strategy_id":S,"strategy_code_version":"3.0","dataset_id":scenario,"dataset_file":"20261113.jsonl",
 "output_path":(ds/"20261113.jsonl").relative_to(R).as_posix(),"output_sha256":ds_sha,"dataset_sha256":ds_sha,
 "output_bytes":len(data),"rows":len(rows),"scenario_id":scenario,"scenario_ids":[scenario],"scenario_count":1,
 "scenario_regimes":{scenario:"NORMAL"},"entry_date":"2026-11-13","next_session_date":"2026-11-16",
 "expiry":"20261210","expiry_is_authoritative":False,"identity_source_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED",
 "validation_identity_namespace":"SYNTHETIC_CONTRACT:S9-","contract_profile_path":CP.relative_to(R).as_posix(),
 "contract_profile_sha256":h(CP),"risk_profile_path":RP.relative_to(R).as_posix(),"risk_profile_sha256":h(RP),
 "strategy_policy":POL,"official_data_status":MISS,
 "synthetic_reference_inputs":{"previous_official_close":str(close),
 "previous_official_close_provenance":"SYNTHETIC_PROXY_FROM_OBSERVED_FINAL_H0UPCNT0_TICK_NOT_OFFICIAL_CLOSE",
 "next_session_official_open":str(open_px),"next_session_official_open_provenance":"SYNTHETIC_NOT_OFFICIAL_OPEN"},
 "trading_calendar":{"authoritative":False,"calendar_id":"A10_S9_SYNTHETIC_CALENDAR_20261203","source_type":"SYNTHETIC",
 "timezone":"Asia/Seoul","trading_days":["2026-11-13","2026-11-16"]},
 "source_lineage":{"raw_sha256":src["raw_sha"],"raw_manifest_sha256":src["manifest_sha"],"master_sha256":src["master_sha"], "index_code":"2001","index_name":"KOSPI200","index_rows":len(src["idx"]),"entry_anchor_received_at":src["entry"]["ts"].isoformat(),
 "entry_anchor_price":str(src["entry"]["px"]),"last_index_received_at":src["last"]["ts"].isoformat(),
 "last_index_price":str(close),"master_codes":src["codes"],"master_labels":src["labels"]},
 "synthetic_overlay":{"option_prices":"intrinsic + 5.0 point time value; +/-0.1 point spread","fee_per_fill_krw":"125",
 "multiplier":"100000 synthetic scale","expiry":"monthly-calendar-derived, non-authoritative"},
 "notes":["Raw H0UPCNT0 index observations are preserved source; all option quotes are synthetic.",
 "Exact 15:00 overlay uses last causal pre-entry index snapshot; no look-ahead.",
 "Previous close is observed final-tick proxy, not official close; next open is synthetic.",
 "Official option executions, multiplier, tradability, fees, margin, calendar and account remain unverified."]}
 mp=tmp/(name+"_manifest.json"); mp.write_text(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
 if h(ds/"20261113.jsonl")!=ds_sha: raise RuntimeError("DATASET_HASH_MISMATCH")
 bridges=[]; old_e=ExecutionEngine.__init__; old_b=VirtualMultiLegExecutionBridge.__init__
 def fee_init(self,*,fee_calculator=None): old_e(self,fee_calculator=lambda command,price,quantity:Decimal(125))
 def cap(self,**kw): old_b(self,**kw); bridges.append(self)
 ExecutionEngine.__init__=fee_init; VirtualMultiLegExecutionBridge.__init__=cap
 runs=[]
 try:
  for mode in (ReplayLogMode.FAST,ReplayLogMode.DETAILED):
   rid=f"A10-S9-STAGE4-1-{name.upper()}-{mode.value}-20261203"; trace=tmp/(name+"_"+mode.value+".jsonl")
   runner=HighSpeedVirtualRuntimeReplayRunner(ds,run_id=rid,strategy_keys=((S,"3.0"),),validation_only_synthetic=True,
   validation_only_synthetic_manifest=mp,validation_only_s9_contract_profile=CP,validation_only_s9_risk_profile=RP,
   log_mode=mode,trace_output=trace if mode is ReplayLogMode.DETAILED else None)
   rep=runner.run(); b=next(x for x in reversed(bridges) if x.run_id==rid); fees=b.fee_ledger.snapshot(run_id=rid)
   runner.s9_validation_runtime_adapter.durable_state_store.release_writer_lease()
   ft=sum((x.fee_amount for x in fees),Decimal(0)); gross=Decimal(str(rep.realized_pnl))+Decimal(str(rep.unrealized_pnl)); net=Decimal(str(rep.net_pnl))
   state=runner.s9_strategy.state.state; reason=runner.s9_strategy.state.exit_reason
   lots=tuple(runner.s9_runtime_snapshot["open_lots"]); pos=dict(runner.s9_runtime_snapshot["account_positions"])
   failures=[{"strategy_id":x.strategy_id,"runtime_failures":x.runtime_failures} for x in rep.strategy_status if x.strategy_id==S and x.runtime_failures]
   if rep.signals!=2 or rep.routed!=4 or rep.filled!=4 or rep.rejected or state!="OVERNIGHT_INSURANCE_CLOSED" or lots or pos or len(fees)!=4 or ft!=500 or net!=gross-ft or failures:
    raise AssertionError(f"RUN_FAIL:{name}:{mode.value}:{rep.signals}:{rep.routed}:{rep.filled}:{rep.rejected}:{state}:{len(lots)}:{pos}:{ft}:{gross}:{net}:{failures}")
   runs.append({"mode":mode.value,"run_id":rid,"events":rep.events,"signals":rep.signals,"routed":rep.routed,"filled":rep.filled,
    "rejected":rep.rejected,"runtime_failures":failures,"strategy_state":state,"exit_reason":reason,"open_lots":len(lots),
    "account_positions":pos,"realized_pnl_krw":str(rep.realized_pnl),"unrealized_pnl_krw":str(rep.unrealized_pnl),
    "gross_pnl_krw":str(gross),"fee_records":len(fees),"fee_total_krw":str(ft),"net_pnl_krw":str(net),
    "trace_status":rep.trace_status,"trace_sha256":h(trace) if mode is ReplayLogMode.DETAILED else None})
 finally:
  ExecutionEngine.__init__=old_e; VirtualMultiLegExecutionBridge.__init__=old_b
 keys=("events","signals","routed","filled","rejected","runtime_failures","strategy_state","exit_reason","open_lots",
 "account_positions","realized_pnl_krw","unrealized_pnl_krw","gross_pnl_krw","fee_records","fee_total_krw","net_pnl_krw")
 if any(runs[0][k]!=runs[1][k] for k in keys): raise AssertionError("FAST_DETAILED_PARITY")
 reason=runs[0]["exit_reason"] or ""; expected="AT_OR_ABOVE_1PCT_CLOSE_INSURANCE" if name=="close_insurance" else "BELOW_1PCT_STOP_LOSS"
 if expected not in reason: raise AssertionError("WRONG_EXIT_BRANCH:"+reason)
 return {"branch":name,"expected_action":name.upper(),"scenario_id":scenario,"dataset_rows":len(rows),
 "dataset_sha256":ds_sha,"previous_close_proxy":str(close),"next_open_synthetic":str(open_px),
 "opening_move":str((open_px-close)/close),"runs":runs}

def main():
 p=argparse.ArgumentParser(); p.add_argument("--raw-file",required=True); p.add_argument("--raw-manifest",required=True); p.add_argument("--master-zip",required=True); a=p.parse_args()
 if OUT.exists() or OUT.with_suffix(OUT.suffix+".sha256").exists(): raise SystemExit("REFUSE_OVERWRITE_REPORT")
 src=source(a.raw_file,a.raw_manifest,a.master_zip); close=src["last"]["px"]
 with tempfile.TemporaryDirectory(prefix="a10_s41_",dir=R/"reports/synth") as td:
  t=Path(td); results=[branch_run("close_insurance",close*Decimal("1.012"),src,t),
  branch_run("stop_loss",close*Decimal("1.005"),src,t)]
 evidence={"schema_version":"a10-s6-s9-stage4-1-shadow-replay-v1",
 "verdict":"VALIDATION_ONLY_PASS(scope=S6 reused No.1954 + S9 preserved-index anchored synthetic overlay)",
 "validation_only":True,"candidate_scope":["S6","S9"],"candidate_order":["S6","S9"],
 "execution_unit":"one strategy / one contract; sequential isolated validation only","manifest_hash_policy":"Temporary manifest output_path is run-specific; dataset and detailed trace SHA-256 are stable replay artifacts.",
 "s6_reused":{"notion":"No.1954","verdict":"VALIDATION_ONLY_PASS(scope=synthetic_premium_overlay_full_lifecycle)",
 "raw_sha256":"e1267bfe1e6d0638044f395f43a6ada525423c1c18920369f3ee0707ba2d8a40",
 "raw_manifest_sha256":"572245f40603b001b4791f8b8283966a4de79e0ae6188b09a4ba61ecbbd53cc2",
 "master_sha256":"eb78597df59de187cb198b2c65ea50bd5e4892ac92d1e2cc4577c98598b9e3c7", "dataset_sha256":"72a04ed4e148885d046b14b7b927562ffc09a9b3077542549f3daba277291b1a",
 "trace_sha256":"fcffd4b5a3c3822ef6f5f8869c80cf23c1d158d14c98f90bc3017608f133a8f0",
 "events":59475,"signals":4,"fills":4,"rejected":0,"runtime_failures":0,"final_flat":True,"first_rank":5,"timeout_split":"per_order"},
 "s9_source_audit":{"raw_sha256":src["raw_sha"],"raw_manifest_sha256":src["manifest_sha"],"master_sha256":src["master_sha"],
 "raw_record_count":src["records"],"tr_id_counts":src["tr"],"index_observations":len(src["idx"]),"payload_hash_mismatches":src["bad"],
 "time_reversals":src["rev"],"duplicate_sequences":src["dup"],"entry_anchor_time":src["entry"]["ts"].isoformat(),
 "entry_anchor_price":str(src["entry"]["px"]),"last_index_time":src["last"]["ts"].isoformat(),"last_index_price":str(close),
 "selected_atm_strike":str(src["strike"]),"master_codes":src["codes"],"master_labels":src["labels"],
 "master_codes_in_raw_quotes":True,"h0iocnt0_execution_records":src["tr"].get("H0IOCNT0",0)},
 "s9_shadow_replay":results,"acceptance":{"s6_reused":"PASS","s9_exact_15_00_entry":"PASS","s9_atm_pair":"PASS",
 "s9_close_insurance":"PASS","s9_stop_loss":"PASS","s9_fast_detailed_parity":"PASS","s9_fee_inclusive_pnl":"PASS","s9_final_flat":"PASS"},
 "unverified":["No official previous close/next open; previous close is final-tick proxy and next open synthetic.",
 "No H0IOCNT0 option executions; option quotes/IV/Greeks synthetic.","Expiry calendar, multiplier, tradability, fees, margin, account, slippage and broker ACK unverified.",
 "No KIS API, REAL_VTS, Live, real account, broker order API, collector restart or new collection."],
 "production_runtime_eligible":False,"kis_api_allowed":False,"real_vts_allowed":False,"live_orders_allowed":False,"real_account_allowed":False}
 OUT.write_text(json.dumps(evidence,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
 digest=h(OUT); OUT.with_suffix(OUT.suffix+".sha256").write_text(f"{digest}  {OUT.name}\n",encoding="ascii")
 print(json.dumps({"output":str(OUT.relative_to(R)),"sha256":digest,"verdict":evidence["verdict"],
 "index_observations":len(src["idx"]),"events_per_branch":results[0]["runs"][0]["events"],
 "branches":[{"branch":x["branch"],"signals":x["runs"][0]["signals"],"fills":x["runs"][0]["filled"],
 "fee_total":x["runs"][0]["fee_total_krw"],"net_pnl":x["runs"][0]["net_pnl_krw"],
 "exit_reason":x["runs"][0]["exit_reason"]} for x in results]},ensure_ascii=False),flush=True)
if __name__=="__main__": main()
