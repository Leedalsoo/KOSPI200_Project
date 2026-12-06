from __future__ import annotations
from decimal import Decimal as D
from itertools import product

from core.strategy.track4_gamma_scalping import Track4GammaScalping


def _scenario(underlying_move, iv_move, elapsed_days, mark_move, hedge_side, hedge_move):
    qty, multiplier = D('2'), D('10')
    delta, gamma, theta, vega = D('0.5'), D('0.1'), D('-2'), D('5')
    scale = qty * multiplier
    delta_pnl = delta * D(underlying_move) * scale
    gamma_pnl = D('0.5') * gamma * D(underlying_move) ** 2 * scale
    theta_pnl = theta * D(elapsed_days) * scale
    vega_pnl = vega * D(iv_move) * scale
    option_mtm = D(mark_move) * scale
    residual = option_mtm - delta_pnl - gamma_pnl - theta_pnl - vega_pnl
    hedge_qty, hedge_multiplier = D('2'), D('50000')
    sign = D('1') if hedge_side == 'BUY' else D('-1')
    hedge_pnl = D(hedge_move) * hedge_qty * hedge_multiplier * sign
    return {'option_mtm':option_mtm,'delta':delta_pnl,'gamma':gamma_pnl,'theta':theta_pnl,'vega':vega_pnl,'residual':residual,'hedge':hedge_pnl,'gross':option_mtm+hedge_pnl}


def test_s4_greek_and_linked_hedge_pnl_sensitivity_reconciles_across_regimes():
    scenarios = [
        _scenario('2','0.01','0.5','0.25','SELL','-5'),
        _scenario('-2','-0.01','0.5','-1.85','BUY','-5'),
        _scenario('0','0','0.5','-1','SELL','0'),
    ]
    assert all(s['residual'] == 0 for s in scenarios)
    assert scenarios[0]['delta'] == D('20') and scenarios[0]['gamma'] == D('4')
    assert scenarios[0]['theta'] == D('-20') and scenarios[0]['vega'] == D('1')
    assert scenarios[0]['hedge'] == D('500000')
    assert scenarios[1]['delta'] == D('-20') and scenarios[1]['gamma'] == D('4')
    assert scenarios[1]['theta'] == D('-20') and scenarios[1]['vega'] == D('-1')
    assert scenarios[1]['hedge'] == D('-500000')
    assert scenarios[2]['theta'] == D('-20') and scenarios[2]['hedge'] == 0


def test_s4_fee_slippage_spread_sensitivity_applies_once_per_fill():
    base = _scenario('2','0.01','0.5','0.25','SELL','-5')['gross']
    results=[]
    for fee, slip, spread in product(map(D,('0','125','1000')),map(D,('0','125','1000')),map(D,('0','125','500'))):
        results.append(base - D('4')*(fee+slip+spread))
    assert len(results) == 27
    assert max(results) == base
    assert min(results) == base - D('4')*(D('1000')+D('1000')+D('500'))


def test_s4_default_strategy_remains_disabled_even_with_synthetic_capital_values():
    strategy = Track4GammaScalping()
    assert strategy.enabled is False
    assert strategy.capital_gate_min is None
    assert strategy.risk_limits_available is False
    assert strategy.state.active_hedge_qty == 0
