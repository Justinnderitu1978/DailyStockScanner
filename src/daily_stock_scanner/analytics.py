from __future__ import annotations

from datetime import datetime, timezone
import numpy as np
import pandas as pd

from .models import IndicatorSnapshot


def _safe_ratio(numerator: float, denominator: float, fallback: float = 0.0) -> float:
    if denominator == 0:
        return fallback
    return numerator / denominator


class AnalyticsEngine:
    def build_snapshot(self, symbol: str, intraday: pd.DataFrame, daily: pd.DataFrame) -> IndicatorSnapshot | None:
        if intraday.empty or daily.empty:
            return None

        intraday = intraday.copy()
        intraday["typical_price"] = (intraday["high"] + intraday["low"] + intraday["close"]) / 3
        intraday["tpv"] = intraday["typical_price"] * intraday["volume"]
        cum_vol = intraday["volume"].cumsum()
        cum_tpv = intraday["tpv"].cumsum()
        intraday["vwap"] = np.where(cum_vol > 0, cum_tpv / cum_vol, intraday["close"])

        last = intraday.iloc[-1]
        last_price = float(last["close"])
        vwap_distance_pct = _safe_ratio(last_price - float(last["vwap"]), float(last["vwap"])) * 100

        ranges = (daily["high"] - daily["low"]).tail(20)
        avg_range = float(ranges.mean()) if not ranges.empty else 0.0
        adr_pct = _safe_ratio(avg_range, last_price) * 100

        avg_daily_vol = float(daily["volume"].tail(20).mean()) if "volume" in daily else 0.0
        current_volume = float(intraday["volume"].sum())
        rvol = _safe_ratio(current_volume, avg_daily_vol)

        ref_open = float(intraday.iloc[0]["open"])
        momentum_pct = _safe_ratio(last_price - ref_open, ref_open) * 100

        return IndicatorSnapshot(
            symbol=symbol,
            last_price=last_price,
            adr_pct=adr_pct,
            rvol=rvol,
            vwap_distance_pct=vwap_distance_pct,
            momentum_pct=momentum_pct,
            timestamp=datetime.now(tz=timezone.utc),
        )
