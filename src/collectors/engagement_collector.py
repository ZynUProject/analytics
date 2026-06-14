"""
engagement_collector.py
Collects likes, comments, shares, and subscriber events.
"""

import time
import logging
import requests
from dataclasses import dataclass
from typing import Literal, Generator

logger = logging.getLogger(__name__)

EventType = Literal["like", "unlike", "comment", "share", "subscribe", "unsubscribe"]


@dataclass
class EngagementEvent:
    event_type: EventType
    video_id: str | None
    channel_id: str
    user_id: str
    timestamp: str
    metadata: dict


class EngagementCollector:
    BASE_URL = "https://api.zynu.net/v1"

    def __init__(self, api_key: str, poll_interval: int = 60):
        self.api_key = api_key
        self.poll_interval = poll_interval
        self.session = requests.Session()
        self.session.headers["Authorization"] = f"Bearer {api_key}"

    def collect(self, event_types: list[EventType] | None = None) -> Generator[EngagementEvent, None, None]:
        cursor = None
        params_base = {"limit": 500}
        if event_types:
            params_base["types"] = ",".join(event_types)

        while True:
            try:
                params = {**params_base, **({"cursor": cursor} if cursor else {})}
                resp = self.session.get(
                    f"{self.BASE_URL}/analytics/events/engagement",
                    params=params, timeout=30
                )
                resp.raise_for_status()
                data = resp.json()

                for raw in data.get("events", []):
                    yield EngagementEvent(
                        event_type=raw["type"],
                        video_id=raw.get("video_id"),
                        channel_id=raw["channel_id"],
                        user_id=raw.get("user_id", "anonymous"),
                        timestamp=raw["timestamp"],
                        metadata=raw.get("metadata", {}),
                    )

                cursor = data.get("next_cursor")
                if not cursor:
                    time.sleep(self.poll_interval)
            except requests.RequestException as exc:
                logger.error("Engagement collector error: %s", exc)
                time.sleep(30)
