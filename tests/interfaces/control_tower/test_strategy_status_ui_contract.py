from pathlib import Path


def test_control_tower_keeps_s1_s9_strategy_status_grid_without_portfolio_dashboard():
    root = Path(__file__).resolve().parents[3]
    html = (root / "interfaces/control_tower/web/index.html").read_text(encoding="utf-8")
    app = (root / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    server = (root / "interfaces/control_tower/server.py").read_text(encoding="utf-8")

    # The existing Option Program view is the required strategy-status surface.
    assert 'id="op-strategy-grid"' in html
    assert 'id="op-strategy-count"' in html
    assert 'id="op-verification-grid"' in html
    assert 'const strategies = Array.isArray(data.strategies) ? data.strategies : [];' in app
    assert 'item.observation_state' in app
    assert 'status.reaction_signals' in app
    assert 'status.approved' in app
    assert 'status.routed' in app
    assert 'status.filled_quantity' in app
    assert '/api/run' in app

    # Portfolio capital/minimum-capital results belong in chat and Notion, not Control Tower.
    assert 'id="portfolio-simulation"' not in html
    assert 'portfolio-capital-runs' not in html
    assert 'renderPortfolioStatus' not in app
    assert '/api/portfolio/validation-status' not in server
