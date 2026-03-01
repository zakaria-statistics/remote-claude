# Job Scraper

A multi-platform CLI tool that aggregates DevOps, Cloud, and MLOps job listings from multiple sources with smart keyword matching, deduplication, and flexible filtering.

## Supported Platforms

| Platform | Method | Scope |
|----------|--------|-------|
| [Indeed](https://indeed.com) | HTML scraping (headless browser) | 9 country domains (MA, FR, DE, NL, BE, LU, PL, CH, UK) |
| [RemoteOK](https://remoteok.com) | JSON API | Global remote jobs |
| [Arbeitnow](https://arbeitnow.com) | JSON API | EU/remote tech jobs |
| [Rekrute](https://rekrute.com) | HTML scraping | Morocco |

## Setup

```bash
cd job-scraper
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
scrapling install
```

> `scrapling install` downloads the browser binaries needed for HTML scraping (Indeed, Rekrute).

## Usage

```bash
# Scrape all platforms with all keywords and regions
python main.py

# Target specific sources
python main.py --sources indeed remoteok

# Filter by keywords and regions
python main.py --keywords devops cloud --regions morocco france

# Quick test run
python main.py --sources remoteok arbeitnow --max-pages 1

# Verbose logging
python main.py --sources indeed --regions morocco --max-pages 1 -v
```

### CLI Options

| Flag | Description | Default |
|------|-------------|---------|
| `--keywords` | Filter keywords (partial match) | All configured keywords |
| `--regions` | Target regions | All configured regions |
| `--sources` | Platforms to scrape | All platforms |
| `--max-pages` | Pagination depth | 3 |
| `--output-dir` | Output directory | `output` |
| `-v, --verbose` | Enable debug logging | Off |

## Keywords

Configured in `scraper/config.py`:

- DevOps Engineer
- Cloud Engineer
- MLOps Engineer
- Platform Engineer
- Site Reliability Engineer
- Kubernetes Engineer
- AI Infrastructure Engineer
- Cloud Architect

## Output

Results are saved as timestamped JSON files in the `output/` directory:

```json
{
  "scraped_at": "2026-02-26T00:13:52.961698",
  "total_jobs": 26,
  "jobs": [
    {
      "title": "DEVOPS ENGINEER",
      "company": "Ribatis",
      "location": "Casablanca",
      "url": "https://ma.indeed.com/rc/clk?jk=...",
      "source": "indeed",
      "date_posted": "2026-02-24T16:00:06+00:00",
      "description": "Job description snippet...",
      "keyword": "DevOps Engineer",
      "region": "morocco",
      "scraped_at": "2026-02-26T00:13:44.371380"
    }
  ]
}
```

## Project Structure

```
job-scraper/
├── main.py              # CLI entry point
├── requirements.txt     # Dependencies
├── guide.md             # Detailed development guide
├── output/              # Scraped job results (JSON)
└── scraper/
    ├── __init__.py      # Package exports
    ├── models.py        # Job dataclass
    ├── config.py        # Keywords, regions, rate limits
    ├── base.py          # BaseScraper abstract class
    ├── storage.py       # JSON output & summary printing
    ├── indeed.py        # Indeed scraper
    ├── remoteok.py      # RemoteOK API client
    ├── arbeitnow.py     # Arbeitnow API client
    └── rekrute.py       # Rekrute scraper
```

## Extending

### Add a new scraper

1. Create a new file in `scraper/` that subclasses `BaseScraper`
2. Implement the `scrape(keywords, regions, max_pages)` method
3. Register it in `main.py`

See `guide.md` for detailed instructions including a scraper template, adding new keywords/regions, and troubleshooting.

## Dependencies

- [scrapling](https://github.com/D4Vinci/Scrapling) — web scraping with browser automation
- [requests](https://docs.python-requests.org/) — HTTP client for API-based scrapers
