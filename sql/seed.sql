-- Sample demo opportunities using relative dates so deadlines stay fresh whenever cloned!

INSERT OR IGNORE INTO sources (name, feed_type, feed_url) VALUES
('Demo Curated Directory', 'manual', '');

INSERT OR IGNORE INTO opportunities (
    fingerprint, source_id, title, organization, category, prize_amount, currency,
    deadline_date, is_remote, location, eligibility, url, description
) VALUES
(
    'demo-ai-open-data-hack',
    (SELECT id FROM sources WHERE name = 'Demo Curated Directory'),
    'Global Open Data & AI Hackathon',
    'Open Civic Labs',
    'hackathon',
    25000,
    'USD',
    date('now', '+6 days'),
    1,
    'Global / Online',
    'Students, indie developers, and data practitioners worldwide',
    'https://example.org/open-data-ai-hackathon',
    'Build public-good tools using Python, SQL, and open datasets to improve civic transparency and accessibility.'
),
(
    'demo-oss-maintainer-microgrant',
    (SELECT id FROM sources WHERE name = 'Demo Curated Directory'),
    'Open-Source Developer Microgrant',
    'Commons Tech Foundation',
    'grant',
    10000,
    'USD',
    date('now', '+18 days'),
    1,
    'Global / Online',
    'Independent open-source maintainers with public MIT/Apache repositories',
    'https://example.org/oss-microgrant',
    'Funding for developer utilities, SQL/data libraries, and privacy-first local software.'
),
(
    'demo-stem-builders-scholarship',
    (SELECT id FROM sources WHERE name = 'Demo Curated Directory'),
    'Future Systems & Data Builders Scholarship',
    'Meridian STEM Alliance',
    'scholarship',
    5000,
    'USD',
    date('now', '+28 days'),
    1,
    'United States & Canada',
    'Undergraduate, graduate, and bootcamp students pursuing CS or Data Engineering',
    'https://example.org/stem-builders-scholarship',
    'Awarded to students demonstrating practical public portfolio projects in Python, databases, or software engineering.'
),
(
    'demo-climate-sql-fellowship',
    (SELECT id FROM sources WHERE name = 'Demo Curated Directory'),
    'Civic Data & Climate Analytics Fellowship',
    'EarthMetrics Institute',
    'fellowship',
    15000,
    'USD',
    date('now', '+45 days'),
    1,
    'Remote (North America / Europe)',
    'Early-career analysts and engineers with strong SQL and Python skills',
    'https://example.org/climate-analytics-fellowship',
    '12-week paid remote fellowship analyzing environmental telemetry and publishing open-source dashboards.'
),
(
    'demo-fintech-security-bounty',
    (SELECT id FROM sources WHERE name = 'Demo Curated Directory'),
    'Open Banking CLI & SQLite Extension Bounty',
    'LedgerOpen Collective',
    'bounty',
    3500,
    'USD',
    date('now', '+12 days'),
    1,
    'Global / Online',
    'Open to individual contributors and small teams',
    'https://example.org/open-banking-bounty',
    'Implement an open-source CSV-to-SQLite importer and recurring transaction detector in Python.'
),
(
    'demo-cloud-native-weekend',
    (SELECT id FROM sources WHERE name = 'Demo Curated Directory'),
    'Weekend Indie Web & Automation Hackathon',
    'Builder Guild',
    'hackathon',
    8000,
    'USD',
    date('now', '+34 days'),
    1,
    'Global / Online',
    'Open to solo hackers and teams up to 4',
    'https://example.org/weekend-builder-hack',
    '48-hour sprint to ship useful automation tools, web dashboards, and CLI utilities.'
);

INSERT OR IGNORE INTO tags (name) VALUES
('python'), ('sql'), ('ai'), ('open-source'), ('students'), ('data'), ('remote');

INSERT OR IGNORE INTO opportunity_tags (opportunity_id, tag_id)
SELECT o.id, t.id FROM opportunities o, tags t
WHERE (o.fingerprint = 'demo-ai-open-data-hack' AND t.name IN ('python', 'sql', 'ai', 'data', 'remote'))
   OR (o.fingerprint = 'demo-oss-maintainer-microgrant' AND t.name IN ('open-source', 'python', 'remote'))
   OR (o.fingerprint = 'demo-stem-builders-scholarship' AND t.name IN ('students', 'python', 'data'))
   OR (o.fingerprint = 'demo-climate-sql-fellowship' AND t.name IN ('sql', 'python', 'data', 'remote'))
   OR (o.fingerprint = 'demo-fintech-security-bounty' AND t.name IN ('python', 'sql', 'open-source'))
   OR (o.fingerprint = 'demo-cloud-native-weekend' AND t.name IN ('python', 'remote', 'open-source'));

INSERT OR IGNORE INTO saved_bookmarks (opportunity_id, status, notes)
SELECT id, 'in_progress', 'Strong fit for Python + SQL portfolio project'
FROM opportunities WHERE fingerprint = 'demo-ai-open-data-hack';

INSERT OR IGNORE INTO saved_bookmarks (opportunity_id, status, notes)
SELECT id, 'bookmarked', 'Prepare open-source repo links before applying'
FROM opportunities WHERE fingerprint = 'demo-oss-maintainer-microgrant';
