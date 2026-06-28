# Data Connectors

## Data Source and Commercial Use Notice

AI Trading Forecast for Traders may include a default Yahoo Finance / yfinance-style data connector for educational, research, demonstration, and personal analysis workflows.

This default connector is not intended for commercial use, redistribution, production trading systems, client-facing financial products, paid advisory services, or institutional use.

If you use this app for commercial, professional, institutional, client-facing, or production purposes, you must remove or disable the default Yahoo Finance / yfinance-style connector and replace it with a properly licensed commercial market-data connector. You are also responsible for complying with all market-data vendor terms, exchange rules, redistribution restrictions, and applicable laws.

The app is designed with a connector-based data layer so users can swap the default educational data source for a licensed provider.

Do not imply that Yahoo, Yahoo Finance, or yfinance sponsors, endorses, licenses, or supports this app.

## Connector Choices

The default setting is:

```text
DATA_CONNECTOR=demo_yahoo
```

This uses `YahooDemoConnector`, which calls a Yahoo Finance-style chart endpoint and caches successful downloads locally as CSV files.

Commercial users should remove or disable `YahooDemoConnector` and replace it with:

```text
DATA_CONNECTOR=commercial_provider
COMMERCIAL_PROVIDER_NAME=
COMMERCIAL_PROVIDER_API_KEY=
COMMERCIAL_PROVIDER_BASE_URL=
```

No real API keys should be committed to this repository.

## How The Demo Connector Works

`YahooDemoConnector` requests OHLCV candles for the configured profile:

- Structure Profile: `1h / 1mo`
- Setup Profile: `15m / 5d`
- Execution Profile: `5m / 2d`

When a download succeeds, the connector stores a local CSV cache under `data/market_cache`. If the app is offline later, it can reuse that cached file for the same symbol/profile.

The demo connector is for educational, demonstration, and personal research workflows only. The app should not redistribute Yahoo data.

## How To Replace The Connector

Implement a class that follows the `DataConnector` interface:

```python
class MyLicensedConnector(DataConnector):
    name = "commercial_provider"

    def load_ohlcv(self, symbol: str, profile_key: str) -> pd.DataFrame:
        ...
```

Then wire it in `get_data_connector()` or adapt `CommercialDataConnector`.

For commercial deployments, do not leave `YahooDemoConnector` as a fallback. Configure the app so failed commercial data access blocks the run rather than silently switching to the educational/demo Yahoo connector.

## Required OHLCV Schema

The connector must return a `pandas.DataFrame` indexed by timestamp, with these fields:

- `timestamp`
- `open`
- `high`
- `low`
- `close`
- `volume`
- `symbol`
- `interval`
- `source`

The current engine expects `open`, `high`, `low`, `close`, and `volume` as DataFrame columns. `timestamp` should be the DataFrame index. `symbol`, `interval`, and `source` may be included as columns or DataFrame attrs.

## Timestamp Format

Use timezone-aware timestamps when possible. For US stocks and ETFs, regular-session filtering uses Eastern Time from 9:30 AM to 4:00 PM.

## Commercial Connector Responsibilities

A commercial connector should:

- Use a properly licensed market-data provider.
- Comply with vendor terms and exchange rules.
- Avoid redistributing market data through public repo files.
- Avoid committing secrets.
- Return clean OHLCV rows with enough data for the selected timeframe.
