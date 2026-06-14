"""
aggregator.py
Aggregates raw view and engagement events into daily/weekly summaries
grouped by video, channel, country, and device.
"""

from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class VideoStats:
    video_id: str
    date: str
    views: int = 0
    unique_viewers: set = field(default_factory=set)
    total_watch_seconds: float = 0.0
    completions: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    sources: dict = field(default_factory=lambda: defaultdict(int))
    countries: dict = field(default_factory=lambda: defaultdict(int))
    devices: dict = field(default_factory=lambda: defaultdict(int))

    @property
    def unique_viewer_count(self) -> int:
        return len(self.unique_viewers)

    @property
    def avg_watch_seconds(self) -> float:
        return round(self.total_watch_seconds / self.views, 2) if self.views else 0.0

    @property
    def completion_rate(self) -> float:
        return round(self.completions / self.views, 4) if self.views else 0.0

    def to_dict(self) -> dict:
        return {
            "video_id": self.video_id,
            "date": self.date,
            "views": self.views,
            "unique_viewers": self.unique_viewer_count,
            "total_watch_seconds": self.total_watch_seconds,
            "avg_watch_seconds": self.avg_watch_seconds,
            "completion_rate": self.completion_rate,
            "likes": self.likes,
            "comments": self.comments,
            "shares": self.shares,
            "top_source": max(self.sources, key=self.sources.get, default="unknown"),
            "top_country": max(self.countries, key=self.countries.get, default="unknown"),
        }


class DailyAggregator:
    """Aggregates events into per-video daily buckets."""

    def __init__(self):
        self._buckets: dict[tuple, VideoStats] = {}

    def _key(self, video_id: str, date: str) -> tuple:
        return (video_id, date)

    def _get_bucket(self, video_id: str, date: str) -> VideoStats:
        key = self._key(video_id, date)
        if key not in self._buckets:
            self._buckets[key] = VideoStats(video_id=video_id, date=date)
        return self._buckets[key]

    def ingest_view(self, event) -> None:
        date = datetime.fromisoformat(event.timestamp).strftime("%Y-%m-%d")
        bucket = self._get_bucket(event.video_id, date)
        bucket.views += 1
        bucket.unique_viewers.add(event.user_id)
        bucket.total_watch_seconds += event.watch_duration
        if event.completion_rate >= 0.9:
            bucket.completions += 1
        bucket.sources[event.source] += 1
        bucket.countries[event.country] += 1
        bucket.devices[event.device] += 1

    def ingest_engagement(self, event) -> None:
        if not event.video_id:
            return
        date = datetime.fromisoformat(event.timestamp).strftime("%Y-%m-%d")
        bucket = self._get_bucket(event.video_id, date)
        if event.event_type == "like": bucket.likes += 1
        elif event.event_type == "unlike": bucket.likes = max(0, bucket.likes - 1)
        elif event.event_type == "comment": bucket.comments += 1
        elif event.event_type == "share": bucket.shares += 1

    def flush(self) -> list[dict]:
        results = [b.to_dict() for b in self._buckets.values()]
        self._buckets.clear()
        return results
