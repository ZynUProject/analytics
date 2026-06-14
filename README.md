# zynu-analytics

Python analytics pipeline for the [ZynU](https://zynu.net) platform.
Collects view and engagement events, aggregates them into daily summaries,
and exports to CSV, JSON, or PostgreSQL.

## Requirements

- Python 3.11+
- PostgreSQL (optional, for DB export)

## Setup

```bash
pip install -r requirements.txt
cp config.example.yaml config.yaml
# edit config.yaml with your API key
```

## Architecture

```
collectors/          <- Poll ZynU API for raw events
  view_collector.py
  engagement_collector.py

processors/          <- Aggregate raw events into daily buckets
  aggregator.py

exporters/           <- Write results to CSV / JSON / DB
  csv_exporter.py
  json_exporter.py

utils/
  db.py              <- PostgreSQL upsert helper
```

## License

MIT © [ZynU](https://zynu.net)
