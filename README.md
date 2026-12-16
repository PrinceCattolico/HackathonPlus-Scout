# HackathonPlus-Scout

[![Tests](https://github.com/PrinceCattolico/HackathonPlus-Scout/actions/workflows/tests.yml/badge.svg)](https://github.com/PrinceCattolico/HackathonPlus-Scout/actions/workflows/tests.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![SQLite FTS5](https://img.shields.io/badge/SQL-SQLite%20FTS5-003B57?logo=sqlite&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-111111)
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/PrinceCattolico/HackathonPlus-Scout)

A Python and SQLite FTS5 tracker for **UK** hackathons, grants (UKRI / Innovate UK), student bursaries, fellowships, and bounties—with SHA-256 feed deduplication, UK location detection, urgency views, Discord alerts with location tags, and RFC-5545 `.ics` calendar export.

![HackathonPlus-Scout Dashboard](docs/dashboard.png)

## What It Does

- **SQLite FTS5 full-text search (`sql/schema.sql`):** Trigger-synced virtual index across titles, organizations, eligibility, locations, and descriptions.
- **Deadline urgency view (`v_opportunities_enriched`):** Buckets upcoming items into `urgent` (<= 7d), `soon` (<= 30d), `upcoming`, or `expired` using SQLite `julianday()` math.
- **UK-focused RSS/Atom/JSON feed ingestion (`opp_scout/ingestor.py`):** Syncs UKRI funding feeds and UK-filtered Devpost hackathons from `feeds.json`, detects UK cities (`London, UK`, `Manchester, UK`, `Northampton, UK`, etc.), and deduplicates entries by SHA-256 fingerprint.
- **Calendar export (`opp_scout/calendar_export.py`):** Generates `.ics` files with 3-day reminders for Google Calendar, Apple Calendar, or Outlook.
- **CLI, Flask UI & daily alerts:** Search, filter, track bookmark statuses (`bookmarked` → `in_progress` → `submitted` → `won`), and run daily deadline digests via GitHub Actions.

## Quick Start

```bash
git clone https://github.com/PrinceCattolico/HackathonPlus-Scout.git
cd HackathonPlus-Scout

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Initialize and load sample opportunities:

```bash
python -m opp_scout init
python -m opp_scout seed

# Sync enabled feeds from feeds.json
python -m opp_scout sync
```

### CLI Usage

```bash
# Full-text search via SQLite FTS5
python -m opp_scout search "python sql"

# Filter by category and deadline window
python -m opp_scout search --category hackathon --days 30

# Add an entry manually
python -m opp_scout add \
  --title "Civic Data Hackathon" \
  --org "OpenTech" \
  --category hackathon \
  --prize 10000 \
  --deadline 2027-02-15 \
  --tags "python,sql,civic"

# Bookmark and update application status
python -m opp_scout bookmark 1 --status in_progress --notes "Drafting proposal"

# Funding pool breakdown by category
python -m opp_scout funding

# Export saved deadlines to .ics
python -m opp_scout export-ics --bookmarked-only --out exports/saved_deadlines.ics
```

### Web Dashboard

```bash
python -m opp_scout web
# http://127.0.0.1:5003
```

### Daily Deadline Alerts (GitHub Actions)

`.github/workflows/daily-alerts.yml` runs `python -m opp_scout.notify` daily at `14:00 UTC` (and supports manual runs from the **Actions** tab), updating `data/upcoming_deadlines.ics` and `data/UPCOMING.md`. Add `DISCORD_WEBHOOK_URL` under **Settings → Secrets and variables → Actions** to post upcoming UK deadlines (with location and award details) to Discord.

## Configuration

Copy `.env.example` to `.env` to override `OPP_SCOUT_DB_PATH`, `OPP_FEEDS_FILE`, `FLASK_PORT`, or `DISCORD_WEBHOOK_URL`.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
