import json
import os
import sys
import time
import traceback
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import (
 attach_standard_automated_loop,
)
from application.composition.track9_validation_only_runtime_adapter import (
 Track9ValidationOnlyRuntimeAdapter,
)
from application.composition.validation_only_portfolio_adapter_state import (
 capture_validation_only_adapter_states,
 restore_validation_only_adapter_states,
)
from application.composition.validation_only_portfolio_runtime_checkpoint import (
 PortfolioRuntimeCheckpointIdentity,
 SqliteValidationOnlyPortfolioRuntimeCheckpointStore,
 ValidationOnlyPortfolioRuntimeCheckpointCoordinator,
)
from application.composition.stage13_replay_paths import resolve_stage13_output_directory
from application.composition.validation_only_portfolio_runtime_snapshot import (
 ValidationOnlyPortfolioRuntimeSnapshotAdapter,
)
from application.composition.validation_only_runtime_auto_stop_switch import (
 PersistedRuntimeStopState,
 ValidationOnlyRuntimeAutoStopSwitch,
)
from core.risk.risk_guard import RiskGuard
from core.risk.validation_only_portfolio_risk_engine import (
 ValidationOnlyPortfolioRiskEngine,
)
from core.strategy.standard_registry import STANDARD_STRATEGY_KEYS
from core.strategy.track6_order_lifecycle import Track6LifecycleConfig
from environments.high_speed.a23_common_market_strategy_adapters import (
 A23Track6CommonMarketExecutionGate,
)
from environments.high_speed.a23_s4_terminal_quote_sidecar_generator import (
 generate_s4_terminal_quote_sidecar,
)
from environments.high_speed.a23_s8_common_market_adapter import (
 A23S8CommonMarketReplaySourceAdapter,
 A23S8CommonMarketValidationAdapter,
)
from environments.high_speed.a23_stage13_s1_common_base_input import (
 build_stage13_s1_common_base_input,
)
from environments.high_speed.synthetic_portfolio_terminal_liquidation import (
 SyntheticPortfolioTerminalLiquidator,
 liquidate_strategy_expiry_snapshot,
 publish_s4_futures_quotes_for_batch,
)
from environments.high_speed.synthetic_portfolio_timeline import (
 SyntheticPortfolioReplaySource,
 SyntheticPortfolioReplayTimeline,
)
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import (
 SyntheticRuntimeSources,
 build_synthetic_option_master_from_sources,
)
from environments.high_speed.track6_validation_outbox_store import (
 Track6ValidationOutboxStore,
)
from environments.high_speed.track6_validation_state_store import (
 Track6ValidationStateStore,
)
from environments.high_speed.validation_only_s2_common_market_adapter import (
 Track2CommonMarketValidationAdapter,
)
from environments.high_speed.validation_only_track1_input import (
 S1ValidationOnlyRuntimeInputAdapter,
)
from environments.high_speed.validation_only_track7_execution import (
 S7ValidationOnlyRuntimeAdapter,
)
from environments.high_speed.validation_only_trading_calendar import (
 load_validation_only_trading_calendar,
)

root=Path(__file__).resolve().parents[2]; run_id=os.environ.get('A23_STAGE13_RUN_ID','A23-STAGE13-S1-S9-3M-250M-20261231-R32'); out=resolve_stage13_output_directory(root, run_id, os.environ.get('A23_STAGE13_OUTPUT_DIRECTORY')); out.mkdir(parents=True,exist_ok=True); base=root/'data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026'
s2root=root/'data/derived_scenario/a23_s2_common_market_3m_trend_up_seed20261026_v3'; s6root=root/'data/derived_scenario/a23_s6_common_market_weekly_sidecar_3m_trend_up_seed20261026'; s7root=root/'data/derived_scenario/a23_s7_weekly_sidecar_3m_trend_up_seed20261026'; s8root=root/'data/derived_scenario/a23_s8_common_market_3m_trend_up_seed20261026_v3'; s9root=Path(r'D:\A23\Temp\stage13_data_audit\s9_quote_only')
s6manifest=root/'config/validation_only/a23_portfolio_common_market/s6_sidecar_manifest.json'; s6profile=root/'config/validation_only/a23_portfolio_common_market/s6_common_market_risk_profile.json'; s9contract=root/'config/validation_only/track9_independent_synthetic_contract_profile.json'; s9risk=root/'config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json'
configured_initial_capital=Decimal(os.environ.get('A23_STAGE13_INITIAL_CAPITAL_KRW','250000000'))
if not configured_initial_capital.is_finite() or configured_initial_capital <= 0:
 raise ValueError('STAGE13_INITIAL_CAPITAL_MUST_BE_POSITIVE_FINITE')
