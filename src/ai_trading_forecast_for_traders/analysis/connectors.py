from __future__ import annotations

import json
import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

import pandas as pd

from ai_trading_forecast_for_traders.config.profiles import TIMEFRAME_PROFILES
from ai_trading_forecast_for_traders.config.settings import AppSettings, load_settings
from ai_trading_forecast_for_traders.config.symbols import infer_asset_class
from ai_trading_forecast_for_traders.utils.files import ensure_dir, safe_symbol_token


APP_USER_AGENT = "AITradingForecastForTraders/0.1"


class DataConnector(ABC):
    """Market-data connector contract.

    Implementations must return an OHLCV DataFrame indexed by timestamp with
    columns: open, high, low, close, volume. Connector code may add attrs such
    as source, symbol, profile_key, and cache_used for reporting.
    """

    name = "base"

    @abstractmethod
    def load_ohlcv(self, symbol: str, profile_key: str) -> pd.DataFrame:
        raise NotImplementedError


class YahooDemoConnector(DataConnector):
    """Educational/demo Yahoo Finance style connector.

    This connector is for educational, demonstration, and personal research use
    only. It should not be used to build commercial products, production trading
    systems, paid advisory services, or institutional workflows. The app does
    not redistribute Yahoo data; it writes local analysis outputs for the user.
    Commercial users must implement or configure a properly licensed commercial
    data connector.
    """

    name = "demo_yahoo"

    def __init__(self, cache_dir: str | Path = "data/market_cache") -> None:
        self.cache_dir = Path(cache_dir)

    def load_ohlcv(self, symbol: str, profile_key: str) -> pd.DataFrame:
        asset_class = infer_asset_class(symbol)
        errors: list[str] = []
        try:
            frame = self._download_yahoo_chart(symbol, profile_key)
            frame = self._filter_regular_session(frame, asset_class)
            frame.attrs["asset_class"] = asset_class
            self._write_cache(frame, symbol, profile_key, asset_class)
            return frame
        except Exception as exc:
            errors.append(f"Yahoo Finance chart API: {exc}")
            time.sleep(0.2)

        cached = self._read_cache(symbol, profile_key, asset_class)
        if cached is not None:
            cached.attrs["asset_class"] = asset_class
            cached.attrs["download_errors"] = errors
            return cached

        raise RuntimeError(
            f"Data unavailable for {symbol} {profile_key}. "
            "Yahoo download failed and no cached CSV was found. "
            f"Details: {'; '.join(errors)}"
        )

    def _cache_paths(self, symbol: str, profile_key: str) -> tuple[Path, Path]:
        profile = TIMEFRAME_PROFILES[profile_key]
        stem = f"{safe_symbol_token(symbol)}_{profile.key}_{profile.yahoo_interval}_{profile.period}"
        return self.cache_dir / f"{stem}.csv", self.cache_dir / f"{stem}.json"

    def _download_yahoo_chart(self, symbol: str, profile_key: str) -> pd.DataFrame:
        profile = TIMEFRAME_PROFILES[profile_key]
        encoded = quote(symbol, safe="")
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}"
            f"?range={profile.period}&interval={profile.yahoo_interval}&includePrePost=false&events=history"
        )
        request = Request(url, headers={"User-Agent": APP_USER_AGENT})
        with urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))

        error = payload.get("chart", {}).get("error")
        if error:
            raise ValueError(str(error))
        result = payload.get("chart", {}).get("result") or []
        if not result:
            raise ValueError(f"Yahoo returned no chart result for {symbol}.")

        chart = result[0]
        timestamps = chart.get("timestamp") or []
        if not timestamps:
            raise ValueError(f"Yahoo returned no timestamps for {symbol} {profile.period} {profile.yahoo_interval}.")

        quote_data = chart["indicators"]["quote"][0]
        frame = pd.DataFrame(
            {
                "open": quote_data.get("open", []),
                "high": quote_data.get("high", []),
                "low": quote_data.get("low", []),
                "close": quote_data.get("close", []),
                "volume": quote_data.get("volume", []),
            },
            index=pd.to_datetime(timestamps, unit="s", utc=True),
        )
        timezone_name = chart.get("meta", {}).get("exchangeTimezoneName")
        if timezone_name:
            try:
                frame.index = frame.index.tz_convert(timezone_name)
            except Exception:
                pass
        frame.index.name = "timestamp"
        frame = frame.dropna(subset=["open", "high", "low", "close"])
        if frame.empty:
            raise ValueError(f"Yahoo returned only empty candles for {symbol}.")
        source = "Yahoo Finance chart API demo connector"
        frame["symbol"] = symbol
        frame["interval"] = profile.yahoo_interval
        frame["source"] = source
        frame.attrs["source"] = source
        frame.attrs["symbol"] = symbol
        frame.attrs["profile_key"] = profile_key
        frame.attrs["cache_used"] = False
        return frame

    def _filter_regular_session(self, frame: pd.DataFrame, asset_class: str) -> pd.DataFrame:
        if frame.empty or asset_class not in {"stock", "etf"}:
            return frame
        index = frame.index
        if index.tz is None:
            index = index.tz_localize("UTC")
        eastern = index.tz_convert("America/New_York")
        mask = (eastern.time >= pd.Timestamp("09:30").time()) & (
            eastern.time <= pd.Timestamp("16:00").time()
        )
        filtered = frame.loc[mask].copy()
        filtered.index = eastern[mask]
        filtered.index.name = "timestamp"
        filtered.attrs.update(frame.attrs)
        return filtered

    def _write_cache(self, frame: pd.DataFrame, symbol: str, profile_key: str, asset_class: str) -> None:
        if frame.empty:
            return
        csv_path, metadata_path = self._cache_paths(symbol, profile_key)
        ensure_dir(csv_path.parent)
        frame.reset_index().to_csv(csv_path, index=False)
        metadata = {
            "symbol": symbol,
            "profile_key": profile_key,
            "asset_class": asset_class,
            "source": frame.attrs.get("source", "Yahoo Finance chart API demo connector"),
            "cached_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "rows": len(frame),
            "first_timestamp": frame.index[0].isoformat(),
            "last_timestamp": frame.index[-1].isoformat(),
        }
        metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    def _read_cache(self, symbol: str, profile_key: str, asset_class: str) -> pd.DataFrame | None:
        csv_path, metadata_path = self._cache_paths(symbol, profile_key)
        if not csv_path.exists():
            return None
        frame = pd.read_csv(csv_path)
        required = {"timestamp", "open", "high", "low", "close"}
        if frame.empty or not required.issubset(frame.columns):
            return None
        frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, errors="coerce")
        frame = frame.dropna(subset=["timestamp", "open", "high", "low", "close"])
        if frame.empty:
            return None
        frame = frame.set_index("timestamp")
        frame = self._filter_regular_session(frame, asset_class)
        metadata = {}
        if metadata_path.exists():
            try:
                metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            except Exception:
                metadata = {}
        source = f"cached CSV from {metadata.get('source', 'Yahoo Finance chart API demo connector')}"
        profile = TIMEFRAME_PROFILES[profile_key]
        if "symbol" not in frame.columns:
            frame["symbol"] = symbol
        if "interval" not in frame.columns:
            frame["interval"] = profile.yahoo_interval
        if "source" not in frame.columns:
            frame["source"] = source
        frame.attrs["source"] = source
        frame.attrs["cache_path"] = str(csv_path)
        frame.attrs["cache_used"] = True
        frame.attrs["symbol"] = symbol
        frame.attrs["profile_key"] = profile_key
        return frame


