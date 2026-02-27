from __future__ import annotations

from datetime import datetime, timezone

from .config import StrategyConfig
from .models import IndicatorSnapshot, Position, TradeRecommendation


class SignalEngine:
    def __init__(self, config: StrategyConfig) -> None:
        self.config = config

    def recommend(self, snapshot: IndicatorSnapshot, open_position: Position | None = None) -> TradeRecommendation:
        # Position management first: explicit take-profit and stop-loss exits.
        if open_position is not None:
            if snapshot.last_price >= open_position.take_profit_price:
                return self._sell(snapshot, "Take-profit target reached", confidence=1.0)
            if snapshot.last_price <= open_position.stop_price:
                return self._sell(snapshot, "Stop-loss threshold reached", confidence=1.0)

        score = 0.0
        reasons: list[str] = []

        if snapshot.rvol >= self.config.min_rvol:
            score += 0.35
            reasons.append("RVOL confirms unusual participation")

        if snapshot.adr_pct >= self.config.min_adr_pct:
            score += 0.25
            reasons.append("ADR implies enough intraday movement")

        if snapshot.momentum_pct > 0:
            score += 0.2
            reasons.append("Positive hourly momentum")

        if snapshot.vwap_distance_pct > 0:
            score += 0.2
            reasons.append("Trading above VWAP")

        entry = snapshot.last_price
        take_profit = entry + self.config.target_profit_per_share
        stop = max(0.01, entry - self.config.stop_loss_per_share)

        if open_position is not None and (snapshot.momentum_pct < -0.8 or snapshot.vwap_distance_pct < -1.0):
            return self._sell(snapshot, "Momentum deterioration or VWAP breakdown", confidence=max(0.4, round(score, 2)))

        if score >= 0.70 and open_position is None:
            signal = "BUY"
            rationale = "; ".join(reasons)
        else:
            signal = "HOLD"
            rationale = "No high-conviction setup"

        return TradeRecommendation(
            symbol=snapshot.symbol,
            signal=signal,
            entry_price=entry,
            take_profit_price=take_profit,
            stop_price=stop,
            confidence=round(score, 2),
            rationale=rationale,
            timestamp=datetime.now(tz=timezone.utc),
        )

    def _sell(self, snapshot: IndicatorSnapshot, rationale: str, confidence: float) -> TradeRecommendation:
        return TradeRecommendation(
            symbol=snapshot.symbol,
            signal="SELL",
            entry_price=snapshot.last_price,
            take_profit_price=snapshot.last_price,
            stop_price=snapshot.last_price,
            confidence=confidence,
            rationale=rationale,
            timestamp=datetime.now(tz=timezone.utc),
        )
