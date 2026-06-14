"""
view_collector.py
Collects raw video view events from the ZynU platform API
and writes them to a local buffer for downstream processing.
"""

import time
import logging
import requests
from typing import Generator
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class ViewEvent:
    video_id: str
    user_id: str
    session_id: str
    watch_duration: float
    total_duration: float
    country: str
    device: str
    source: str
    timestamp: str

    @property
    def completion_rate(self) -> float:
        if self.total_duration == 0:
            return 0.0
        return round(self.watch_duration / self.total_duration, 4)


class ViewCollector:
    """Polls the ZynU analytics API and yields ViewEvent objects."""

    BASE_URL = "https://api.zynu.net/v1"

    def __init__(self, api_key: str, poll_interval: int = 60):
        self.api_key = api_key
        self.poll_interval = poll_interval
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "X-Collector-Version": "0.1.0",
        })

    def _fetch_page(self, cursor: str | None = None) -> dict:
        params = {"limit": 500}
        if cursor:
            params["cursor"] = cursor
        resp = self.session.get(f"{self.BASE_URL}/analytics/events/views", params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def collect(self) -> Generator[ViewEvent, None, None]:
        """Continuously poll for new view events and yield them."""
        cursor = None
        while True:
            try:
                data = self._fetch_page(cursor)
                for raw in data.get("events", []):
                    yield ViewEvent(
                        video_id=raw["video_id"],
                        user_id=raw.get("user_id", "anonymous"),
                        session_id=raw["session_id"],
                        watch_duration=float(raw["watch_duration"]),
                        total_duration=float(raw["total_duration"]),
                        country=raw.get("country", "unknown"),
                        device=raw.get("device", "unknown"),
                        source=raw.get("source", "direct"),
                        timestamp=raw["timestamp"],
                    )
                cursor = data.get("next_cursor")
                if not cursor:
                    logger.debug("No more pages, sleeping %ds", self.poll_interval)
                    time.sleep(self.poll_interval)
            except requests.RequestException as exc:
                logger.error("API error: %s — retrying in 30s", exc)
                time.sleep(30)
