import json
from pathlib import Path

from environments.high_speed.a23_s4_terminal_quote_sidecar_generator import generate_s4_terminal_quote_sidecar


def test_s4_sidecar_adds_fresh_quotes_for_all_pairs_at_global_terminal_timestamp(tmp_path):
    dataset = (
        Path(__file__).resolve().parents[3]
        / "data"
        / "derived_scenario"
        / "a23_portfolio_common_market_3m_trend_up_seed20261026"
    )
    source_rows = [
        json.loads(line)
        for path in sorted(dataset.glob("*.jsonl"))
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    expected_terminal_timestamp = max(row["tick"]["timestamp"] for row in source_rows)
    expected_contract_ids = {
        row["tick"]["instrument_id"]
        for row in source_rows
        if str(row["tick"].get("instrument_id", "")).startswith("SYNTHETIC_CONTRACT:")
        and str(row["tick"].get("option_type", "")).upper() in {"CALL", "PUT"}
    }

    manifest_path = generate_s4_terminal_quote_sidecar(dataset, tmp_path / "s4_sidecar")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    output = manifest_path.parent / manifest["output_files"][0]["path"]
    rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines() if line.strip()]
    global_terminal_rows = [
        row for row in rows if row["tick"]["timestamp"] == expected_terminal_timestamp
    ]

    assert manifest["final_terminal_timestamp"] == expected_terminal_timestamp
    assert manifest["final_terminal_quote_rows"] == len(global_terminal_rows)
    assert manifest["final_terminal_quote_rows"] >= 2
    assert all(row["tick"]["quote_only"] is True for row in global_terminal_rows)
    assert all(row["validation_only"] is True for row in global_terminal_rows)
    assert manifest["production_runtime_eligible"] is False
    assert {row["tick"]["instrument_id"] for row in global_terminal_rows} == expected_contract_ids
    assert "SYNTHETIC_CONTRACT:24aec4ad5dc3af61d23ed8d5" in expected_contract_ids
    assert "SYNTHETIC_CONTRACT:d6212b706a914381b081fe0a" in expected_contract_ids



