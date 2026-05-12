import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://remoteok.com/remote-dev-jobs"
API_URL = "https://remoteok.com/api"
DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def safe_text(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


def parse_html_jobs(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    rows = soup.select("tr.job")
    jobs: List[Dict[str, Any]] = []

    for row in rows:
        if "placeholder" in row.get("class", []):
            continue

        company = safe_text(row.select_one(".company") and row.select_one(".company").get_text())
        position = safe_text(row.select_one("h2") and row.select_one("h2").get_text())
        location = safe_text(row.select_one(".location") and row.select_one(".location").get_text())

        tags = [safe_text(tag.get_text()) for tag in row.select(".tag")]
        skills = [tag for tag in tags if tag]

        link_tag = row.select_one("a.preventLink")
        url = safe_text(link_tag["href"]) if link_tag and link_tag.has_attr("href") else None
        if url and url.startswith("/"):
            url = f"https://remoteok.com{url}"

        job = {
            "company": company,
            "position": position,
            "location": location,
            "skills": skills or None,
            "apply_url": url,
            "url": url,
            "scraped_at": datetime.utcnow().isoformat() + "Z",
        }

        if any([company, position, location, skills, url]):
            jobs.append(job)

    return jobs


def parse_api_jobs(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    jobs: List[Dict[str, Any]] = []
    items = data[1:] if data and isinstance(data[0], dict) and "last_updated" in data[0] else data

    for item in items:
        company = safe_text(item.get("company"))
        position = safe_text(item.get("position"))
        location = safe_text(item.get("location"))

        tags = item.get("tags") or []
        skills = [safe_text(tag) for tag in tags if safe_text(tag)]

        url = safe_text(item.get("url")) or safe_text(item.get("apply_url"))
        apply_url = safe_text(item.get("apply_url")) or url

        job = {
            "company": company,
            "position": position,
            "location": location,
            "skills": skills or None,
            "apply_url": apply_url,
            "url": url,
            "scraped_at": datetime.utcnow().isoformat() + "Z",
        }
        jobs.append(job)

    return jobs


def fetch_jobs() -> List[Dict[str, Any]]:
    try:
        response = requests.get(BASE_URL, headers=HEADERS, timeout=15)
        response.raise_for_status()

        jobs = parse_html_jobs(response.text)
        if jobs:
            print(f"Scraped {len(jobs)} jobs from HTML page.")
            return jobs

        print("No jobs found in HTML; falling back to RemoteOK API.")
    except Exception as error:
        print("HTML request failed:", error)

    try:
        response = requests.get(API_URL, headers=HEADERS, timeout=15)
        response.raise_for_status()

        jobs = parse_api_jobs(response.json())
        print(f"Scraped {len(jobs)} jobs from API.")
        return jobs
    except Exception as error:
        print("API request failed:", error)

    return []


def save_jobs(jobs: List[Dict[str, Any]]) -> None:
    filename = DATA_DIR / f"jobs_{int(time.time())}.json"
    with filename.open("w", encoding="utf-8") as file:
        json.dump(jobs, file, indent=2, ensure_ascii=False)
    print(f"Saved {len(jobs)} jobs to {filename}")


if __name__ == "__main__":
    jobs = fetch_jobs()
    save_jobs(jobs)
    print(f"Total jobs scraped: {len(jobs)}")