class CommercialDataConnector(DataConnector):
    """Placeholder for a licensed commercial market-data provider.

    Commercial, professional, institutional, client-facing, or production users
    should implement this class or configure another connector that uses a
    properly licensed provider. Do not put real API keys in source control.
    """

    name = "commercial_provider"

    def __init__(self, provider_name: str = "", api_key: str = "", base_url: str = "") -> None:
        self.provider_name = provider_name
        self.api_key = api_key
        self.base_url = base_url

    def load_ohlcv(self, symbol: str, profile_key: str) -> pd.DataFrame:
        raise NotImplementedError(
            "CommercialDataConnector is a placeholder. Configure a licensed "
            "market-data provider and return the required OHLCV schema."
        )


def get_data_connector(settings: AppSettings | None = None) -> DataConnector:
    active = settings or load_settings()
    connector_name = active.data_connector.strip().lower()
    if connector_name in {"demo_yahoo", "yahoo_demo", "yahoo"}:
        return YahooDemoConnector(cache_dir=active.market_data_cache_dir)
    if connector_name in {"commercial_provider", "commercial"}:
        return CommercialDataConnector(
            provider_name=active.commercial_provider_name,
            api_key=active.commercial_provider_api_key,
            base_url=active.commercial_provider_base_url,
        )
    raise ValueError(f"Unknown DATA_CONNECTOR value: {active.data_connector}")
