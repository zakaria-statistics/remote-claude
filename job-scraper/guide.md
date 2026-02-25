# Job Scraper Guide

A CLI tool that scrapes DevOps, Cloud, MLOps, and infrastructure job listings from multiple platforms and outputs them as JSON.

## Supported Platforms

| Platform | Method | Scope |
|----------|--------|-------|
| Indeed | HTML scraping (StealthyFetcher) | 9 country domains (MA, FR, DE, NL, BE, LU, PL, CH, UK) |
| RemoteOK | JSON API | Global remote jobs |
| Arbeitnow | JSON API | EU/remote tech jobs |
| Rekrute | HTML scraping (Fetcher) | Morocco |

## Setup

```bash
cd /root/work/job-scraper

# Create and activate the virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install browser drivers for Scrapling (needed for Indeed/Rekrute)
scrapling install
```

Activate the venv before every session:

```bash
source .venv/bin/activate
```

## Usage

Run from the `job-scraper/` directory:

```bash
# Scrape all platforms, all keywords, all regions
python main.py

# Verbose output (debug logs)
python main.py -v
```

### Filtering

```bash
# Specific keywords (partial match against the config list)
python main.py --keywords devops cloud

# Specific regions
python main.py --regions morocco uk france

# Specific platforms
python main.py --sources remoteok arbeitnow

# Limit pagination depth
python main.py --max-pages 1

# Combine filters
python main.py --sources indeed --keywords devops --regions morocco --max-pages 2
```

### Available values

**`--keywords`** matches partially against the configured keyword list. Typing `devops` matches `"DevOps Engineer"`, `cloud` matches both `"Cloud Engineer"` and `"Cloud Architect"`, etc. If nothing matches, the input is used as-is.

Full keyword list: `DevOps Engineer`, `Cloud Engineer`, `MLOps Engineer`, `Platform Engineer`, `Site Reliability Engineer`, `Kubernetes Engineer`, `AI Infrastructure Engineer`, `Cloud Architect`.

**`--regions`**: `morocco`, `france`, `germany`, `netherlands`, `belgium`, `luxembourg`, `poland`, `switzerland`, `uk`.

**`--sources`**: `indeed`, `remoteok`, `arbeitnow`, `rekrute`.

**`--max-pages`**: integer, default `3`. Controls how many pages of results to fetch per keyword/region combination. API sources (remoteok) ignore this when they return everything in one call.

**`--output-dir`**: path, default `output/`.

### Quick test

Start with the API-based sources since they need no browser:

```bash
python main.py --sources remoteok arbeitnow --keywords devops --max-pages 2
```

Then test the browser-based scrapers individually:

```bash
python main.py --sources indeed --keywords devops --regions morocco --max-pages 1
python main.py --sources rekrute --keywords devops --max-pages 1
```

## Output

Results are saved to `output/jobs_YYYY-MM-DD_HHMMSS.json`. Each run creates a new file.

### JSON structure

```json
{
  "scraped_at": "2026-02-25T23:01:27.123456",
  "total_jobs": 83,
  "jobs": [
    {
      "title": "Senior DevOps Engineer",
      "company": "Acme Corp",
      "location": "Remote",
      "url": "https://remoteok.com/remote-jobs/...",
      "source": "remoteok",
      "date_posted": "2026-02-24T16:00:06+00:00",
      "description": "Job description snippet (max 500 chars)...",
      "keyword": "devops engineer",
      "region": "remote",
      "scraped_at": "2026-02-25T23:01:23.692294"
    }
  ]
}
```

### Job fields

| Field | Description |
|-------|-------------|
| `title` | Job title |
| `company` | Employer name |
| `location` | Location string from the listing |
| `url` | Direct link to the job posting |
| `source` | Platform it came from (`indeed`, `remoteok`, `arbeitnow`, `rekrute`) |
| `date_posted` | Posting date (format varies by source) |
| `description` | Snippet, truncated to 500 characters |
| `keyword` | The search keyword that matched this job |
| `region` | Normalized region name (`morocco`, `france`, `remote`, etc.) |
| `scraped_at` | ISO timestamp of when the job was scraped |

Duplicate jobs (same URL) are removed across all sources before saving.

## Project Structure