capital_millions=int(configured_initial_capital/Decimal(1000000))
track6_state_root=out/'track6_state'
track6_outbox_root=out/'track6_outbox'
track6_state_root.mkdir(parents=True,exist_ok=True)
track6_outbox_root.mkdir(parents=True,exist_ok=True)
stop_after_batches=int(os.environ.get('A23_STAGE13_STOP_AFTER_BATCHES','0') or 0)
checkpoint_interval=int(os.environ.get('A23_STAGE13_CHECKPOINT_INTERVAL','250') or 250)
def dump(name,obj): (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
try:
 base_adapter=SyntheticReplayAdapter(base); s6_adapter=SyntheticReplayAdapter(s6root,manifest_path=s6manifest); s7_adapter=SyntheticReplayAdapter(s7root,manifest_path=s7root/'manifest.json'); s9_adapter=SyntheticReplayAdapter(s9root,manifest_path=s9root/'manifest.json')
 s8=A23S8CommonMarketValidationAdapter(base_dataset=base,dataset=s8root,manifest_path=s8root/'manifest.json',risk_profile_path=s8root/'risk_profile.json')
 s8_source=A23S8CommonMarketReplaySourceAdapter(dataset=s8root,validation_adapter=s8)
 master=build_synthetic_option_master_from_sources(((base,base_adapter),(s6root,s6_adapter),(s7root,s7_adapter),(s8root,s8_source),(s9root,s9_adapter)))
 source_manifest_sha256=sha256((base/'manifest.json').read_bytes()).hexdigest()
 option_master_payload=json.dumps([str(item) for item in master.list_contract_identities()],ensure_ascii=False,separators=(',',':'))
 account_id='ACC-VSSF-001'
 identity=PortfolioRuntimeCheckpointIdentity(run_id=run_id,runtime_id=run_id,account_id=account_id,option_master_sha256=sha256(option_master_payload.encode('utf-8')).hexdigest(),source_manifest_sha256=source_manifest_sha256,scenario_id=str(base_adapter.manifest['scenario_id']),risk_policy_id='A23_SYNTHETIC_PORTFOLIO_MARGIN_50_V1',margin_cap='0.50',seed='20261026')
 checkpoint_store=SqliteValidationOnlyPortfolioRuntimeCheckpointStore(out/'portfolio_runtime_checkpoints.sqlite3')
 snapshot_adapter=ValidationOnlyPortfolioRuntimeSnapshotAdapter(source_namespace='SYNTHETIC:STAGE13',account_id=account_id,execution_source_id='SYNTHETIC:STAGE13-VSSF')
 checkpoint_coordinator=ValidationOnlyPortfolioRuntimeCheckpointCoordinator(store=checkpoint_store,snapshot_adapter=snapshot_adapter,interval_batches=checkpoint_interval)
 checkpoint=checkpoint_coordinator.load_latest(identity)
 if checkpoint is not None: checkpoint_coordinator.restore_durable_stores(checkpoint)
 s2=Track2CommonMarketValidationAdapter(base_dataset=base,sidecar_manifest_path=s2root/'manifest.json',profile_path=root/'config/validation_only/track2/synthetic_scenario_profile.v1.json'); s2_registered=s2.register_quote_scenario_contracts(master)
 s6=A23Track6CommonMarketExecutionGate(base_dataset=base,sidecar_dataset=s6root,manifest_path=s6manifest,risk_profile_path=s6profile)
 s7=S7ValidationOnlyRuntimeAdapter(dataset=s7root,manifest_path=s7root/'manifest.json',risk_profile_path=s7root/'risk_profile.json')
 track6_state_store=Track6ValidationStateStore(track6_state_root,run_id=run_id)
 track6_outbox_store=Track6ValidationOutboxStore(track6_outbox_root,run_id=run_id)
 s9=Track9ValidationOnlyRuntimeAdapter(dataset=s9root,manifest_path=s9root/'manifest.json',contract_profile_path=s9contract,risk_profile_path=s9risk,durable_state_store_path=out/'s9_validation_state.sqlite3')
 s1_evidence=build_stage13_s1_common_base_input(repo_root=root,base_root=base,overwrite=False)
 s1=S1ValidationOnlyRuntimeInputAdapter(manifest_path=root/'config/validation_only/a23_stage13_s1_common_base_runtime_input/manifest.json',root=root)
 calendar=load_validation_only_trading_calendar(s6manifest,s6root)
 sources=SyntheticRuntimeSources(calendar=calendar,source_manifest_sha256=sha256((base/'manifest.json').read_bytes()).hexdigest(),scenario_id=base_adapter.manifest['scenario_id'])
 daily_context_path=root/'reports/validation/A23_STAGE13_TRACK5_DAILY_CONTEXT_AUDIT_20261230.json'
 daily_context_payload=json.loads(daily_context_path.read_text(encoding='utf-8'))
 daily_contexts=daily_context_payload['contexts']
 daily_context_applied_days=set(); daily_context_audit=[]
 bootstrap=create_virtual_runtime_bootstrap(option_master=master,initial_capital=float(configured_initial_capital),risk_guard_status_source=sources,run_id=run_id,validation_candidate_id=f'{run_id}:CANDIDATE')
 account_before_attach=bootstrap.bundle.account.snapshot(); cash_before_attach=account_before_attach.balances['cash']
 if bootstrap.automated_loop is not None: bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)
 account_after_attach=bootstrap.bundle.account.snapshot()
 risk=ValidationOnlyPortfolioRiskEngine(margin_engine=bootstrap.risk_engine.margin_engine,synthetic_runtime_sources=sources,validation_only=True,margin_cap=Decimal('0.50'))
 class MemoryStopStateStore:
  def load(self): return None
  def trip(self,reason,tripped_at): return PersistedRuntimeStopState(tripped_at,(reason,))
 stop_switch=ValidationOnlyRuntimeAutoStopSwitch(risk_guard=RiskGuard(),risk_engine=bootstrap.risk_engine,state_store=MemoryStopStateStore())
 loop=attach_standard_automated_loop(bootstrap,strategy_keys=STANDARD_STRATEGY_KEYS,run_id=run_id,synthetic_runtime_sources=sources,track4_greeks_provider=sources,risk_guard_status_source=sources,validation_only_track2_runtime_adapter=s2,validation_only_track6_execution_gate=s6,validation_only_track6_lifecycle_config=Track6LifecycleConfig(first_rank=5,timeout_split='per_order'),validation_only_track6_state_store=track6_state_store,validation_only_track6_outbox_store=track6_outbox_store,validation_only_s7_runtime_adapter=s7,validation_only_s8_runtime_adapter=s8,validation_only_s9_runtime_adapter=s9,validation_only_portfolio_risk_engine=risk,validation_only_track1_input_adapter=s1,validation_only_runtime_stop_switch=stop_switch,risk_engine=bootstrap.risk_engine,validation_only_portfolio_mode=True,validation_only_track6_checkpoint_restore_authorized=checkpoint is not None)
 s4dir=out/'s4_terminal_quote_sidecar'; s4manifest=generate_s4_terminal_quote_sidecar(base,s4dir); s4payload=json.loads(s4manifest.read_text(encoding='utf-8')); s4quotes=defaultdict(list)
 for entry in s4payload['output_files']:
  p=s4manifest.parent/entry['path']; raw=p.read_bytes(); assert len(raw)==entry['bytes'] and sha256(raw).hexdigest()==entry['sha256']
  for line in raw.decode('utf-8').splitlines():
   if line.strip():
    record=base_adapter.adapt_record(json.loads(line)); tick=SimpleNamespace(**record['tick']); assert tick.quote_only is True; s4quotes[str(tick.timestamp)].append(tick)
 timeline=SyntheticPortfolioReplayTimeline((SyntheticPortfolioReplaySource('BASE',base,base_adapter),SyntheticPortfolioReplaySource('S2',s2root,SyntheticReplayAdapter(s2root)),SyntheticPortfolioReplaySource('S6',s6root,s6_adapter),SyntheticPortfolioReplaySource('S7',s7root,SyntheticReplayAdapter(s7root,manifest_path=s7root/'manifest.json')),SyntheticPortfolioReplaySource('S8',s8root,s8_source),SyntheticPortfolioReplaySource('S9',s9root,s9_adapter)))
 original=loop.strategy_to_decision.arbitrate; signal_counts=Counter(); non_execution_signal_counts=Counter(); source_counts=Counter(); decisions=0
 def capture(*args,**kwargs):
  global decisions
  result=original(*args,**kwargs); decisions+=len(result.multi_leg_decisions)
  for sig in result.canonical_signals: signal_counts[str(sig.track_id)]+=1
  for evaluation in getattr(result,'non_execution_evaluations',()):
   sid=str(getattr(evaluation.context,'strategy_id','UNKNOWN')); signal_counts[sid]+=1; non_execution_signal_counts[sid]+=1
  return result
 loop.strategy_to_decision.arbitrate=capture
 bridge=loop.multi_leg_bridge
 runtime=bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
 strategy_registry=loop.strategy_hub._orchestrator._registry
 adapters={'s2':s2,'s6':s6,'s7':s7,'s8':s8,'s9':s9}
 initial_cash=bootstrap.bundle.account.snapshot().balances['cash']
 next_batch_index=1; elapsed_before_checkpoint=0.0; last_saved_checkpoint=checkpoint
 s2_terminal_quote_rows=0; s2_terminal_close_results=[]; s2_terminal_snapshots_seen=[]
 batches=events=published=0; peak_margin=Decimal(0); min_cash=initial_cash; peak_cash=initial_cash; max_drawdown=Decimal(0)
 if checkpoint is not None:
  restored=checkpoint_coordinator.restore_runtime(checkpoint,runtime=runtime,bridge=bridge,market=bootstrap.bundle.market,synthetic_sources=sources,strategy_registry=strategy_registry,orchestrator=loop.strategy_hub)
  restore_validation_only_adapter_states(adapters,restored['adapter_states'],position_lot_store=bridge.position_lot_store,runtime_input_provider=loop.standard_runtime_input_provider)
  runner_state=restored['runner_state']
  next_batch_index=int(restored['replay_cursor']['next_batch_index'])
  batches=int(runner_state['batches']); events=int(runner_state['events']); published=int(runner_state['published'])
  signal_counts.update(runner_state['signal_counts']); non_execution_signal_counts.update(runner_state['non_execution_signal_counts']); source_counts.update(runner_state['source_counts'])
  decisions=int(runner_state['decisions']); peak_margin=Decimal(runner_state['peak_margin']); min_cash=Decimal(runner_state['min_cash']); peak_cash=Decimal(runner_state['peak_cash']); max_drawdown=Decimal(runner_state['max_drawdown'])
  initial_cash=Decimal(runner_state['initial_cash'])
  daily_context_applied_days=set(runner_state['daily_context_applied_days']); daily_context_audit=list(runner_state['daily_context_audit'])
  s2_terminal_quote_rows=int(runner_state['s2_terminal_quote_rows']); s2_terminal_snapshots_seen=list(runner_state['s2_terminal_snapshots_seen']); s2_terminal_close_results=list(runner_state['s2_terminal_close_results'])
  elapsed_before_checkpoint=float(runner_state['elapsed_seconds'])
 started=time.time()
 dump('progress.json',{'status':('REPLAY_RESUMED' if checkpoint is not None else 'REPLAY_STARTED'),'run_id':run_id,'batches':batches,'next_batch_index':next_batch_index,'initial_capital_krw':str(configured_initial_capital),'starting_cash_krw':str(initial_cash),'cash_before_attach_krw':str(cash_before_attach),'attach_cash_delta_krw':str(Decimal(str(initial_cash))-Decimal(str(cash_before_attach))),'account_before_attach':str(account_before_attach),'account_after_attach':str(account_after_attach),'option_master_contracts':len(master.list_contract_identities()),'s2_registered_contracts':s2_registered,'s4_terminal_quote_rows':sum(map(len,s4quotes.values())),'s1_event_count':s1_evidence['event_count'],'s1_dataset_sha256':s1_evidence['dataset_sha256'],'track5_daily_context_file_sha256':sha256(daily_context_path.read_bytes()).hexdigest(),'track5_daily_context_audit':daily_context_audit,'s1_input_evidence':s1_evidence,'s4_terminal_timestamps':len(s4quotes),'risk_policy_id':risk.validation_policy_id,'margin_cap':str(risk.margin_cap)})
 for batch_index,batch in enumerate(timeline.batches(),start=1):
  if batch_index < next_batch_index: continue
  trading_day=batch.timestamp.date().isoformat()
  if batch.timestamp.strftime('%H:%M:%S') >= '09:00:00' and trading_day not in daily_context_applied_days:
   daily_context_applied_days.add(trading_day); context=daily_contexts.get(trading_day)
   if context is None:
    daily_context_audit.append({'trading_date':trading_day,'status':'NO_PRIOR_CLOSE'})
   else:
    sources.set_track5_daily_context(trading_date=batch.timestamp.date(),open_price=Decimal(context['open_price']),previous_close=Decimal(context['previous_close']))
    daily_context_audit.append({'trading_date':trading_day,'status':'APPLIED','open_price':context['open_price'],'previous_close':context['previous_close'],'gap_points':context['gap_points'],'open_observed_at':context['open_observed_at'],'previous_close_observed_at':context['previous_close_observed_at']})
  extra=tuple(s4quotes.get(batch.timestamp.isoformat(),()))
  if extra: batch=replace(batch,option_ticks=batch.option_ticks+extra,source_strategy_ids=tuple(sorted(set(batch.source_strategy_ids)|{'S4_TERMINAL_QUOTES'})))
  batches+=1; events+=len(batch.option_ticks); source_counts.update(batch.source_strategy_ids); published+=sum(1 for tick in batch.option_ticks if getattr(tick,'quote_only',False) is not True and getattr(tick,'volume',None) is not None)
  terminal_context_tick=None
  if batch.timestamp.isoformat()==str(s4payload.get('final_terminal_timestamp') or ''):
   expected_scenario=str((s4payload.get('scenario_ids') or [''])[0])
   terminal_context_tick=next((tick for tick in batch.option_ticks if getattr(tick,'quote_only',False) is not True and str(getattr(tick,'scenario_id','') or '')==expected_scenario),None)
   if terminal_context_tick is None: raise RuntimeError('STAGE13_S4_TERMINAL_CANONICAL_CONTEXT_TICK_MISSING')
  timeline.publish_batch(batch,market=bootstrap.bundle.market,runtime_sources=sources,context_tick=terminal_context_tick)
  s4_futures_quotes=publish_s4_futures_quotes_for_batch(bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime.order_book,batch.option_ticks,market=bootstrap.bundle.market)
  terminal_meta=s2.terminal_quote_snapshots.get(batch.timestamp.isoformat())
  if terminal_meta is not None:
   primed=s2.prime_terminal_quotes(market=bootstrap.bundle.market,runtime_sources=sources,timestamp=batch.timestamp.isoformat(),expiry_scope=terminal_meta.get('expiry_scope'))
   if primed != int(terminal_meta['rows']): raise RuntimeError(f'S2_TERMINAL_QUOTE_PRIME_COUNT_MISMATCH:{batch.timestamp.isoformat()}:{primed}:{terminal_meta["rows"]}')
   s2_terminal_quote_rows+=primed; s2_terminal_snapshots_seen.append(batch.timestamp.isoformat())
   closes=liquidate_strategy_expiry_snapshot(bridge,strategy_id='track2_asymmetric_trap',expiry_scope=terminal_meta.get('expiry_scope'),horizon_day=batch.timestamp.strftime('%Y%m%d'),execute_plan=loop.multi_leg_executor,on_execution_result=loop.strategy_hub.on_execution_result)
   s2_terminal_close_results.extend(closes)
  bal=bootstrap.bundle.account.snapshot().balances; peak_margin=max(peak_margin,Decimal(str(bal.get('margin_used',0)))); cash_now=Decimal(str(bal.get('cash',initial_cash))); min_cash=min(min_cash,cash_now); peak_cash=max(peak_cash,cash_now); max_drawdown=max(max_drawdown,peak_cash-cash_now)
  if batches%checkpoint_interval==0:
   runner_state={'batches':batches,'events':events,'published':published,'signal_counts':dict(signal_counts),'non_execution_signal_counts':dict(non_execution_signal_counts),'source_counts':dict(source_counts),'decisions':decisions,'peak_margin':str(peak_margin),'min_cash':str(min_cash),'peak_cash':str(peak_cash),'max_drawdown':str(max_drawdown),'initial_cash':str(initial_cash),'daily_context_applied_days':sorted(daily_context_applied_days),'daily_context_audit':daily_context_audit,'s2_terminal_quote_rows':s2_terminal_quote_rows,'s2_terminal_snapshots_seen':s2_terminal_snapshots_seen,'s2_terminal_close_results':json.loads(json.dumps(s2_terminal_close_results,ensure_ascii=False,default=str)),'elapsed_seconds':round(elapsed_before_checkpoint+time.time()-started,2)}
   saved=checkpoint_coordinator.checkpoint_if_due(completed_batch_index=batches,timestamp=batch.timestamp.isoformat(),snapshot_context={'runtime':runtime,'bridge':bridge,'market':bootstrap.bundle.market,'synthetic_sources':sources,'strategy_registry':strategy_registry,'orchestrator':loop.strategy_hub,'identity':identity,'replay_cursor':{'last_timestamp':batch.timestamp.isoformat()},'adapter_states':capture_validation_only_adapter_states(adapters),'runner_state':runner_state},durable_store_specs={'track6_state':{'kind':'directory','source_path':track6_state_store.root,'backup_path':out/'checkpoint_backups'/'track6_state'},'track6_outbox':{'kind':'directory','source_path':track6_outbox_store.root,'backup_path':out/'checkpoint_backups'/'track6_outbox'},'s9_state':{'kind':'sqlite','source_path':s9.durable_state_store.path,'backup_path':out/'checkpoint_backups'/'s9_validation_state.sqlite3'}})
   if saved is None: raise RuntimeError('STAGE13_EXPECTED_CHECKPOINT_NOT_CREATED')
   next_batch_index=saved.batch_index; checkpoint=saved; last_saved_checkpoint=saved
   dump('progress.json',{'status':'REPLAY_RUNNING','run_id':run_id,'period_months':3,'total_batches':5193,'batches':batches,'next_batch_index':saved.batch_index,'checkpoint_id':saved.checkpoint_id,'checkpoint_sha256':saved.payload_sha256,'initial_capital_krw':str(configured_initial_capital),'starting_cash_krw':str(initial_cash),'cash_before_attach_krw':str(cash_before_attach),'attach_cash_delta_krw':str(Decimal(str(initial_cash))-Decimal(str(cash_before_attach))),'account_before_attach':str(account_before_attach),'account_after_attach':str(account_after_attach),'option_master_contracts':len(master.list_contract_identities()),'s2_registered_contracts':s2_registered,'s4_terminal_quote_rows':sum(map(len,s4quotes.values())),'s1_event_count':s1_evidence['event_count'],'s1_dataset_sha256':s1_evidence['dataset_sha256'],'risk_policy_id':risk.validation_policy_id,'margin_cap':str(risk.margin_cap),'track5_daily_context_file_sha256':sha256(daily_context_path.read_bytes()).hexdigest(),'track5_daily_context_applied_count':sum(1 for item in daily_context_audit if item.get('status')=='APPLIED'),'track5_daily_context_missing_count':sum(1 for item in daily_context_audit if item.get('status')!='APPLIED'),'events':events,'published_ticks':published,'signals':dict(signal_counts),'non_execution_signals':dict(non_execution_signal_counts),'source_batches':dict(source_counts),'decisions':decisions,'peak_margin_krw':str(peak_margin),'elapsed_seconds':runner_state['elapsed_seconds']})
   if stop_after_batches and batches>=stop_after_batches:
    current_cash=Decimal(str(bal.get('cash',initial_cash)))
    realized_pnl=Decimal(str(bal.get('realized_pnl',0)))
    unrealized_pnl=Decimal(str(bal.get('unrealized_pnl',0)))
    dump('progress.json',{'status':'REPLAY_PAUSED_AT_CHECKPOINT','run_id':run_id,'period_months':3,'total_batches':5193,'batches':batches,'next_batch_index':saved.batch_index,'checkpoint_id':saved.checkpoint_id,'checkpoint_sha256':saved.payload_sha256,'last_timestamp':batch.timestamp.isoformat(),'initial_capital_krw':str(configured_initial_capital),'starting_cash_krw':str(initial_cash),'cash_before_attach_krw':str(cash_before_attach),'attach_cash_delta_krw':str(Decimal(str(initial_cash))-Decimal(str(cash_before_attach))),'option_master_contracts':len(master.list_contract_identities()),'s2_registered_contracts':s2_registered,'s2_terminal_quote_rows':s2_terminal_quote_rows,'s4_terminal_quote_rows':sum(map(len,s4quotes.values())),'s1_event_count':s1_evidence['event_count'],'s1_dataset_sha256':s1_evidence['dataset_sha256'],'risk_policy_id':risk.validation_policy_id,'margin_cap':str(risk.margin_cap),'track5_daily_context_file_sha256':sha256(daily_context_path.read_bytes()).hexdigest(),'track5_daily_context_applied_count':sum(1 for item in daily_context_audit if item.get('status')=='APPLIED'),'track5_daily_context_missing_count':sum(1 for item in daily_context_audit if item.get('status')!='APPLIED'),'events':events,'published_ticks':published,'signals':dict(signal_counts),'non_execution_signals':dict(non_execution_signal_counts),'source_batches':dict(source_counts),'decisions':decisions,'peak_margin_krw':str(peak_margin),'account_balances':{str(key):str(value) for key,value in bal.items()},'account_cash_delta_krw':str(current_cash-initial_cash),'account_realized_pnl_krw':str(realized_pnl),'account_unrealized_pnl_krw':str(unrealized_pnl),'account_net_pnl_krw':str(realized_pnl+unrealized_pnl),'elapsed_seconds':runner_state['elapsed_seconds']})
    raise SystemExit(0)
  elif batches%25==0:
   dump('progress.json',{
    'status':'REPLAY_RUNNING','run_id':run_id,'period_months':3,'total_batches':5193,
    'batches':batches,'last_timestamp':batch.timestamp.isoformat(),'events':events,'published_ticks':published,
    'signals':dict(signal_counts),'non_execution_signals':dict(non_execution_signal_counts),'decisions':decisions,
    'peak_margin_krw':str(peak_margin),'checkpoint_batch':(checkpoint.batch_index-1 if checkpoint is not None else 0),
    'checkpoint_id':checkpoint.checkpoint_id if checkpoint is not None else None,
    'checkpoint_sha256':checkpoint.payload_sha256 if checkpoint is not None else None,
    'next_batch_index':checkpoint.batch_index if checkpoint is not None else next_batch_index,
    'initial_capital_krw':str(configured_initial_capital),'option_master_contracts':len(master.list_contract_identities()),
    'margin_cap':str(risk.margin_cap),'risk_policy_id':risk.validation_policy_id,
    'starting_cash_krw':str(initial_cash),'cash_before_attach_krw':str(cash_before_attach),
    'attach_cash_delta_krw':str(Decimal(str(initial_cash))-Decimal(str(cash_before_attach))),
    'account_before_attach':str(account_before_attach),'account_after_attach':str(account_after_attach),
    's2_registered_contracts':s2_registered,'s2_terminal_quote_rows':s2_terminal_quote_rows,
    's4_terminal_quote_rows':sum(map(len,s4quotes.values())),'s4_terminal_timestamps':len(s4quotes),
    's1_event_count':s1_evidence['event_count'],'s1_dataset_sha256':s1_evidence['dataset_sha256'],
    'track5_daily_context_file_sha256':sha256(daily_context_path.read_bytes()).hexdigest(),
    'track5_daily_context_applied_count':sum(1 for item in daily_context_audit if item.get('status')=='APPLIED'),
    'track5_daily_context_missing_count':sum(1 for item in daily_context_audit if item.get('status')!='APPLIED'),
    'source_batches':dict(source_counts),
    'account_balances':{str(key):str(value) for key,value in bal.items()},
    'account_cash_delta_krw':str(cash_now-initial_cash),
    'account_realized_pnl_krw':str(Decimal(str(bal.get('realized_pnl',0)))),
    'account_unrealized_pnl_krw':str(Decimal(str(bal.get('unrealized_pnl',0)))),
    'account_net_pnl_krw':str(Decimal(str(bal.get('realized_pnl',0)))+Decimal(str(bal.get('unrealized_pnl',0)))),
    'elapsed_seconds':round(elapsed_before_checkpoint+time.time()-started,2)})
 expected_s2_terminal_quote_rows=sum(int(item['rows']) for item in s2.terminal_quote_snapshots.values())
 if s2_terminal_quote_rows != expected_s2_terminal_quote_rows or len(s2_terminal_snapshots_seen) != len(s2.terminal_quote_snapshots):
  raise RuntimeError(f'S2_TERMINAL_SNAPSHOT_COVERAGE_INCOMPLETE:{s2_terminal_quote_rows}:{expected_s2_terminal_quote_rows}:{len(s2_terminal_snapshots_seen)}:{len(s2.terminal_quote_snapshots)}')
 pre_liquidation_lots=tuple(bridge.position_lot_store.open_lots())
 outer_cells=[cell.cell_contents for cell in (getattr(bridge.freshness_verdict_provider,'__closure__',None) or ())]
 validation_fn=next((item for item in outer_cells if callable(item) and getattr(item,'__name__','')=='validation_freshness_verdict'),None)
 inner_cells=[cell.cell_contents for cell in (getattr(validation_fn,'__closure__',None) or ())] if validation_fn is not None else []
 s4_provider=next((item for item in inner_cells if type(item).__name__=='S4ValidationOnlyFreshnessProvider'),None)
 direct_freshness=[]
 if s4_provider is not None:
  for lot in pre_liquidation_lots:
   if str(lot.strategy_id)!='track4_gamma_scalping': continue
   plan=bridge.build_close_plan_from_open_lots(strategy_id='track4_gamma_scalping',purpose='STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION',group_id=str(lot.group_id))
   for leg in plan.legs:
    identity=bridge.identity_for_leg(plan,leg); cmd=SimpleNamespace(instrument_id=identity.instrument_id,broker_symbol=identity.symbol)
    verdict=s4_provider(plan,leg,identity,cmd)
    direct_freshness.append({'leg_id':leg.leg_id,'instrument_id':identity.instrument_id,'status':str(verdict.status.value),'reason':verdict.reason,'source_instant':str(verdict.source_instant),'received_at':str(verdict.received_at),'max_age_seconds':s4_provider.max_age_seconds,'provider_tick':{'timestamp':str(getattr(s4_provider.synthetic_sources._tick,'timestamp',None)),'scenario_id':str(getattr(s4_provider.synthetic_sources._tick,'scenario_id',None))},'runner_sources_same_object':s4_provider.synthetic_sources is sources,'provider_quote':s4_provider.synthetic_sources._option_quote_cache.get(identity.instrument_id),'market_quote':s4_provider.market.option_quotes_by_instrument_id.get(identity.instrument_id)})
 dump('s4_pre_terminal_freshness.json',{'provider_found':s4_provider is not None,'direct_freshness':direct_freshness,'runner_tick':{'timestamp':str(getattr(sources._tick,'timestamp',None)),'scenario_id':str(getattr(sources._tick,'scenario_id',None))}})

 pre_liquidation_detail=[{'strategy_id':lot.strategy_id,'group_id':lot.group_id,'instrument_id':lot.instrument_id,'remaining_quantity':lot.remaining_quantity,'position_role':str(lot.position_role)} for lot in pre_liquidation_lots]
 try:
  terminal_liquidation=SyntheticPortfolioTerminalLiquidator(bridge).liquidate()
 except Exception as exc:
  vssf=bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
  debug_lots=tuple(bridge.position_lot_store.open_lots())
  debug_groups=[]
  for lot in debug_lots:
   if str(lot.strategy_id) != 'track4_gamma_scalping': continue
   gid=str(lot.group_id)
   plan=bridge.build_close_plan_from_open_lots(strategy_id='track4_gamma_scalping',purpose='STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION',group_id=gid)
   leg_debug=[]
   for leg in plan.legs:
    identity=bridge.identity_for_leg(plan,leg)
    client_id=bridge._client_order_id(plan,leg,identity)
    prior=[r for r in bridge.groups.get(gid,()) if str(getattr(r,'client_order_id',''))==client_id]
    leg_debug.append({'leg_id':leg.leg_id,'side':leg.side,'quantity':leg.quantity,'position_role':str(leg.position_role),'instrument_id':identity.instrument_id,'client_order_id':client_id,'prior_reports':[{'status':str(getattr(getattr(x,'status',None),'value',getattr(x,'status',None))),'filled_quantity':getattr(x,'filled_quantity',None),'remaining_quantity':getattr(x,'remaining_quantity',None),'execution_price':str(getattr(x,'execution_price',None))} for x in prior]})
   debug_groups.append({'group_id':gid,'strategy_id':str(lot.strategy_id),'plan_legs':leg_debug,'group_reports':[{'client_order_id':getattr(x,'client_order_id',None),'status':str(getattr(getattr(x,'status',None),'value',getattr(x,'status',None))),'side':str(getattr(x,'side',None)),'filled_quantity':getattr(x,'filled_quantity',None),'remaining_quantity':getattr(x,'remaining_quantity',None),'execution_price':str(getattr(x,'execution_price',None)),'rejected_reason':getattr(x,'rejected_reason',None),'lifecycle_reason':getattr(x,'lifecycle_reason',None),'instrument_id':getattr(x,'instrument_id',None),'leg_id':getattr(x,'leg_id',None)} for x in bridge.groups.get(gid,())], 'risk_approvals':[{'leg_id':x.leg_id,'client_order_id':x.client_order_id,'decision':str(x.result.decision),'approved':bool(x.result.is_approved),'rejection_reason':x.result.rejection_reason,'required_margin':str(x.result.required_margin),'estimated_margin_ratio':str(x.result.estimated_margin_ratio)} for x in bridge.risk_approval_read_model.for_group(gid)]})
  dump('terminal_failure_debug.json',{'error':str(exc),'lots':[{'strategy_id':str(x.strategy_id),'group_id':str(x.group_id),'instrument_id':str(x.instrument_id),'side':str(x.side),'remaining_quantity':int(x.remaining_quantity),'position_role':str(x.position_role),'identity':str(x.instrument_identity)} for x in debug_lots],'market_futures_price':str(bootstrap.bundle.market.futures_price),'order_book_quotes':vssf.order_book.books,'account_positions':vssf.account.positions,'pending_legs':[{'client_order_id':k,'side':str(v[1].side),'quantity':int(v[1].quantity),'instrument_id':str(bridge.identity_for_leg(v[0],v[1]).instrument_id)} for k,v in bridge.pending_legs.items()],'groups':debug_groups,'current_runtime_tick':{'timestamp':str(getattr(getattr(bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime,'_tick',None),'timestamp',None)),'scenario_id':str(getattr(getattr(bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime,'_tick',None),'scenario_id',None))},'source_quote_cache_for_open_lots':{str(x.instrument_id):sources._option_quote_cache.get(str(x.instrument_id)) for x in debug_lots if str(x.strategy_id)=='track4_gamma_scalping'}, 'source_runtime_tick':{'timestamp':str(getattr(sources._tick,'timestamp',None)),'scenario_id':str(getattr(sources._tick,'scenario_id',None))},'market_quotes_for_open_lots':{str(x.instrument_id):bridge.bundle.market.option_quotes_by_instrument_id.get(str(x.instrument_id)) for x in debug_lots if str(x.strategy_id)=='track4_gamma_scalping'},'recent_execution_reports':[{'client_order_id':getattr(x,'client_order_id',None),'status':str(getattr(getattr(x,'status',None),'value',getattr(x,'status',None))),'side':str(getattr(x,'side',None)),'filled_quantity':getattr(x,'filled_quantity',None),'remaining_quantity':getattr(x,'remaining_quantity',None),'execution_price':str(getattr(x,'execution_price',None)),'instrument_id':getattr(x,'instrument_id',None),'leg_id':getattr(x,'leg_id',None)} for x in vssf.execution_engine.reports[-20:]]})
  raise
 account=bootstrap.bundle.account.snapshot(); fees=bridge.fee_ledger.snapshot(run_id=run_id); fee_sum=sum((row.fee_amount or Decimal(0) for row in fees),Decimal(0)); groups=bridge.position_groups.all(); open_lots=bridge.position_lot_store.open_lots(); pending=list(bridge.pending_legs)
 by_strategy=defaultdict(lambda:{'groups':0,'order_legs':0,'filled_legs':0,'pending_legs':0,'rejected_legs':0,'complete_groups':0,'realized_pnl_krw':Decimal(0),'unrealized_pnl_krw':Decimal(0),'fees_krw':Decimal(0),'slippage_krw':Decimal(0),'net_pnl_krw':Decimal(0),'pnl_snapshot_count':0})
 for group_id,group in groups.items():
  sid=str(getattr(group,'strategy_id','UNKNOWN')); by_strategy[sid]['groups']+=1; by_strategy[sid]['order_legs']+=len(group.legs)
  if getattr(group,'is_complete',False): by_strategy[sid]['complete_groups']+=1
  for leg in group.legs:
   leg_status=getattr(getattr(leg,'status',None),'value',str(getattr(leg,'status','UNKNOWN')))
   if leg_status=='FILLED': by_strategy[sid]['filled_legs']+=1
   elif leg_status in ('PENDING','PARTIALLY_FILLED'): by_strategy[sid]['pending_legs']+=1
   elif leg_status=='REJECTED': by_strategy[sid]['rejected_legs']+=1
  snap=bridge.position_groups.snapshot(group_id)
  if snap is not None:
   by_strategy[sid]['pnl_snapshot_count']+=1
   by_strategy[sid]['realized_pnl_krw']+=Decimal(str(snap.realized_pnl or 0))
   by_strategy[sid]['unrealized_pnl_krw']+=Decimal(str(snap.unrealized_pnl or 0))
   by_strategy[sid]['fees_krw']+=Decimal(str(snap.fees or 0))
   by_strategy[sid]['slippage_krw']+=Decimal(str(snap.slippage or 0))
   if snap.net_pnl is not None: by_strategy[sid]['net_pnl_krw']+=Decimal(str(snap.net_pnl))
 cash_delta=Decimal(str(account.balances['cash']))-Decimal(str(initial_cash)); realized=Decimal(str(account.balances.get('realized_pnl',0))); unrealized=Decimal(str(account.balances.get('unrealized_pnl',0))); account_net_pnl=realized+unrealized-fee_sum; recon=cash_delta-account_net_pnl
 last_checkpoint_summary=None if last_saved_checkpoint is None else {'checkpoint_id':last_saved_checkpoint.checkpoint_id,'batch_index':last_saved_checkpoint.batch_index,'payload_sha256':last_saved_checkpoint.payload_sha256}
 result={'verdict':f'STAGE13_3M_{capital_millions}M_RUNTIME_REPLAY_COMPLETED','run_id':run_id,'capital_sweep_config':{'initial_capital_krw':str(configured_initial_capital),'period_months':3,'margin_cap':'0.50','validation_only':True},'validation_only':True,'production_runtime_eligible':False,'initial_capital_krw':str(configured_initial_capital),'starting_cash_krw':str(initial_cash),'cash_before_attach_krw':str(cash_before_attach),'attach_cash_delta_krw':str(Decimal(str(initial_cash))-Decimal(str(cash_before_attach))),'starting_cash_adjustment_krw':str(Decimal(str(initial_cash))-configured_initial_capital),'cash_delta_from_initial_capital_krw':str(Decimal(str(account.balances['cash']))-configured_initial_capital),'market':{'batches':batches,'events':events,'published_ticks':published,'first_timestamp':'2026-10-08T08:45:00+09:00','last_timestamp':'2027-01-07T15:40:00+09:00'},'strategy_signal_counts':dict(signal_counts),'non_execution_signal_counts':dict(non_execution_signal_counts),'source_batches':dict(source_counts),'s1_input_evidence':s1_evidence,'last_checkpoint':last_checkpoint_summary,'multi_leg_decisions':decisions,'s4_terminal_quote_rows':sum(map(len,s4quotes.values())),'s2_terminal_quote_rows':s2_terminal_quote_rows,'s2_terminal_snapshots_seen':s2_terminal_snapshots_seen,'s2_terminal_close_results':s2_terminal_close_results,'track5_daily_context_file_sha256':sha256(daily_context_path.read_bytes()).hexdigest(),'track5_daily_context_audit':daily_context_audit,'option_master_contracts':len(master.list_contract_identities()),'s2_registered_contracts':s2_registered,'fills_fee_rows':len(fees),'fee_total_krw':str(fee_sum),'position_group_count':len(groups),'strategy_groups':{k:{kk:str(vv) if isinstance(vv,Decimal) else vv for kk,vv in v.items()} for k,v in by_strategy.items()},'account_balances':{k:str(v) for k,v in account.balances.items()},'cash_delta_krw':str(cash_delta),'realized_pnl_krw':str(realized),'unrealized_pnl_krw':str(unrealized),'account_net_pnl_krw':str(account_net_pnl),'cash_reconciliation_difference_krw':str(recon),'open_lots_before_terminal_liquidation':len(pre_liquidation_lots),'open_lot_details_before_terminal_liquidation':pre_liquidation_detail,'terminal_liquidation_groups':[{'strategy_id':x.strategy_id,'group_id':x.group_id,'closed_quantity':x.closed_quantity} for x in terminal_liquidation],'peak_margin_krw':str(peak_margin),'min_cash_krw':str(min_cash),'max_drawdown_krw':str(max_drawdown),'open_lots':len(open_lots),'pending_legs':len(pending),'margin_policy_id':risk.validation_policy_id,'margin_cap':str(risk.margin_cap),'adapter_audits':{'S2_preflight_checked':s2.preflight_checked,'S2_preflight_passed':s2.preflight_passed,'S2_blocked_entries':len(s2.blocked_entries),'S6':len(getattr(s6,'risk_audit_records',[])),'S7':len(getattr(s7,'risk_audit_records',[])),'S8':len(getattr(s8,'risk_audit_records',[])),'S9':len(getattr(s9,'risk_audit_records',[]))},'elapsed_seconds':round(elapsed_before_checkpoint+time.time()-started,2)}
 dump('result.json',result)
 dump('progress.json',{
  'status':'REPLAY_COMPLETED','run_id':run_id,'period_months':3,'total_batches':5193,'capital_sweep_config':{'initial_capital_krw':str(configured_initial_capital),'margin_cap':'0.50','validation_only':True},
  'batches':batches,'last_timestamp':batch.timestamp.isoformat(),
  'next_batch_index':last_checkpoint_summary['batch_index'] if last_checkpoint_summary else next_batch_index,
  'checkpoint_batch':last_checkpoint_summary['batch_index']-1 if last_checkpoint_summary else None,
  'checkpoint_id':last_checkpoint_summary['checkpoint_id'] if last_checkpoint_summary else None,
  'checkpoint_sha256':last_checkpoint_summary['payload_sha256'] if last_checkpoint_summary else None,
  'last_checkpoint':last_checkpoint_summary,
  'initial_capital_krw':str(configured_initial_capital),'starting_cash_krw':str(initial_cash),
  'cash_before_attach_krw':str(cash_before_attach),
  'attach_cash_delta_krw':str(Decimal(str(initial_cash))-Decimal(str(cash_before_attach))),
  'option_master_contracts':len(master.list_contract_identities()),'s2_registered_contracts':s2_registered,
  's2_terminal_quote_rows':s2_terminal_quote_rows,'s4_terminal_quote_rows':sum(map(len,s4quotes.values())),
  's4_terminal_timestamps':len(s4quotes),'s1_event_count':s1_evidence['event_count'],
  's1_dataset_sha256':s1_evidence['dataset_sha256'],'s1_input_evidence':s1_evidence,
  'risk_policy_id':risk.validation_policy_id,'margin_cap':str(risk.margin_cap),
  'track5_daily_context_file_sha256':sha256(daily_context_path.read_bytes()).hexdigest(),
  'track5_daily_context_applied_count':sum(1 for item in daily_context_audit if item.get('status')=='APPLIED'),
  'track5_daily_context_missing_count':sum(1 for item in daily_context_audit if item.get('status')!='APPLIED'),
  'track5_daily_context_audit':daily_context_audit,
  'events':events,'published_ticks':published,'signals':dict(signal_counts),
  'non_execution_signals':dict(non_execution_signal_counts),'source_batches':dict(source_counts),
  'decisions':decisions,'peak_margin_krw':str(peak_margin),'min_cash_krw':str(min_cash),
  'max_drawdown_krw':str(max_drawdown),
  'account_balances':{str(key):str(value) for key,value in account.balances.items()},
  'account_cash_delta_krw':str(cash_delta),'account_realized_pnl_krw':str(realized),
  'account_unrealized_pnl_krw':str(unrealized),'account_net_pnl_krw':str(account_net_pnl),
  'fills_fee_rows':len(fees),'fee_total_krw':str(fee_sum),
  'open_lots_before_terminal_liquidation':len(pre_liquidation_lots),
  'terminal_liquidation_groups':[{'strategy_id':x.strategy_id,'group_id':x.group_id,'closed_quantity':x.closed_quantity} for x in terminal_liquidation],
  'terminal_liquidation_status':'FINAL','open_lots':len(open_lots),'pending_legs':len(pending),
  'cash_reconciliation_difference_krw':str(recon),
  'validation_only':True,'production_runtime_eligible':False,
  'elapsed_seconds':round(elapsed_before_checkpoint+time.time()-started,2)
 })
except Exception:
 (out/'error.txt').write_text(traceback.format_exc(),encoding='utf-8'); raise













