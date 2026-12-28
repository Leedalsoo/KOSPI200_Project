from pathlib import Path
from hashlib import sha256
from decimal import Decimal
from collections import Counter
import json
from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
from environments.high_speed.synthetic_portfolio_timeline import SyntheticPortfolioReplaySource, SyntheticPortfolioReplayTimeline
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources, build_synthetic_option_master_from_sources
from environments.high_speed.validation_only_track7_execution import S7ValidationOnlyRuntimeAdapter
from environments.high_speed.validation_only_trading_calendar import load_validation_only_trading_calendar
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026'
SIDE=ROOT/'data/derived_scenario/a23_s7_weekly_sidecar_3m_trend_up_seed20261026'
STRATEGY='track7_volatility_skew_weekly_insurance'

def test_s7_common_market_runtime_records_nonzero_fees_and_finishes_flat():
    base_adapter=SyntheticReplayAdapter(BASE)
    side_manifest=SIDE/'manifest.json'
    side_adapter=SyntheticReplayAdapter(SIDE,manifest_path=side_manifest)
    master=build_synthetic_option_master_from_sources(((BASE,base_adapter),(SIDE,side_adapter)))
    calendar=load_validation_only_trading_calendar(side_manifest,SIDE)
    sources=SyntheticRuntimeSources(source_manifest_sha256=sha256(side_manifest.read_bytes()).hexdigest(),scenario_id=side_adapter.manifest['scenario_id'],calendar=calendar)
    bootstrap=create_virtual_runtime_bootstrap(option_master=master,initial_capital=250_000_000.0,risk_guard_status_source=sources)
    if bootstrap.automated_loop is not None: bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)
    run_id='A23-S7-COMMON-MARKET-WEEKLY-FEE-E2E'
    adapter=S7ValidationOnlyRuntimeAdapter(dataset=SIDE,manifest_path=side_manifest,risk_profile_path=SIDE/'risk_profile.json')
    adapter.bind_run_id(run_id)
    loop=attach_standard_automated_loop(bootstrap,strategy_keys=((STRATEGY,'1.0'),),run_id=run_id,synthetic_runtime_sources=sources,track4_greeks_provider=sources,risk_guard_status_source=sources,validation_only_s7_runtime_adapter=adapter)
    timeline=SyntheticPortfolioReplayTimeline((SyntheticPortfolioReplaySource('a23_portfolio_common_market',BASE,base_adapter),SyntheticPortfolioReplaySource(STRATEGY,SIDE,side_adapter)))
    batches=events=0
    for batch in timeline.batches():
        batches+=1; events+=len(batch.option_ticks)
        timeline.publish_batch(batch,market=bootstrap.bundle.market,runtime_sources=sources)
    bridge=loop.multi_leg_bridge
    fees=bridge.fee_ledger.snapshot(run_id=run_id)
    fee_sum=sum((row.fee_amount or Decimal('0') for row in fees),Decimal('0'))
    account=bootstrap.bundle.account.snapshot()
    groups=bridge.position_groups.all()
    cash_delta=account.balances['cash']-Decimal('250000000')
    fee_inclusive_net_pnl=account.balances['realized_pnl']-fee_sum
    group_fee_counts=Counter(row.group_id for row in fees)
    group_details={key:{'strategy_id':getattr(value,'strategy_id',None),'realized_pnl':str(getattr(value,'realized_pnl',None)),'fees':str(getattr(value,'fees',None)),'status':str(getattr(value,'status',None))} for key,value in groups.items()}
    result={'batches':batches,'events':events,'fills':len(fees),'position_groups':len({row.group_id for row in fees}),'risk_audits':len(adapter.risk_audit_records),'risk_audit_status_counts':dict(Counter(row['status'] for row in adapter.risk_audit_records)),'open_lots':len(bridge.position_lot_store.open_lots()),'pending_legs':len(bridge.pending_legs),'realized_pnl':str(account.balances['realized_pnl']),'fee_amount_sum':str(fee_sum),'fee_inclusive_net_pnl':str(fee_inclusive_net_pnl),'account_cash_delta':str(cash_delta),'group_fee_counts':dict(Counter(group_fee_counts.values())),'account_balances':{key:str(value) for key,value in account.balances.items()},'group_registry_count':len(groups),'group_sample':dict(list(group_details.items())[:2])}
    print('S7_COMMON_MARKET_FEE_RESULT='+json.dumps(result,ensure_ascii=False,default=str),flush=True)
    assert batches==5193
    assert events==53550+side_adapter.manifest['rows']
    assert len(side_adapter.manifest['strategy7_group_expiry_by_id'])==22
    assert len(fees)==88
    assert len({row.group_id for row in fees})==22
    assert len(adapter.risk_audit_records)==44
    assert all(row['status']=='ALLOW' for row in adapter.risk_audit_records)
    assert all(row.executed_quantity==1 for row in fees)
    assert fee_sum>0
    assert all(row.fee_amount>0 for row in fees)
    assert set(group_fee_counts.values()) == {4}
    assert abs(cash_delta-fee_inclusive_net_pnl) < Decimal('0.01')
    assert account.balances['margin_used'] == Decimal('0')
    assert account.balances['unrealized_pnl'] == Decimal('0')
    assert len(bridge.position_lot_store.open_lots())==0
    assert len(bridge.pending_legs)==0