from datetime import datetime, timezone

from daily_stock_scanner.config import StrategyConfig
from daily_stock_scanner.models import IndicatorSnapshot, Position
from daily_stock_scanner.strategy import SignalEngine


def _snapshot(price: float, adr: float, rvol: float, vwap_dist: float, momentum: float) -> IndicatorSnapshot:
    return IndicatorSnapshot(
        symbol="TEST",
        last_price=price,
        adr_pct=adr,
        rvol=rvol,
        vwap_distance_pct=vwap_dist,
        momentum_pct=momentum,
        timestamp=datetime.now(tz=timezone.utc),
    )


def test_buy_signal_when_all_factors_are_positive() -> None:
    engine = SignalEngine(StrategyConfig())
    rec = engine.recommend(_snapshot(100.0, 3.0, 1.8, 0.7, 1.2))

    assert rec.signal == "BUY"
    assert rec.take_profit_price == 101.5


def test_take_profit_sell_when_open_position_hits_target() -> None:
    engine = SignalEngine(StrategyConfig())
    position = Position(
        symbol="TEST",
        entry_price=100.0,
        quantity=1,
        take_profit_price=101.5,
        stop_price=99.25,
        opened_at=datetime.now(tz=timezone.utc),
    )

    rec = engine.recommend(_snapshot(101.7, 2.5, 1.5, 0.5, 0.8), open_position=position)

    assert rec.signal == "SELL"
    assert rec.rationale == "Take-profit target reached"


def test_sell_signal_when_breakdown_happens_with_open_position() -> None:
    engine = SignalEngine(StrategyConfig())
    position = Position(
        symbol="TEST",
        entry_price=100.0,
        quantity=1,
        take_profit_price=101.5,
        stop_price=99.25,
        opened_at=datetime.now(tz=timezone.utc),
    )

    rec = engine.recommend(_snapshot(99.8, 1.0, 0.6, -1.2, -1.1), open_position=position)

    assert rec.signal == "SELL"
