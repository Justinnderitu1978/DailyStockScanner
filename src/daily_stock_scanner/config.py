from dataclasses import dataclass
import os


@dataclass(frozen=True)
class StrategyConfig:
    target_profit_per_share: float = float(os.getenv("DSS_TARGET_PROFIT_PER_SHARE", "1.50"))
    stop_loss_per_share: float = float(os.getenv("DSS_STOP_LOSS_PER_SHARE", "0.75"))
    min_rvol: float = float(os.getenv("DSS_MIN_RVOL", "1.30"))
    min_adr_pct: float = float(os.getenv("DSS_MIN_ADR_PCT", "2.0"))


@dataclass(frozen=True)
class RuntimeConfig:
    webhook_url: str | None = os.getenv("DSS_WEBHOOK_URL")
    lookback_days: int = 20
