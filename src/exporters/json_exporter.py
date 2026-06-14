"""
json_exporter.py
Writes aggregated analytics to JSON format for downstream ingestion.
"""

import json
from datetime import datetime
from pathlib import Path


class JSONExporter:
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(self, rows: list[dict], prefix: str = "analytics") -> str:
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = self.output_dir / f"{prefix}_{ts}.json"
        payload = {
            "exported_at": datetime.utcnow().isoformat(),
            "count": len(rows),
            "rows": rows,
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        return str(filename)
