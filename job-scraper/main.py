#!/usr/bin/env python3
"""Job scraper CLI - scrape DevOps/Cloud/MLOps jobs from multiple platforms."""

import argparse
import logging
import sys

from scraper.config import KEYWORDS, REGIONS
from scraper.storage import print_summary, save_jobs
from scraper.indeed import IndeedScraper
from scraper.remoteok import RemoteOKScraper
from scraper.arbeitnow import ArbeitnowScraper
from scraper.rekrute import RekruteScraper
from scraper.models import Job

SCRAPERS = {
    "indeed": IndeedScraper,
    "remoteok": RemoteOKScraper,
    "arbeitnow": ArbeitnowScraper,
    "rekrute": RekruteScraper,
}


def match_keywords(user_input: list[str]) -> list[str]:
    """Match user keyword shortcuts to full KEYWORDS list."""
    if not user_input:
        return KEYWORDS
    matched = []
    for term in user_input:
        term_lower = term.lower()
        for kw in KEYWORDS:
            if term_lower in kw.lower() and kw not in matched:
                matched.append(kw)
    if not matched:
        # If no match, use input as-is
        return user_input
    return matched


def main():
    parser = argparse.ArgumentParser(description="Scrape job listings from multiple platforms")
    parser.add_argument(
        "--keywords", nargs="+", default=None,
        help="Keywords to search (partial match against config list, e.g. 'devops cloud')",
    )
    parser.add_argument(
        "--regions", nargs="+", default=None,
        help=f"Target regions: {', '.join(REGIONS.keys())}",
    )
    parser.add_argument(
        "--sources", nargs="+", default=None,
        help=f"Platforms to scrape: {', '.join(SCRAPERS.keys())}",
    )
    parser.add_argument(
        "--max-pages", type=int, default=3,
        help="Max pages to scrape per keyword/region (default: 3)",
    )
    parser.add_argument(
        "--output-dir", default="output",
        help="Output directory (default: output)",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Enable verbose logging",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    keywords = match_keywords(args.keywords)
    regions = args.regions or []
    sources = [s.lower() for s in args.sources] if args.sources else list(SCRAPERS.keys())

    # Validate sources
    for s in sources:
        if s not in SCRAPERS:
            print(f"Error: unknown source '{s}'. Choose from: {', '.join(SCRAPERS.keys())}")
            sys.exit(1)

    # Validate regions
    for r in regions:
        if r.lower() not in REGIONS:
            print(f"Warning: unknown region '{r}'. Known: {', '.join(REGIONS.keys())}")

    print(f"Keywords: {keywords}")
    print(f"Regions: {regions or 'all'}")
    print(f"Sources: {sources}")
    print(f"Max pages: {args.max_pages}")
    print()

    all_jobs: list[Job] = []

    for source_name in sources:
        scraper = SCRAPERS[source_name]()
        print(f"Scraping {source_name}...")
        try:
            jobs = scraper.scrape(keywords, regions, args.max_pages)
            all_jobs.extend(jobs)
            print(f"  -> {len(jobs)} jobs from {source_name}")
        except Exception as e:
            logging.error(f"Failed to scrape {source_name}: {e}")
            print(f"  -> Error scraping {source_name}: {e}")

    # Dedup across sources
    seen = set()
    unique_jobs = []
    for job in all_jobs:
        if job.url not in seen:
            seen.add(job.url)
            unique_jobs.append(job)

    if unique_jobs:
        filepath = save_jobs(unique_jobs, args.output_dir)
        print(f"\nSaved {len(unique_jobs)} jobs to {filepath}")
    else:
        print("\nNo jobs found.")

    print_summary(unique_jobs)


if __name__ == "__main__":
    main()
