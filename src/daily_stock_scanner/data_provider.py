from __future__ import annotations

from datetime import datetime, timedelta, timezone
import pandas as pd
import yfinance as yf


class MarketDataProvider:
    """Fetches premarket + regular session market data."""

    def fetch_intraday(self, symbol: str) -> pd.DataFrame:
        df = yf.download(
            tickers=symbol,
            period="2d",
            interval="1m",
            prepost=True,
            progress=False,
            auto_adjust=False,
            threads=False,
        )
        if df.empty:
            return df
        df = df.rename(columns=str.lower)
        if df.index.tz is None:
            df.index = df.index.tz_localize(timezone.utc)
        return df

    def fetch_daily(self, symbol: str, lookback_days: int) -> pd.DataFrame:
        start = datetime.now(tz=timezone.utc) - timedelta(days=max(lookback_days * 2, 40))
        df = yf.download(
            tickers=symbol,
            start=start.strftime("%Y-%m-%d"),
            interval="1d",
            progress=False,
            auto_adjust=False,
            threads=False,
        )
        if df.empty:
            return df
        return df.rename(columns=str.lower).tail(lookback_days)
