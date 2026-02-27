from dataclasses import dataclass
from datetime import datetime
from typing import Literal


SignalType = Literal["BUY", "SELL", "HOLD"]


@dataclass(frozen=True)
class IndicatorSnapshot:
    symbol: str
    last_price: float
    adr_pct: float
    rvol: float
    vwap_distance_pct: float
    momentum_pct: float
    timestamp: datetime


@dataclass(frozen=True)
class Position:
    symbol: str
    entry_price: float
    quantity: int
    take_profit_price: float
    stop_price: float
    opened_at: datetime


@dataclass(frozen=True)
class TradeRecommendation:
    symbol: str
    signal: SignalType
    entry_price: float
    take_profit_price: float
    stop_price: float
    confidence: float
    rationale: str
    timestamp: datetime
