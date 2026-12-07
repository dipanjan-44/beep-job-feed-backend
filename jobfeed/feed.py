"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def normalize_city(city):
    cleaned = " ".join(str(city or "").strip().split())

    if not cleaned:
        return ""

    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    text = str(experience or "").casefold()

    if "fresher" in text or "intern" in text:
        return 0

    numbers = re.findall(r"\d+", text)

    return min((int(number) for number in numbers), default=None)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    years = min_years(job.get("experience", ""))

    return years is not None and years <= 1


def _canonical_url(url):

    if not url:
        return ""

    parts = urlsplit(str(url).strip())

    tracking_names = {
        "fbclid",
        "gclid",
        "ref",
        "source",
    }

    query = [
        (key, value)
        for key, value in parse_qsl(
            parts.query, keep_blank_values=True
        )
        if not key.casefold().startswith("utm_")
        and key.casefold() not in tracking_names
    ]

    query.sort()

    return urlunsplit((
        parts.scheme.casefold(),
        parts.netloc.casefold(),
        parts.path.rstrip("/"),
        urlencode(query),
        "",
    ))


def _text_key(value):
    return " ".join(str(value or "").split()).casefold()


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen_details = set()
    seen_urls = set()
    output = []

    for job in jobs:

        details_key = (
            _text_key(job.get("company")),
            _text_key(job.get("title")),
            _text_key(normalize_city(job.get("city", ""))),
        )

        url_key = _canonical_url(job.get("url"))

        if details_key in seen_details:
            continue

        if url_key and url_key in seen_urls:
            continue

        seen_details.add(details_key)

        if url_key:
            seen_urls.add(url_key)

        output.append(job)

    return output


def fresher_feed(jobs):

    return [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):

    if fresher_only:
        results = fresher_feed(jobs)

    else:
        results = [
            dict(job, city=normalize_city(job.get("city", "")))
            for job in dedupe(jobs)
        ]

    # Filter by city
    if city:

        wanted_city = normalize_city(city).casefold()

        results = [
            job for job in results
            if job["city"].casefold() == wanted_city
        ]

    # Filter by job title
    if role_contains and str(role_contains).strip():

        query = str(role_contains).strip().casefold()

        results = [
            job for job in results
            if query in str(job.get("title", "")).casefold()
        ]

    # Newest jobs first
    return sorted(
        results,
        key=lambda job: str(job.get("posted_on", "")),
        reverse=True,
    )