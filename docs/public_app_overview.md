# Public App Overview

AI Trading Forecast for Traders is a separate free public educational and research project. It is not bundled with, sold with, licensed through, or commercially distributed as part of The Failed Trader book.

The app may be useful to readers who want a structured way to practice market review, scenario thinking, risk checks, and report generation. It is optional. The book does not require the app. Readers can use their own charts, spreadsheets, notebooks, brokers, or analysis tools instead.

## Short Manuscript Introduction Note

A free public companion tool, AI Trading Forecast for Traders, can be published as a standalone GitHub repository. The tool is offered separately for personal learning, research, and practice. It is not required to read this book, and readers are free to use their own charts, spreadsheets, notebooks, brokers, or analysis tools instead.

The public app may include a default educational/demo market-data connector. Anyone using the app for commercial, professional, institutional, client-facing, or production purposes is responsible for replacing that connector with a properly licensed commercial market-data provider and complying with all applicable vendor, exchange, and data-usage rules.

## What The Public App Does

- Runs a three-timeframe analysis workflow.
- Generates charts, CSV files, JSON summaries, and markdown reports.
- Supports default symbols and custom symbols.
- Uses a connector-based data layer.
- Avoids live broker execution.

## What The Public App Does Not Do

- It does not place trades.
- It does not connect to live broker accounts.
- It does not provide guaranteed outcomes.
- It does not redistribute market data through the public repository.
- It is not required for the commercial manuscript.

## Data Connector Positioning

The default `YahooDemoConnector` is included only for educational, research, demonstration, and personal analysis workflows. Commercial, professional, institutional, client-facing, or production users must replace it with a properly licensed market-data provider.

## Generated Files

Each analysis run creates a timestamped folder containing:

- `data/`
- `figures/`
- `tables/`
- `reports/`
- `json/`
- `logs/`

Generated outputs should generally stay out of Git unless they are small, intentional, public-safe examples.
