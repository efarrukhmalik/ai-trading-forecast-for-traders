from __future__ import annotations

BOOK_SYMBOLS: list[str] = [
    "SPY",
    "QQQ",
    "NVDA",
    "IWM",
    "AAPL",
    "MSFT",
    "TSLA",
    "AMD",
    "GLD",
    "TLT",
    "META",
    "AMZN",
    "NFLX",
    "XLE",
    "JPM",
    "NQ=F",
    "EURUSD=X",
    "BTC-USD",
    "DIA",
    "CL=F",
    "ETH-USD",
]

SYMBOL_ASSET_CLASS: dict[str, str] = {
    "SPY": "etf",
    "QQQ": "etf",
    "NVDA": "stock",
    "IWM": "etf",
    "AAPL": "stock",
    "MSFT": "stock",
    "TSLA": "stock",
    "AMD": "stock",
    "GLD": "etf",
    "TLT": "etf",
    "META": "stock",
    "AMZN": "stock",
    "NFLX": "stock",
    "XLE": "etf",
    "JPM": "stock",
    "NQ=F": "futures",
    "EURUSD=X": "forex",
    "BTC-USD": "crypto",
    "DIA": "etf",
    "CL=F": "futures",
    "ETH-USD": "crypto",
}

ETF_SYMBOLS = {"SPY", "QQQ", "IWM", "DIA", "XLE", "XLK", "XLF", "TLT", "GLD", "SLV"}


def normalize_symbol(symbol: str) -> str:
    return symbol.strip().upper()


def infer_asset_class(symbol: str) -> str:
    normalized = normalize_symbol(symbol)
    if normalized in SYMBOL_ASSET_CLASS:
        return SYMBOL_ASSET_CLASS[normalized]
    if normalized.endswith("-USD"):
        return "crypto"
    if normalized.endswith("=X"):
        return "forex"
    if normalized.endswith("=F"):
        return "futures"
    if normalized in ETF_SYMBOLS:
        return "etf"
    return "unknown"
