from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from ai_trading_forecast_for_traders.analysis.data_loader import load_market_data
from ai_trading_forecast_for_traders.analysis.forecasting import build_baseline_forecast
from ai_trading_forecast_for_traders.analysis.indicators import add_indicators, indicator_alignment
from ai_trading_forecast_for_traders.analysis.models import AnalysisResult
from ai_trading_forecast_for_traders.analysis.risk_engine import calculate_risk
from ai_trading_forecast_for_traders.analysis.setup_scoring import choose_setup_type, score_setup
from ai_trading_forecast_for_traders.analysis.structure import (
    classify_structure,
    detect_support_resistance,
    fit_trend_channel,
    validate_data,
)
from ai_trading_forecast_for_traders.charts.charting import plot_candlestick, plot_forecast_overlay
from ai_trading_forecast_for_traders.config.profiles import TIMEFRAME_PROFILES
from ai_trading_forecast_for_traders.config.symbols import infer_asset_class, normalize_symbol
from ai_trading_forecast_for_traders.reports.report_writer import build_markdown_report, write_csv, write_docx_report, write_json, write_markdown
from ai_trading_forecast_for_traders.utils.files import make_run_folder, relative_files, safe_symbol_token


def _round(value: Any, digits: int = 4) -> Any:
    if value is None:
        return ""
    try:
        return round(float(value), digits)
    except Exception:
        return value


def _indicator_row(symbol: str, profile_name: str, frame: pd.DataFrame) -> dict[str, Any]:
    latest = frame.iloc[-1]
    rsi_value = _round(latest.get("rsi14", ""))
    return {
        "symbol": symbol,
        "profile": profile_name,
        "ma20": _round(latest.get("ma20", "")),
        "ma50": _round(latest.get("ma50", "")),
        "ma_alignment": "bullish" if latest.get("ma20", 0) > latest.get("ma50", 0) else "bearish/mixed",
        "rsi": rsi_value,
        "rsi_status": "high" if rsi_value != "" and rsi_value > 65 else "low" if rsi_value != "" and rsi_value < 35 else "balanced",
        "macd_status": "above signal" if latest.get("macd", 0) > latest.get("macd_signal", 0) else "below or mixed",
        "atr": _round(latest.get("atr14", "")),
        "volatility_status": "elevated" if latest.get("atr14", 0) / max(latest.get("close", 1), 1e-9) > 0.04 else "normal",
    }


def _risk_prices(setup_frame: pd.DataFrame, direction: str) -> tuple[float, float, float]:
    latest = setup_frame.iloc[-1]
    entry = float(latest["close"])
    atr = float(latest.get("atr14", 0)) or max(entry * 0.01, 0.01)
    if direction == "down":
        stop = entry + 1.5 * atr
        target = entry - 3.0 * atr
    else:
        stop = entry - 1.5 * atr
        target = entry + 3.0 * atr
    return entry, stop, target


