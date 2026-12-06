from __future__ import annotations
import hashlib, itertools, json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / 'config/validation_only/q25_s3_s4/profile.v1.json'
OUTPUT = ROOT / 'reports/synth/A14_S3_SYNTHETIC_PNL_COST_SENSITIVITY_20261207.json'
REPORT = ROOT / 'reports/synth/A14_S3_SYNTHETIC_PNL_COST_SENSITIVITY_20261207.md'


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run() -> dict:
    profile = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    if profile.get('namespace') != 'SYNTHETIC:DERIVED_SCENARIO':
        raise ValueError('S3_PROFILE_NOT_SYNTHETIC')
    if profile.get('authority', {}).get('production_eligible') is not False:
        raise ValueError('S3_PROFILE_PRODUCTION_AUTHORITY_INVALID')
    preserved_root = Path(r'C:\Users\white\Desktop\MovingProject\KOSPI200_Project')
    resolved_anchors = []
    for anchor in profile['source_anchors']:
        path = ROOT / anchor['path']
        if not path.is_file() or sha256(path) != anchor['sha256']:
            # Read-only fallback to the preserved Root checkout; never copy or mutate it.
            path = preserved_root / anchor['path']
        if not path.is_file() or sha256(path) != anchor['sha256']:
            raise ValueError(f"S3_SOURCE_ANCHOR_HASH_MISMATCH:{anchor['path']}")
        resolved_anchors.append({'path': anchor['path'], 'sha256': sha256(path), 'source': 'PRESERVED_ROOT_READ_ONLY'})
    s3 = profile['s3']
    rows = s3['observations']
    if len(rows) != 20:
        raise ValueError(f'S3_EXPECTED_20_OBSERVED_BASIS_ROWS:{len(rows)}')
    basis = [float(r['futures_price']) - float(r['index_price']) for r in rows]
    if any(abs(b - float(r['basis'])) > 1e-9 for b, r in zip(basis, rows)):
        raise ValueError('S3_BASIS_CROSSWALK_MISMATCH')
    if [r['time'] for r in rows] != sorted(r['time'] for r in rows):
        raise ValueError('S3_EVENT_TIME_ORDER_INVALID')
    mu, sigma = mean(basis), pstdev(basis)
    if abs(sigma - float(s3['spread_std'])) > 1e-9:
        raise ValueError('S3_POPULATION_STD_MISMATCH')
    z_entry = float(s3['z_score'])
    if abs((mu + z_entry * sigma) - float(s3['current_basis'])) > 1e-6:
        raise ValueError('S3_SYNTHETIC_SHOCK_MISMATCH')

    # All values below are explicit ASSUMED_SYNTHETIC, not user decisions or market facts.
    multiplier = Decimal('250000')
    cash_unit_multiplier = Decimal('1')
    cash_beta = Decimal('1.00')
    cash_entry = Decimal('50000')
    index_anchor = Decimal(str(rows[-1]['index_price']))
    holding_hours = Decimal('0.5')
    futures_qty = 1
    fee_tiers = (Decimal('0'), Decimal('125'), Decimal('1000'))
    slippage_tiers = (Decimal('0'), Decimal('125'), Decimal('1000'))
    half_spread_tiers = (Decimal('0'), Decimal('125'), Decimal('500'))
    borrow_rates = (Decimal('0'), Decimal('0.02'), Decimal('0.05'))
    tracking_error_bps = (Decimal('0'), Decimal('5'), Decimal('10'))
    cases = []
    for direction, sign in (('SHORT_BASIS', Decimal('1')), ('LONG_BASIS', Decimal('-1'))):
        entry_basis = Decimal(str(mu)) + sign * Decimal(str(sigma)) * Decimal('2.5')
        exit_basis = Decimal(str(mu)) + sign * Decimal(str(sigma)) * Decimal('0.5')
        futures_entry = index_anchor + entry_basis
        futures_exit = index_anchor + exit_basis
        cash_qty = int((futures_entry * multiplier / (cash_entry * cash_beta * cash_unit_multiplier)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
        for fee, slip, spread, borrow, tracking in itertools.product(fee_tiers, slippage_tiers, half_spread_tiers, borrow_rates, tracking_error_bps):
            adverse_fraction = tracking / Decimal('10000')
            cash_exit = cash_entry * (Decimal('1') - adverse_fraction if direction == 'SHORT_BASIS' else Decimal('1') + adverse_fraction)
            if direction == 'SHORT_BASIS':
                futures_pnl = (futures_entry - futures_exit) * multiplier * futures_qty
                cash_pnl = (cash_exit - cash_entry) * cash_unit_multiplier * cash_qty
                borrow_cost = Decimal('0')
            else:
                futures_pnl = (futures_exit - futures_entry) * multiplier * futures_qty
                cash_pnl = (cash_entry - cash_exit) * cash_unit_multiplier * cash_qty
                borrow_cost = cash_entry * cash_unit_multiplier * cash_qty * borrow * holding_hours / Decimal('8760')
            gross = futures_pnl + cash_pnl
            fees = fee * 4
            slippage = slip * 4
            spread_cost = spread * 4
            net = gross - fees - slippage - spread_cost - borrow_cost
            cases.append({
                'direction': direction, 'fee_per_fill_krw': str(fee), 'slippage_per_fill_krw': str(slip),
                'half_spread_cost_per_fill_krw': str(spread), 'cash_borrow_rate_annual': str(borrow),
                'adverse_cash_proxy_tracking_error_bps': str(tracking), 'holding_hours_assumed': str(holding_hours),
                'futures_entry': str(futures_entry), 'futures_exit': str(futures_exit),
                'cash_entry': str(cash_entry), 'cash_exit': str(cash_exit), 'cash_quantity': cash_qty,
                'gross_pnl_krw': str(gross), 'fee_cost_krw': str(fees), 'slippage_cost_krw': str(slippage),
                'spread_cost_krw': str(spread_cost), 'borrow_cost_krw': str(borrow_cost), 'net_pnl_krw': str(net),
            })
    nets = [Decimal(c['net_pnl_krw']) for c in cases]
    payload = {
        'schema_version': 'a14-s3-synthetic-pnl-cost-sensitivity-v1',
        'source_type': 'SYNTHETIC:DERIVED_SCENARIO + ASSUMED_SYNTHETIC',
        'validation_only': True, 'runtime_eligible': False, 'production_runtime_eligible': False,
        'kis_api_calls': 0, 'real_vts_enabled': False, 'live_enabled': False, 'order_submission_enabled': False,
        'profile_path': str(PROFILE.relative_to(ROOT)), 'profile_sha256': sha256(PROFILE),
        'source_anchors': resolved_anchors,
        'observed_basis_anchor': {'rows': len(rows), 'mean': mu, 'population_std': sigma, 'z_entry': z_entry,
                                  'synthetic_positive_shock_basis': s3['current_basis'], 'last_index_anchor': str(index_anchor)},
        'assumed_synthetic_inputs': {'futures_multiplier_krw_per_point': str(multiplier), 'cash_proxy_price_krw': str(cash_entry),
            'cash_proxy_beta': str(cash_beta), 'cash_unit_multiplier': str(cash_unit_multiplier),
            'holding_hours': str(holding_hours), 'fee_per_fill_krw_tiers': list(map(str, fee_tiers)),
            'slippage_per_fill_krw_tiers': list(map(str, slippage_tiers)), 'half_spread_cost_per_fill_krw_tiers': list(map(str, half_spread_tiers)),
            'cash_borrow_annual_rate_tiers': list(map(str, borrow_rates)), 'adverse_tracking_error_bps_tiers': list(map(str, tracking_error_bps)),
            'fills_per_round_trip': 4, 'cash_proxy_identity': 'SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET'},
        'scenario_count': len(cases), 'trade_round_trips': 2, 'scenario_cases': cases,
        'summary': {'gross_pnl_min_krw': str(min(Decimal(c['gross_pnl_krw']) for c in cases)),
            'gross_pnl_max_krw': str(max(Decimal(c['gross_pnl_krw']) for c in cases)),
            'net_pnl_min_krw': str(min(nets)), 'net_pnl_max_krw': str(max(nets)),
            'net_profitable_cases': sum(n > 0 for n in nets), 'net_loss_cases': sum(n < 0 for n in nets),
            'net_breakeven_cases': sum(n == 0 for n in nets)},
        'limitations': ['Synthetic 20-row basis anchor plus deterministic mean-reversion shock; not a historical full-day strategy replay.',
            'Cash basket price, beta, holding duration, fees, slippage, spread cost, borrow rates and tracking-error tiers are ASSUMED_SYNTHETIC.',
            'No real cash proxy identity, short availability, borrow, financing, fees, tax, margin, executable depth or broker fills are established.',
            'This isolated economic harness does not route or simulate production OMS/Virtual Runtime orders.'],
        'verdict': 'VALIDATION_ONLY_PASS(scope=S3-synthetic-basis-PnL-cost-borrow-spread-sensitivity-harness)'
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    summary = payload['summary']
    REPORT.write_text('# A14 S3 Synthetic PnL / Cost Sensitivity (2026-12-07)\n\n'
        + f"- Verdict: `{payload['verdict']}`\n- Scenarios: **{len(cases)}** (2 directions × 3 fee × 3 slippage × 3 spread × 3 borrow × 3 tracking-error tiers)\n"
        + f"- Gross PnL range: **{summary['gross_pnl_min_krw']} ~ {summary['gross_pnl_max_krw']} KRW**\n"
        + f"- Net PnL range: **{summary['net_pnl_min_krw']} ~ {summary['net_pnl_max_krw']} KRW**\n"
        + f"- Positive / negative / zero net cases: **{summary['net_profitable_cases']} / {summary['net_loss_cases']} / {summary['net_breakeven_cases']}**\n"
        + f"- Profile SHA-256: `{payload['profile_sha256']}`\n- JSON evidence: `{OUTPUT.relative_to(ROOT)}`\n\n"
        + 'All outputs are SYNTHETIC validation-only. The 20 observed basis anchors are preserved source-derived inputs; the shock, cash-basket path and every fee/slippage/spread/borrow/tracking assumption are synthetic. This is not full historical replay, not broker fill proof, and not production Runtime evidence. No KIS/REAL_VTS/Live/API/order path was invoked.\n', encoding='utf-8')
    print(json.dumps({k: payload[k] for k in ('verdict','scenario_count','summary','profile_sha256')}, ensure_ascii=False, indent=2))
    print('JSON=' + str(OUTPUT.relative_to(ROOT)))
    print('REPORT=' + str(REPORT.relative_to(ROOT)))
    return payload

if __name__ == '__main__':
    run()\n