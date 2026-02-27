from __future__ import annotations

import argparse

from .engine import TradingSystem
from .scheduler import sleep_until_next_hour


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Hourly stock scanner and signal engine")
    parser.add_argument("--watchlist", nargs="+", required=True, help="Ticker symbols")
    parser.add_argument("--run-once", action="store_true", help="Run one cycle and exit")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    system = TradingSystem()
    while True:
        system.run_cycle(args.watchlist)
        if args.run_once:
            break
        sleep_until_next_hour()


if __name__ == "__main__":
    main()
