"""Keyless RSS/Atom/JSON feed ingestor with deterministic deduplication."""

from __future__ import annotations

import email.utils
import hashlib
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path
from typing import Any

USER_AGENT = "HackathonGrantScout/1.0 (+https://github.com/public-python-sql-tools)"


def compute_fingerprint(title: str, url: str, organization: str = "") -> str:
    """Generate a deterministic hash to deduplicate opportunities across syncs."""
    key = (url.strip().lower() or f"{title.strip().lower()}|{organization.strip().lower()}")
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]


def _strip_html(text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", cleaned).strip()


def _extract_prize_usd(text: str) -> float:
    match = re.search(r"\$\s*([0-9]{1,3}(?:,[0-9]{3})+|[0-9]{3,})(?:\.[0-9]{1,2})?", text or "")
    if not match:
        return 0.0
    try:
        return float(match.group(1).replace(",", ""))
    except ValueError:
        return 0.0


def _parse_deadline_or_default(raw_date: str | None, fallback_days: int = 30) -> str:
    if raw_date:
        # Try ISO YYYY-MM-DD directly
        iso = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", raw_date)
        if iso:
            return iso.group(1)
        try:
            dt = email.utils.parsedate_to_datetime(raw_date)
            # RSS pubDate is usually publish time; give +21d default submission window if it's in the past
            candidate = dt.date()
            if candidate >= date.today():
                return candidate.isoformat()
            return (date.today() + timedelta(days=21)).isoformat()
        except (TypeError, ValueError):
            pass
    return (date.today() + timedelta(days=fallback_days)).isoformat()


def parse_rss_xml(xml_text: str, *, default_category: str = "hackathon", default_org: str = "Community") -> list[dict[str, Any]]:
    """Parse standard RSS 2.0 or Atom XML into normalized opportunity dicts."""
    root = ET.fromstring(xml_text)
    records: list[dict[str, Any]] = []

    # RSS 2.0 <item> elements
    items = root.findall(".//item")
    if items:
        for item in items:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            desc = _strip_html(item.findtext("description") or "")
            pub_date = item.findtext("pubDate")
            if not title:
                continue
            records.append({
                "fingerprint": compute_fingerprint(title, link, default_org),
                "title": title,
                "organization": default_org,
                "category": default_category,
                "prize_amount": _extract_prize_usd(f"{title} {desc}"),
                "currency": "USD",
                "deadline_date": _parse_deadline_or_default(pub_date),
                "is_remote": 1,
                "location": "Global / Online",
                "eligibility": "See official listing",
                "url": link,
                "description": desc[:600],
                "tags": [default_category, "feed"],
            })
        return records

    # Atom <entry> elements
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    entries = root.findall(".//atom:entry", ns) or root.findall(".//entry")
    for entry in entries:
        title = (entry.findtext("atom:title", default="", namespaces=ns) or entry.findtext("title") or "").strip()
        link_el = entry.find("atom:link", ns) or entry.find("link")
        link = link_el.attrib.get("href", "").strip() if link_el is not None else ""
        summary = _strip_html(
            entry.findtext("atom:summary", default="", namespaces=ns) or entry.findtext("summary") or ""
        )
        updated = entry.findtext("atom:updated", default="", namespaces=ns) or entry.findtext("updated")
        if not title:
            continue
        records.append({
            "fingerprint": compute_fingerprint(title, link, default_org),
            "title": title,
            "organization": default_org,
            "category": default_category,
            "prize_amount": _extract_prize_usd(f"{title} {summary}"),
            "currency": "USD",
            "deadline_date": _parse_deadline_or_default(updated),
            "is_remote": 1,
            "location": "Global / Online",
            "eligibility": "See official listing",
            "url": link,
            "description": summary[:600],
            "tags": [default_category, "feed"],
        })
    return records


def load_feed_configs(feeds_path: Path) -> list[dict[str, Any]]:
    if not feeds_path.exists():
        return []
    return json.loads(feeds_path.read_text(encoding="utf-8"))


def fetch_feed_records(feed_cfg: dict[str, Any], timeout: int = 15) -> list[dict[str, Any]]:
    """Fetch and parse a single configured RSS or JSON public feed."""
    url = str(feed_cfg.get("url", "")).strip()
    if not url:
        return []
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="ignore")

    feed_type = str(feed_cfg.get("feed_type", "rss")).lower()
    category = str(feed_cfg.get("category", "hackathon")).lower()
    name = str(feed_cfg.get("name", "Public Feed"))

    if feed_type == "json":
        payload = json.loads(body)
        items = payload if isinstance(payload, list) else payload.get("items", [])
        results: list[dict[str, Any]] = []
        for item in items:
            title = str(item.get("title", "")).strip()
            if not title:
                continue
            item_url = str(item.get("url", "")).strip()
            org = str(item.get("organization", name))
            results.append({
                "fingerprint": compute_fingerprint(title, item_url, org),
                "title": title,
                "organization": org,
                "category": str(item.get("category", category)).lower(),
                "prize_amount": float(item.get("prize_amount", 0) or 0),
                "currency": str(item.get("currency", "USD")),
                "deadline_date": _parse_deadline_or_default(item.get("deadline_date")),
                "is_remote": 1 if item.get("is_remote", True) else 0,
                "location": str(item.get("location", "Global / Online")),
                "eligibility": str(item.get("eligibility", "Open to all")),
                "url": item_url,
                "description": str(item.get("description", ""))[:600],
                "tags": list(item.get("tags", [category])),
            })
        return results

    return parse_rss_xml(body, default_category=category, default_org=name)
