# AI Trading Forecast for Traders

Forecasts, scenarios, risk, and trade-planning analysis for active traders.

AI Trading Forecast for Traders is a free public desktop app for practicing structured market analysis. It lets a user choose a default symbol or type a custom symbol, run a three-timeframe workflow, and generate charts, CSV files, JSON summaries, and Word/markdown reports.

The app is designed for education, research, demonstration, personal analysis, simulation, and paper-trading practice. It does not include live broker execution.

## Relationship to The Failed Trader Book

AI Trading Forecast for Traders is a separate free public project. It may be useful to readers of The Failed Trader, but it is not required to read the book and is not bundled with the commercial manuscript. The app is provided as an optional educational and research tool so traders can practice structured analysis, forecasting, scenario review, risk checks, and report generation.

Users may also use their own charting platforms, spreadsheets, notebooks, or analysis tools.

## What The App Does

- Downloads or loads OHLCV market data through a connector-based data layer.
- Builds Structure, Setup, and Execution profiles.
- Calculates moving averages, RSI, MACD status, ATR, structure labels, setup score, and example risk.
- Generates PNG charts, CSV tables, JSON decision summaries, and Word/markdown reports.
- Keeps outputs in timestamped folders for review.

## Screenshots

Screenshots can be added here after the first public release.

## Three Timeframe Workflow

- Structure Profile: 1-hour candles / 1 month
- Setup Profile: 15-minute candles / 5 days
- Execution Profile: 5-minute candles / 2 days

## Supported Default Symbols

`SPY`, `QQQ`, `NVDA`, `IWM`, `AAPL`, `MSFT`, `TSLA`, `AMD`, `GLD`, `TLT`, `META`, `AMZN`, `NFLX`, `XLE`, `JPM`, `NQ=F`, `EURUSD=X`, `BTC-USD`, `DIA`, `CL=F`, `ETH-USD`

Users can type a custom symbol. If the custom field is not empty, it overrides the dropdown.

## Data Source and Commercial Use Notice

The app may include a default Yahoo Finance / yfinance-style connector for educational, research, demonstration, and personal analysis workflows.

This default connector is not intended for commercial use, redistribution, production trading systems, client-facing financial products, paid advisory services, or institutional use.

If you use this app for commercial, professional, institutional, client-facing, or production purposes, you must remove or disable the default Yahoo Finance / yfinance-style connector and replace it with a properly licensed commercial market-data connector. You are also responsible for complying with all market-data vendor terms, exchange rules, redistribution restrictions, and applicable laws.

Do not imply that Yahoo, Yahoo Finance, or yfinance sponsors, endorses, licenses, or supports this app.

See [docs/data_connectors.md](docs/data_connectors.md) for connector details.

## Install

```bat
setup_windows.bat
```

Or manually:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run

```bat
run_app.bat
```

Or:

```bat
python -m ai_trading_forecast_for_traders
```

## Outputs

Each run creates a folder like:

```text
outputs/
  EURUSD_X_20260626_143000/
    data/
    figures/
    tables/
    reports/
    json/
    logs/
```

Generated outputs include PNG charts, OHLCV CSV files, forecast CSV files, decision JSON, a Word report, and a markdown report.

## Existing Sample Outputs

You may place existing output packages in `sample_outputs/` for reference. The app does not require this folder to contain files.

Generated sample or output packages should not be committed unless they are small, public-safe examples.

## Configuration

Copy `.env.example` or `appsettings.example.json` to a private local config if needed. Do not commit real secrets.

Default:

```text
DATA_CONNECTOR=demo_yahoo
```

Commercial placeholder:

```text
DATA_CONNECTOR=commercial_provider
COMMERCIAL_PROVIDER_NAME=
COMMERCIAL_PROVIDER_API_KEY=
COMMERCIAL_PROVIDER_BASE_URL=
```

Commercial users should remove or disable `YahooDemoConnector` from their deployment and configure a licensed commercial data connector before any professional, client-facing, institutional, production, or paid use.

## Build EXE

Optional packaging uses PyInstaller:

```bat
build_exe.bat
```

## Limitations

- The default connector is intended for educational/demo/personal research workflows.
- Market-data availability varies by symbol, interval, and provider.
- Forecasts are scenario estimates, not predictions or guarantees.
- The app does not place trades, connect to brokers, or manage live accounts.

## Risk Note

Trading involves risk. This app is a planning and learning tool. It does not provide financial advice, guarantee results, or replace independent judgment.

## Contributing

Issues and pull requests are welcome. Keep contributions public-safe: no secrets, no private data, no broker execution, and no proprietary market-data redistribution.

## License

MIT License. See [LICENSE](LICENSE).
