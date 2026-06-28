from __future__ import annotations

import json

import pandas as pd

from ai_trading_forecast_for_traders.analysis.indicators import add_indicators
from ai_trading_forecast_for_traders.analysis.risk_engine import calculate_risk
from ai_trading_forecast_for_traders.config.symbols import infer_asset_class
from ai_trading_forecast_for_traders.reports.report_writer import build_markdown_report, write_docx_report, write_json
from ai_trading_forecast_for_traders.utils.files import make_run_folder, safe_symbol_token


def test_symbol_sanitization() -> None:
    assert safe_symbol_token("EURUSD=X") == "EURUSD_X"
    assert safe_symbol_token("BTC-USD") == "BTC_USD"
    assert safe_symbol_token("CL=F") == "CL_F"


def test_asset_class_inference() -> None:
    assert infer_asset_class("SPY") == "etf"
    assert infer_asset_class("NVDA") == "stock"
    assert infer_asset_class("EURUSD=X") == "forex"
    assert infer_asset_class("BTC-USD") == "crypto"


def test_output_folder_creation(tmp_path) -> None:
    folder = make_run_folder(tmp_path, "NQ=F")
    assert folder.name.startswith("NQ_F_")
    for child in ["data", "figures", "tables", "reports", "json", "logs"]:
        assert (folder / child).is_dir()


def test_indicator_calculation_on_sample_data() -> None:
    frame = pd.DataFrame(
        {
            "open": range(1, 81),
            "high": range(2, 82),
            "low": range(0, 80),
            "close": range(1, 81),
            "volume": [1000] * 80,
        }
    )
    result = add_indicators(frame)
    assert {"ma20", "ma50", "rsi14", "macd", "macd_signal", "atr14"}.issubset(result.columns)
    assert pd.notna(result["ma20"].iloc[-1])


def test_risk_calculation() -> None:
    result = calculate_risk("SPY", "etf", entry=100, stop=98, target=104)
    assert result.risk_dollars == 1000
    assert result.risk_per_unit == 2
    assert result.reward_risk == 2
    assert result.final_risk_status == "approved"


def test_json_decision_summary_creation(tmp_path) -> None:
    target = write_json(tmp_path / "decision_summary.json", {"symbol": "SPY", "final_decision": "watchlist"})
    payload = json.loads(target.read_text(encoding="utf-8"))
    assert payload["symbol"] == "SPY"
    assert payload["final_decision"] == "watchlist"


def test_report_generation() -> None:
    report = build_markdown_report(
        {
            "symbol": "SPY",
            "asset_class": "etf",
            "generated_at": "2026-01-01T10:00:00",
            "data_source": "demo",
            "final_decision": "watchlist",
            "profile_rows": [{"profile": "Structure", "rows": 10}],
            "indicator_rows": [{"rsi": 55}],
            "structure_summary": "Range.",
            "setup_summary": "Watchlist.",
            "risk_summary": "Approved.",
            "forecast_summary": "Sideways.",
            "generated_files": ["json/decision_summary.json"],
        }
    )
    assert "# AI Trading Forecast for Traders Report" in report
    assert "Data source note:" in report


def test_docx_report_generation(tmp_path) -> None:
    payload = {
        "symbol": "SPY",
        "asset_class": "etf",
        "generated_at": "2026-01-01T10:00:00",
        "data_source": "demo",
        "final_decision": "watchlist",
        "profile_rows": [{"symbol": "SPY", "profile": "Structure Profile", "interval": "1h", "lookback": "1mo", "rows": 80, "last_close": 100, "status": "pass", "structure": "range"}],
        "indicator_rows": [{"symbol": "SPY", "profile": "Structure Profile", "ma20": 100, "ma50": 99, "ma_alignment": "bullish", "rsi": 55, "rsi_status": "balanced", "macd_status": "above signal", "volatility_status": "normal"}],
        "structure_summary": "Range.",
        "setup_summary": "Watchlist.",
        "risk_summary": "Approved.",
        "forecast_summary": "Sideways.",
        "generated_files": ["json/decision_summary.json"],
        "figure_paths": [],
    }
    path = write_docx_report(tmp_path / "report.docx", payload)
    assert path.exists()
    assert path.read_bytes().startswith(b"PK")
