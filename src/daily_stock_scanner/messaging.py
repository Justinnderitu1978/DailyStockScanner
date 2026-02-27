from __future__ import annotations

import json
from dataclasses import asdict
from typing import Protocol

import requests

from .models import TradeRecommendation


class Publisher(Protocol):
    def publish(self, recommendation: TradeRecommendation) -> None:
        ...


class ConsolePublisher:
    def publish(self, recommendation: TradeRecommendation) -> None:
        payload = asdict(recommendation)
        payload["timestamp"] = recommendation.timestamp.isoformat()
        print(json.dumps(payload, default=str))


class WebhookPublisher:
    def __init__(self, url: str, timeout_s: int = 10) -> None:
        self.url = url
        self.timeout_s = timeout_s

    def publish(self, recommendation: TradeRecommendation) -> None:
        text = (
            f"[{recommendation.signal}] {recommendation.symbol} | entry={recommendation.entry_price:.2f} "
            f"tp={recommendation.take_profit_price:.2f} stop={recommendation.stop_price:.2f} "
            f"conf={recommendation.confidence:.2f} | {recommendation.rationale}"
        )
        requests.post(self.url, json={"text": text}, timeout=self.timeout_s)
