from __future__ import annotations

from datetime import datetime, timezone

from .analytics import AnalyticsEngine
from .config import RuntimeConfig, StrategyConfig
from .data_provider import MarketDataProvider
from .messaging import ConsolePublisher, Publisher, WebhookPublisher
from .models import Position, TradeRecommendation
from .strategy import SignalEngine


class TradingSystem:
    def __init__(self, strategy_config: StrategyConfig | None = None, runtime_config: RuntimeConfig | None = None) -> None:
        self.strategy_config = strategy_config or StrategyConfig()
        self.runtime_config = runtime_config or RuntimeConfig()
        self.data = MarketDataProvider()
        self.analytics = AnalyticsEngine()
        self.signal_engine = SignalEngine(self.strategy_config)
        self.publishers: list[Publisher] = [ConsolePublisher()]
        self.positions: dict[str, Position] = {}
        if self.runtime_config.webhook_url:
            self.publishers.append(WebhookPublisher(self.runtime_config.webhook_url))

    def analyze_symbol(self, symbol: str) -> TradeRecommendation | None:
        intraday = self.data.fetch_intraday(symbol)
        daily = self.data.fetch_daily(symbol, self.runtime_config.lookback_days)
        snapshot = self.analytics.build_snapshot(symbol, intraday, daily)
        if not snapshot:
            return None
        open_position = self.positions.get(symbol)
        recommendation = self.signal_engine.recommend(snapshot, open_position=open_position)
        self._apply_recommendation(recommendation)
        return recommendation

    def _apply_recommendation(self, recommendation: TradeRecommendation) -> None:
        if recommendation.signal == "BUY" and recommendation.symbol not in self.positions:
            self.positions[recommendation.symbol] = Position(
                symbol=recommendation.symbol,
                entry_price=recommendation.entry_price,
                quantity=1,
                take_profit_price=recommendation.take_profit_price,
                stop_price=recommendation.stop_price,
                opened_at=datetime.now(tz=timezone.utc),
            )
        elif recommendation.signal == "SELL":
            self.positions.pop(recommendation.symbol, None)

    def run_cycle(self, watchlist: list[str]) -> list[TradeRecommendation]:
        recommendations: list[TradeRecommendation] = []
        for symbol in watchlist:
            recommendation = self.analyze_symbol(symbol)
            if recommendation is None:
                continue
            recommendations.append(recommendation)
            for publisher in self.publishers:
                publisher.publish(recommendation)
        return recommendations
