"""
db.py
Lightweight Supabase/PostgreSQL helper for persisting aggregated rows.
"""

import os
import logging
import psycopg2
import psycopg2.extras

logger = logging.getLogger(__name__)

_conn = None


def get_connection():
    global _conn
    if _conn is None or _conn.closed:
        _conn = psycopg2.connect(os.environ["DATABASE_URL"])
    return _conn


def upsert_daily_stats(rows: list[dict]) -> int:
    if not rows:
        return 0
    conn = get_connection()
    sql = """
        INSERT INTO video_daily_stats
            (video_id, date, views, unique_viewers, total_watch_seconds,
             avg_watch_seconds, completion_rate, likes, comments, shares,
             top_source, top_country)
        VALUES %(v)s
        ON CONFLICT (video_id, date) DO UPDATE SET
            views              = EXCLUDED.views,
            unique_viewers     = EXCLUDED.unique_viewers,
            total_watch_seconds= EXCLUDED.total_watch_seconds,
            avg_watch_seconds  = EXCLUDED.avg_watch_seconds,
            completion_rate    = EXCLUDED.completion_rate,
            likes              = EXCLUDED.likes,
            comments           = EXCLUDED.comments,
            shares             = EXCLUDED.shares,
            top_source         = EXCLUDED.top_source,
            top_country        = EXCLUDED.top_country;
    """
    values = [
        (r["video_id"], r["date"], r["views"], r["unique_viewers"],
         r["total_watch_seconds"], r["avg_watch_seconds"], r["completion_rate"],
         r["likes"], r["comments"], r["shares"], r["top_source"], r["top_country"])
        for r in rows
    ]
    with conn.cursor() as cur:
        psycopg2.extras.execute_values(cur, sql, values, template="%(v)s")
    conn.commit()
    logger.info("Upserted %d rows", len(rows))
    return len(rows)
