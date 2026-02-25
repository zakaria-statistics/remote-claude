import json
import os
from datetime import datetime

from .models import Job


def save_jobs(jobs: list[Job], output_dir: str = "output") -> str:
    """Save jobs to a timestamped JSON file. Returns the file path."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    filepath = os.path.join(output_dir, f"jobs_{timestamp}.json")

    # Dedup by URL
    seen = set()
    unique = []
    for job in jobs:
        if job.url not in seen:
            seen.add(job.url)
            unique.append(job)

    data = {
        "scraped_at": datetime.now().isoformat(),
        "total_jobs": len(unique),
        "jobs": [job.to_dict() for job in unique],
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return filepath


def print_summary(jobs: list[Job]):
    """Print a summary of scraped jobs."""
    if not jobs:
        print("No jobs found.")
        return

    # By source
    sources: dict[str, int] = {}
    for job in jobs:
        sources[job.source] = sources.get(job.source, 0) + 1

    # By region
    regions: dict[str, int] = {}
    for job in jobs:
        regions[job.region] = regions.get(job.region, 0) + 1

    print(f"\n{'='*50}")
    print(f"Total jobs scraped: {len(jobs)}")
    print(f"\nBy source:")
    for src, count in sorted(sources.items()):
        print(f"  {src}: {count}")
    print(f"\nBy region:")
    for reg, count in sorted(regions.items()):
        print(f"  {reg}: {count}")
    print(f"{'='*50}\n")