def run_full_analysis(symbol: str, output_root: str | Path = "outputs", cache_dir: str | Path = "data/market_cache") -> AnalysisResult:
    display_symbol = normalize_symbol(symbol)
    if not display_symbol:
        raise ValueError("Please choose or type a symbol.")
    asset_class = infer_asset_class(display_symbol)
    safe_symbol = safe_symbol_token(display_symbol)
    run_folder = make_run_folder(output_root, display_symbol)
    generated_at = datetime.now().isoformat(timespec="seconds")
    warnings: list[str] = []

    frames: dict[str, pd.DataFrame] = {}
    quality_rows: list[dict[str, Any]] = []
    indicator_rows: list[dict[str, Any]] = []
    structures = {}
    zones_by_profile = {}
    channels = {}
    figure_paths: list[str] = []

    for profile_key, profile in TIMEFRAME_PROFILES.items():
        frame = load_market_data(display_symbol, profile_key, cache_dir=cache_dir)
        frame = add_indicators(frame)
        frames[profile_key] = frame
        quality = validate_data(display_symbol, profile.label, frame)
        structure = classify_structure(display_symbol, profile.label, frame)
        structures[profile_key] = structure
        zones = detect_support_resistance(frame)
        zones_by_profile[profile_key] = zones
        channel = fit_trend_channel(frame)
        channels[profile_key] = channel
        if quality.status != "pass":
            warnings.extend(quality.notes)
        quality_rows.append(
            {
                "symbol": display_symbol,
                "profile": profile.label,
                "interval": profile.interval,
                "lookback": profile.period,
                "rows": quality.row_count,
                "last_timestamp": quality.last_timestamp,
                "last_close": quality.last_close,
                "data_source": quality.source,
                "status": quality.status,
                "structure": structure.classification,
            }
        )
        indicator_rows.append(_indicator_row(display_symbol, profile.label, frame))
        write_csv(run_folder / "data" / f"{safe_symbol}_ohlcv_{profile.interval}_{profile.period}.csv", frame)
        figure_name = {
            "structure": "figure_1_structure_profile.png",
            "setup": "figure_2_setup_profile.png",
            "execution": "figure_3_execution_profile.png",
        }[profile_key]
        figure_title = f"Figure {list(TIMEFRAME_PROFILES).index(profile_key) + 1}: {display_symbol} {profile.label}, {profile.interval} / {profile.period}"
        figure_paths.append(str(plot_candlestick(frame, run_folder / "figures" / figure_name, figure_title, zones=zones, channel=channel)))

    setup_alignment, alignment_notes = indicator_alignment(frames["setup"])
    entry, stop, target = _risk_prices(frames["setup"], structures["structure"].direction)
    risk = calculate_risk(display_symbol, asset_class, entry, stop, target)
    setup_type = choose_setup_type(structures["structure"], structures["execution"])
    setup = score_setup(display_symbol, setup_type, structures["structure"], structures["execution"], setup_alignment, risk)
    forecast = build_baseline_forecast(frames["setup"])
    forecast_direction = str(forecast["direction"].iloc[-1])
    figure_paths.append(
        str(
            plot_forecast_overlay(
                frames["setup"],
                forecast,
                run_folder / "figures" / "figure_4_forecast_scenario.png",
                f"Figure 4: {display_symbol} Module Output",
                channel=channels["setup"],
            )
        )
    )

    setup_risk_rows = [
        {
            "symbol": display_symbol,
            "setup_type": setup.setup_type,
            "setup_score": setup.setup_score,
            "setup_status": setup.setup_status,
            "risk_status": risk.final_risk_status,
            "forecast_direction": forecast_direction,
            "final_decision": setup.setup_status,
            "invalidation_reference": risk.example_stop,
        }
    ]
    module_rows = [
        {
            "symbol": display_symbol,
            "model_wrapper": "baseline statistical scenario model",
            "forecast_direction": forecast_direction,
            "forecast_start": _round(float(frames["setup"]["close"].iloc[-1])),
            "median_end": _round(float(forecast["median"].iloc[-1])),
            "low_end": _round(float(forecast["low"].iloc[-1])),
            "high_end": _round(float(forecast["high"].iloc[-1])),
        }
    ]

    write_csv(run_folder / "tables" / "timeframe_profile_summary.csv", quality_rows)
    write_csv(run_folder / "tables" / "indicator_summary.csv", indicator_rows)
    write_csv(run_folder / "tables" / "setup_risk_decision.csv", setup_risk_rows)
    write_csv(run_folder / "tables" / "module_specific_output.csv", module_rows)
    write_csv(run_folder / "data" / "forecast_output.csv", forecast)

    decision_summary = {
        "symbol": display_symbol,
        "safe_symbol": safe_symbol,
        "asset_class": asset_class,
        "generated_at": generated_at,
        "data_source": " / ".join(sorted({row["data_source"] for row in quality_rows})),
        "data_quality_status": "pass" if all(row["status"] == "pass" for row in quality_rows) else "warning",
        "regime_classification": structures["structure"].classification,
        "forecast_direction": forecast_direction,
        "setup_status": setup.setup_status,
        "risk_status": risk.final_risk_status,
        "event_status": "not checked automatically",
        "final_decision": setup.setup_status,
        "setup_score": setup.setup_score,
        "setup_components": setup.components,
        "risk_result": asdict(risk),
        "structure_notes": structures["structure"].notes,
        "indicator_notes": alignment_notes,
        "warnings": warnings,
        "paper_trading_only": True,
        "live_broker_execution": False,
    }
    write_json(run_folder / "json" / "decision_summary.json", decision_summary)

    generated_files = relative_files(run_folder)
    report_payload = {
        "symbol": display_symbol,
        "asset_class": asset_class,
        "generated_at": generated_at,
        "data_source": decision_summary["data_source"],
        "final_decision": setup.setup_status,
        "profile_rows": quality_rows,
        "indicator_rows": indicator_rows,
        "structure_summary": f"{display_symbol} is classified as {structures['structure'].classification}. Channel direction: {channels['structure'].get('direction')}. Support/resistance zones detected: {len(zones_by_profile['setup'])}.",
        "setup_summary": f"{setup.setup_type} scored {setup.setup_score}/100 and produced status: {setup.setup_status}.",
        "risk_summary": f"Example entry {risk.example_entry}, stop {risk.example_stop}, target {risk.example_target}; reward/risk {risk.reward_risk}; status {risk.final_risk_status}.",
        "forecast_summary": f"Baseline scenario direction is {forecast_direction}; median endpoint {round(float(forecast['median'].iloc[-1]), 4)}.",
        "generated_files": generated_files,
        "figure_paths": figure_paths,
    }
    report = build_markdown_report(report_payload)
    report_path = write_markdown(run_folder / "reports" / f"{safe_symbol}_analysis_report.md", report)
    docx_report_path = write_docx_report(run_folder / "reports" / f"{safe_symbol}_analysis_report.docx", report_payload)

    generated_files = relative_files(run_folder)
    report_payload["generated_files"] = generated_files
    report = build_markdown_report(report_payload)
    report_path = write_markdown(run_folder / "reports" / f"{safe_symbol}_analysis_report.md", report)
    docx_report_path = write_docx_report(run_folder / "reports" / f"{safe_symbol}_analysis_report.docx", report_payload)
    generated_files = relative_files(run_folder)
    decision_summary["generated_files"] = generated_files
    write_json(run_folder / "json" / "decision_summary.json", decision_summary)
    write_json(run_folder / "logs" / "run_log.json", {"warnings": warnings, "generated_files": generated_files})

    return AnalysisResult(
        symbol=display_symbol,
        safe_symbol=safe_symbol,
        asset_class=asset_class,
        output_dir=str(run_folder),
        generated_at=generated_at,
        data_source=decision_summary["data_source"],
        final_decision=setup.setup_status,
        profile_rows=quality_rows,
        indicator_rows=indicator_rows,
        setup_risk_rows=setup_risk_rows,
        module_rows=module_rows,
        decision_summary=decision_summary,
        generated_files=generated_files,
        report_path=str(report_path),
        docx_report_path=str(docx_report_path),
        warnings=warnings,
    )
