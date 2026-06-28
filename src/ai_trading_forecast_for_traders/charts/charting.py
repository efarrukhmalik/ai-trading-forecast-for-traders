from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

from ai_trading_forecast_for_traders.utils.files import ensure_dir


def _format_x_labels(ax: plt.Axes, frame: pd.DataFrame) -> None:
    if frame.empty:
        return
    positions = np.linspace(0, len(frame) - 1, min(6, len(frame))).astype(int)
    labels = [frame.index[i].strftime("%m-%d %H:%M") if hasattr(frame.index[i], "strftime") else str(frame.index[i]) for i in positions]
    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=30, ha="right")


def plot_candlestick(
    frame: pd.DataFrame,
    output_path: str | Path,
    title: str,
    zones: pd.DataFrame | None = None,
    channel: dict[str, object] | None = None,
) -> Path:
    target = Path(output_path)
    ensure_dir(target.parent)
    plot_frame = frame.tail(180).copy()
    fig, ax = plt.subplots(figsize=(11, 6.5), dpi=160)
    candle_width = 0.62
    for idx, (_, row) in enumerate(plot_frame.iterrows()):
        open_price = row["open"]
        high = row["high"]
        low = row["low"]
        close = row["close"]
        color = "#159947" if close >= open_price else "#d9362b"
        ax.vlines(idx, low, high, color=color, linewidth=1.0, alpha=0.95)
        body_low = min(open_price, close)
        body_height = max(abs(close - open_price), 1e-6)
        ax.add_patch(Rectangle((idx - candle_width / 2, body_low), candle_width, body_height, color=color, alpha=0.9))

    for column, color, label in [("ma20", "#2867d8", "MA20"), ("ma50", "#6b7280", "MA50")]:
        if column in plot_frame:
            ax.plot(range(len(plot_frame)), plot_frame[column], color=color, linewidth=1.35, label=label)

    if zones is not None and not zones.empty:
        for _, zone in zones.iterrows():
            color = "#177245" if zone["kind"] == "support" else "#b42318"
            ax.axhline(zone["price"], color=color, linestyle="--", linewidth=1.0, alpha=0.75)
            ax.text(len(plot_frame) - 1, zone["price"], f" {zone['kind']}", va="center", fontsize=8, color=color)

    if channel and channel.get("mid"):
        source_x = np.array(channel["x"], dtype=float)
        offset = max(0, len(frame) - len(plot_frame))
        mask = source_x >= offset
        x = source_x[mask] - offset
        color = str(channel.get("color", "blue"))
        for key, linestyle, alpha in [("upper", "--", 0.85), ("mid", "-", 0.65), ("lower", "--", 0.85)]:
            y = np.array(channel[key], dtype=float)[mask]
            ax.plot(x, y, color=color, linestyle=linestyle, linewidth=1.2, alpha=alpha)

    _format_x_labels(ax, plot_frame)
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold")
    ax.set_ylabel("Price")
    ax.grid(True, alpha=0.22)
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    fig.savefig(target)
    plt.close(fig)
    return target


def plot_forecast_overlay(
    frame: pd.DataFrame,
    forecast: pd.DataFrame,
    output_path: str | Path,
    title: str,
    channel: dict[str, object] | None = None,
) -> Path:
    target = Path(output_path)
    ensure_dir(target.parent)
    plot_frame = frame.tail(120).copy()
    fig, ax = plt.subplots(figsize=(11, 6), dpi=160)
    x = np.arange(len(plot_frame))
    ax.plot(x, plot_frame["close"], color="#1f2937", linewidth=1.4, label="Historical close")
    if channel and channel.get("mid"):
        source_x = np.array(channel["x"], dtype=float)
        offset = max(0, len(frame) - len(plot_frame))
        mask = source_x >= offset
        cx = source_x[mask] - offset
        color = str(channel.get("color", "blue"))
        ax.plot(cx, np.array(channel["upper"], dtype=float)[mask], color=color, linestyle="--", alpha=0.6, label="Trend channel")
        ax.plot(cx, np.array(channel["lower"], dtype=float)[mask], color=color, linestyle="--", alpha=0.6)
    start_x = len(plot_frame) - 1
    fx = np.arange(start_x, start_x + len(forecast))
    ax.axvline(start_x, color="#6b7280", linestyle=":", linewidth=1.2, label="Forecast start")
    ax.plot(fx, forecast["median"], color="#f97316", linestyle="--", linewidth=2.0, label="Scenario median")
    ax.fill_between(fx, forecast["low"], forecast["high"], color="#f97316", alpha=0.16, label="Scenario band")
    _format_x_labels(ax, plot_frame)
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold")
    ax.set_ylabel("Price")
    ax.grid(True, alpha=0.22)
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    fig.savefig(target)
    plt.close(fig)
    return target
