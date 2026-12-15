# Hackathon, Grant & Scholarship Scout

[![Tests](https://github.com/PrinceCattolico/HackathonPlus-Scout/actions/workflows/tests.yml/badge.svg)](https://github.com/PrinceCattolico/HackathonPlus-Scout/actions/workflows/tests.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![SQLite FTS5](https://img.shields.io/badge/SQL-SQLite%20FTS5-003B57?logo=sqlite&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-22c55e)
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/PrinceCattolico/HackathonPlus-Scout)

A **Python + SQLite FTS5** aggregator and deadline tracker for hackathons, open-source grants, scholarships, fellowships, and bounties—complete with automatic deduplication, SQL funding analytics, and one-click **`.ics` calendar export**.

> **100% Keyless & Public-Safe:** Works completely offline or with public RSS/JSON feeds listed in `feeds.json`—zero API keys required!

---

## Features

- **SQLite FTS5 Full-Text Search (`sql/schema.sql`):** Synchronized via SQL triggers (`AFTER INSERT/UPDATE/DELETE`) for instant keyword queries across titles, organizations, eligibility, and descriptions.
- **Deadline Urgency Engine (`v_opportunities_enriched`):** Uses SQLite date math (`julianday()`) to categorize opportunities as `urgent` (<= 7d), `soon` (<= 30d), `upcoming`, or `expired`.
- **Keyless RSS/Atom/JSON Feed Sync (`opp_scout/ingestor.py`):** Pulls public feeds from `feeds.json` and deduplicates entries deterministically using SHA-256 fingerprints.
- **RFC-5545 `.ics` Calendar Export (`opp_scout/calendar_export.py`):** Export all upcoming or saved deadlines into Google Calendar, Apple Calendar, or Outlook with built-in 3-day reminders.
- **SQL Analytics (`sql/analytics.sql`):** Funding pools by category, monthly deadline calendar workload, top tags, and personal saved application pipeline.
- **CLI + Flask Web Dashboard:** Search, filter, add opportunities, track application statuses (`bookmarked` -> `in_progress` -> `submitted` -> `won`), and export `.ics`/`.csv`/JSON.

---

## Quick Start

### 1. Clone the repository & set up a virtual environment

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

### 2. Initialize & seed demo opportunities

```bash
python -m opp_scout init
python -m opp_scout seed

# Optionally sync enabled public RSS/JSON feeds from feeds.json:
python -m opp_scout sync
```

### 3. Explore via CLI

```bash
# Full-text search via SQLite FTS5
python -m opp_scout search "python sql"

# Filter by category and upcoming deadline window
python -m opp_scout search --category hackathon --days 30

# Add a custom opportunity manually
python -m opp_scout add \
  --title "Civic Data Hackathon" \
  --org "OpenTech" \
  --category hackathon \
  --prize 10000 \
  --deadline 2027-02-15 \
  --tags "python,sql,civic"

# Bookmark and update status
python -m opp_scout bookmark 1 --status in_progress --notes "Drafting proposal"

# View funding pool breakdown by category
python -m opp_scout funding

# Export deadlines to .ics (Google Calendar / Apple Calendar / Outlook)
python -m opp_scout export-ics --bookmarked-only --out exports/saved_deadlines.ics
```

### 4. Launch the Flask Web Dashboard

```bash
python -m opp_scout web
# Open http://127.0.0.1:5003 in your browser
```

---

## Configuration & Secret Safety

- Copy `.env.example` to `.env` if you want to customize database/feed paths or add a private authenticated feed key later.
- `.env` and `data/*.db` are strictly ignored in `.gitignore` so personal notes, bookmarks, and optional keys are never published.

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
