#!/usr/bin/env python3
"""Discover potential job vacancies from public Google News RSS feeds."""

import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path


FEEDS = {
    "Pakistan": [
        '"jobs" "apply online" Pakistan',
        '"vacancies" "recruitment" Pakistan',
    ],
    "UAE": [
        '"job vacancies" "apply" UAE',
        '"now hiring" Dubai',
    ],
    "Saudi Arabia": [
        '"job vacancies" Saudi Arabia',
        '"recruitment" "apply" Saudi Arabia',
    ],
    "Qatar": [
        '"job vacancies" Qatar',
        '"now hiring" Qatar',
    ],
    "Europe": [
        '"job vacancies" "apply" Europe',
        '"recruitment" "applications open" Europe',
    ],
    "United Kingdom": [
        '"job vacancies" "apply online" UK',
        '"now hiring" United Kingdom',
    ],
}


# Terms suggesting a genuine recruitment announcement.
JOB_TERMS = re.compile(
    r"\b("
    r"vacanc(?:y|ies)|"
    r"jobs? openings?|"
    r"job opportunities|"
    r"now hiring|"
    r"we are hiring|"
    r"recruitment drive|"
    r"recruitment notification|"
    r"applications? (?:are )?(?:open|invited)|"
    r"apply online|"
    r"walk.in interview|"
    r"positions? available|"
    r"career opportunities|"
    r"job advertisement|"
    r"hiring for"
    r")\b",
    re.IGNORECASE,
)


# Exclude obvious news, advice and policy articles.
EXCLUDE_TERMS = re.compile(
    r"\b("
    r"visa policy|"
    r"visa rules?|"
    r"immigration changes?|"
    r"immigration policy|"
    r"immigration rules?|"
    r"digital nomad|"
    r"visa restrictions?|"
    r"work permit changes?|"
    r"career advice|"
    r"career tips|"
    r"how to get a job|"
    r"how to find a job|"
    r"job market trends?|"
    r"unemployment rate|"
    r"salary trends?|"
    r"economic outlook|"
    r"labour market report|"
    r"labor market report|"
    r"layoffs?|"
    r"job cuts|"
    r"hiring freeze|"
    r"recruitment scam"
    r")\b",
    re.IGNORECASE,
)


def clean(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def is_relevant_job(title, description):
    """Conservatively identify potential vacancy announcements."""

    # Require a recruitment signal in the headline itself.
    if not JOB_TERMS.search(title):
        return False

    combined = title + " " + description

    if EXCLUDE_TERMS.search(combined):
        return False

    return True


def fetch_feed(query):
    params = urllib.parse.urlencode({
        "q": query + " when:7d",
        "hl": "en",
        "gl": "US",
        "ceid": "US:en",
    })

    url = "https://news.google.com/rss/search?" + params

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 JobOrbit/1.0"
        },
    )

    with urllib.request.urlopen(request, timeout=25) as response:
        data = response.read()

    return ET.fromstring(data)


def main():
    jobs = []
    seen = set()
    successful_feeds = 0

    for country, searches in FEEDS.items():

        for search in searches:

            try:
                root = fetch_feed(search)
                successful_feeds += 1

            except Exception as exc:
                print(f"Feed failed for {country}: {exc}")
                continue

            for item in root.findall(".//item"):

                title = clean(item.findtext("title"))
                link = (item.findtext("link") or "").strip()
                description = clean(
                    item.findtext("description")
                )[:420]

                if not title or not link:
                    continue

                if not is_relevant_job(title, description):
                    continue

                # Deduplicate by normalized headline.
                normalized_title = re.sub(
                    r"[^a-z0-9]+",
                    "",
                    title.lower(),
                )

                if normalized_title in seen:
                    continue

                seen.add(normalized_title)

                publisher = ""
                source = item.find("source")

                if source is not None:
                    publisher = clean(source.text)

                published = item.findtext("pubDate") or ""

                try:
                    published = (
                        parsedate_to_datetime(published)
                        .astimezone(timezone.utc)
                        .strftime("%Y-%m-%d")
                    )
                except Exception:
                    pass

                sector = (
                    "Government"
                    if re.search(
                        r"\b(government|civil service|"
                        r"public sector|ministry|municipal)\b",
                        title + " " + description,
                        re.IGNORECASE,
                    )
                    else "Private"
                )

                jobs.append({
                    "title": title[:180],
                    "employer": (
                        publisher
                        or "Publisher shown in original article"
                    ),
                    "country": country,
                    "sector": sector,
                    "published": published,
                    "url": link,
                    "desc": (
                        description
                        or "Review the original source for details."
                    ),
                    "source": "Google News RSS discovery feed",
                })

            time.sleep(0.4)

    # Avoid overwriting existing data if every feed failed.
    if successful_feeds == 0:
        raise RuntimeError(
            "All feeds failed. Existing jobs.json preserved."
        )

    output = {
        "updated_utc": datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M"),
        "jobs": jobs,
    }

    Path("jobs.json").write_text(
        json.dumps(
            output,
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"Successfully collected {len(jobs)} "
        "potential job listings."
    )


if __name__ == "__main__":
    main()
