from pathlib import Path
from interfaces.control_tower.user_parameters_service import UserParametersService

ROOT=Path(__file__).resolve().parents[2]


def test_applied_global_limits_are_read_only_and_match_a23_decisions() -> None:
    model=UserParametersService().get_read_model()
    parameters=model['parameters']
    def find(suffix: str):
        return next(item for item in parameters if item['path'].endswith(suffix))
    order=find('GLOBAL.max_order_qty')
    margin_risk=find('GLOBAL.max_margin_utilization_ratio__riskcfg')
    margin_code=find('GLOBAL.max_margin_utilization_ratio__code')
    assert order['value']==1 and order['editable'] is False
    assert margin_risk['value']==0.5 and margin_risk['editable'] is False
    assert margin_code['value']==0.5 and margin_code['editable'] is False


def test_validation_evidence_ui_has_a_read_only_applied_limits_panel() -> None:
    html=(ROOT/'interfaces/control_tower/web/index.html').read_text(encoding='utf-8')
    js=(ROOT/'interfaces/control_tower/web/app.js').read_text(encoding='utf-8')
    assert 'id="ve-applied-limits"' in html
    assert 'Applied risk limits (read-only)' in html
    assert 'READ ONLY' in html
    assert '/api/user-parameters' in js
    assert 'function renderAppliedRiskLimits(readModel)' in js
    assert 'orderValue === 1' in js
    assert 'riskMarginValue === 0.5' in js
    panel=html[html.index('id="ve-applied-limits"')-300:html.index('id="ve-applied-limits"')+220]
    assert '<input' not in panel and '<button' not in panel
