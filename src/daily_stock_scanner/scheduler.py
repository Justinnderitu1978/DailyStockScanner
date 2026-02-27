from __future__ import annotations

import time
from datetime import datetime, timedelta


def sleep_until_next_hour() -> None:
    now = datetime.now()
    next_hour = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    seconds = max(1, int((next_hour - now).total_seconds()))
    time.sleep(seconds)
