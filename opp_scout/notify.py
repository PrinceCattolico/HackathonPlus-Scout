"""Daily deadline digest formatter and optional Discord webhook notifier."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from .config import get_feeds_path, load_env_file
from .db import search_opportunities, seed_demo_data, upsert_opportunity
from .ingestor import fetch_feed_records, load_feed_configs


def format_digest(items: list[dict], limit: int = 8) -> str:
    if not items:
        return "No upcoming hackathon, grant, or scholarship deadlines within the window."
    lines = ["**HackathonPlus-Scout — Upcoming Deadlines**", ""]
    for o in items[:limit]:
        prize = f" (${o['prize_amount']:,.0f})" if o.get("prize_amount") else ""
        url_part = f" — {o['url']}" if o.get("url") else ""
        lines.append(
            f"- [{o['category'].upper()}] **{o['title']}**{prize} — due {o['deadline_date']} "
            f"({o['days_remaining']}d left){url_part}"
        )
    return "\n".join(lines)


def send_discord_webhook(webhook_url: str, message: str) -> None:
    payload = json.dumps({"content": message[:1950]}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "HackathonPlusScout/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        resp.read()


def run_daily_digest(db_path: str | Path | None = None, max_days: int = 21) -> int:
    load_env_file()
    feeds = [f for f in load_feed_configs(get_feeds_path()) if f.get("enabled", True)]
    synced = 0
    for feed in feeds:
        try:
            for rec in fetch_feed_records(feed):
                upsert_opportunity(
                    rec,
                    source_name=feed.get("name", "Public Feed"),
                    feed_type=feed.get("feed_type", "rss"),
                    feed_url=feed.get("url", ""),
                    db_path=db_path,
                )
                synced += 1
        except (urllib.error.URLError, ValueError, OSError):
            continue

    if synced == 0:
        seed_demo_data(db_path)

    upcoming = search_opportunities(max_days=max_days, include_expired=False, limit=15, db_path=db_path)
    digest = format_digest(upcoming)
    print(digest)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        Path(summary_path).write_text(digest + "\n", encoding="utf-8")

    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if webhook:
        send_discord_webhook(webhook, digest)
        print("Sent digest to Discord webhook.")
    return 0


if __name__ == "__main__":
    sys.exit(run_daily_digest())
