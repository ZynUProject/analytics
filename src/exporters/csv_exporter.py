"""
csv_exporter.py
Writes aggregated analytics rows to timestamped CSV files.
"""

import csv
import os
from datetime import datetime
from pathlib import Path


FIELDNAMES = [
    "video_id", "date", "views", "unique_viewers",
    "total_watch_seconds", "avg_watch_seconds", "completion_rate",
    "likes", "comments", "shares", "top_source", "top_country",
]


class CSVExporter:
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(self, rows: list[dict], prefix: str = "analytics") -> str:
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = self.output_dir / f"{prefix}_{ts}.csv"
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        return str(filename)