```
job-scraper/
├── main.py                # CLI entry point
├── requirements.txt       # scrapling[all], requests
├── scraper/
│   ├── __init__.py
│   ├── config.py          # Keywords, regions, delays, URL builders
│   ├── models.py          # Job dataclass
│   ├── base.py            # BaseScraper ABC (scrape, delay, dedup)
│   ├── remoteok.py        # RemoteOK API client
│   ├── arbeitnow.py       # Arbeitnow API client
│   ├── indeed.py          # Indeed HTML scraper
│   ├── rekrute.py         # Rekrute HTML scraper
│   └── storage.py         # JSON output + summary printing
└── output/                # Scraped results
```

## Extending the Project

### Add a new keyword

Edit `scraper/config.py` and append to the `KEYWORDS` list:

```python
KEYWORDS = [
    "DevOps Engineer",
    "Cloud Engineer",
    # ...
    "Data Engineer",  # new
]
```

### Add a new region (for Indeed)

Add an entry to the `REGIONS` dict in `scraper/config.py`:

```python
REGIONS = {
    # ...
    "spain": {"domain": "es.indeed.com", "location": ""},
}
```

### Add a new scraper

1. Create `scraper/mynewsite.py`:

```python
import logging
from datetime import datetime

from .base import BaseScraper
from .models import Job

logger = logging.getLogger(__name__)


class MyNewSiteScraper(BaseScraper):
    name = "mynewsite"

    def scrape(self, keywords: list[str], regions: list[str], max_pages: int) -> list[Job]:
        jobs = []
        now = datetime.now().isoformat()

        for keyword in keywords:
            # Fetch listings however the site requires.
            # For an API:
            #   resp = requests.get(f"https://api.example.com/jobs?q={keyword}")
            #   listings = resp.json()
            # For HTML scraping:
            #   from scrapling import Fetcher
            #   page = Fetcher().get(url)
            #   cards = page.css(".job-card")

            for item in listings:
                jobs.append(Job(
                    title=item["title"],
                    company=item["company"],
                    location=item["location"],
                    url=item["url"],
                    source="mynewsite",
                    date_posted=item.get("date", ""),
                    description=item.get("description", "")[:500],
                    keyword=keyword,
                    region="remote",
                    scraped_at=now,
                ))

            self.delay(2, 5)

        return self.dedup(jobs)
```

2. Register it in `main.py`:

```python
from scraper.mynewsite import MyNewSiteScraper

SCRAPERS = {
    # ...existing scrapers...
    "mynewsite": MyNewSiteScraper,
}
```

3. Optionally export it from `scraper/__init__.py`.

That's it. The CLI flags (`--sources mynewsite`) work automatically.

### Change rate limits

Edit the delay constants in `scraper/config.py`:

```python
INDEED_DELAY_MIN = 5   # seconds, minimum wait between requests
INDEED_DELAY_MAX = 10  # seconds, maximum wait between requests
```

### Change output format

Edit `scraper/storage.py`. The `save_jobs` function receives a `list[Job]` and writes the file. Swap `json.dump` for CSV, SQLite, or whatever you need. The `Job.to_dict()` method gives you a plain dict.

### Scraping tips

- **API sources** (RemoteOK, Arbeitnow) are fast and reliable. Start here.
- **Indeed** uses `StealthyFetcher` with headless Chromium. It's slower (5-10s delay between pages) but handles Cloudflare. If you get blocked, increase `INDEED_DELAY_MIN`/`INDEED_DELAY_MAX`.
- **Rekrute** uses the lighter `Fetcher` since the site has minimal protection.
- All scrapers match keywords against job titles, tags, and descriptions using case-insensitive substring matching. Individual words longer than 3 characters are also matched (so `"DevOps Engineer"` matches `devops`, `engineer`, and the full phrase).
- HTML selectors may break if a site redesigns. Check the scraper file and update the `css`/`css_first` selectors accordingly.

## Troubleshooting

**`scrapling install` fails** -- Make sure you're in the venv. It downloads Chromium and Firefox via Playwright/Camoufox. Needs ~500 MB disk and a network connection.

**Indeed returns no results** -- The CSS selectors may have changed. Run with `-v` and check the logs. Try fetching a single page manually to inspect the HTML:

```python
from scrapling import StealthyFetcher
f = StealthyFetcher()
r = f.fetch("https://ma.indeed.com/jobs?q=devops", headless=True)
print(r.status)
print(r.html[:2000])
```

**Rekrute returns no cards** -- Same approach: inspect the HTML and update selectors in `scraper/rekrute.py`.

**API source returns 403/429** -- You're being rate-limited. Increase delays or wait before retrying.
