#!/usr/bin/env python3
"""Brand Namer — App Store, Package Registry, and GitHub Handle Checker.

Uses reliable unauthenticated JSON APIs only (Apple iTunes Search, GitHub, npm, PyPI)
and prints direct search queries for platforms whose raw HTTP status codes are unreliable
or bot-blocked (Google Play, X/Twitter, Instagram, LinkedIn, Reddit).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

LABEL_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9-]{0,62}$")
USER_AGENT = "brand-namer-ecosystem-check/2.2 (+https://github.com)"


def fetch_json(url: str, timeout: float = 7.0) -> tuple[int, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw) if raw.strip() else None
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        parsed = None
        try:
            parsed = json.loads(body) if body.strip() else None
        except Exception:
            parsed = None
        return exc.code, parsed
    except Exception as exc:
        return 0, {"error": str(exc)}


def check_apple_app_store(name: str, country: str = "us") -> tuple[str, str]:
    q = urllib.parse.quote(name)
    url = f"https://itunes.apple.com/search?term={q}&country={country}&entity=software&limit=8"
    code, data = fetch_json(url)
    if code != 200 or not isinstance(data, dict):
        return "Apple App Store", f"UNKNOWN (HTTP {code})"
    results = data.get("results", [])
    if not results:
        return "Apple App Store", "CLEAR (0 software matches)"
    target = name.lower()
    exact = []
    near = []
    for item in results:
        track = str(item.get("trackName", ""))
        seller = str(item.get("sellerName", ""))
        first_token = re.split(r"[\s:\-–—]+", track.strip().lower())[0] if track.strip() else ""
        if track.strip().lower() == target or first_token == target:
            exact.append(f"{track} ({seller})")
        elif target in track.lower():
            near.append(f"{track} ({seller})")
    if exact:
        return "Apple App Store", f"CONFLICT — exact/lead match: {', '.join(exact[:3])}"
    if near:
        return "Apple App Store", f"PARTIAL — contains term: {', '.join(near[:3])}"
    return "Apple App Store", f"LOW ({len(results)} loosely related results; no exact title match)"


def check_github(name: str) -> tuple[str, str]:
    code, data = fetch_json(f"https://api.github.com/users/{urllib.parse.quote(name)}")
    if code == 404:
        return "GitHub (@handle/org)", "AVAILABLE (404)"
    if code == 200 and isinstance(data, dict):
        kind = data.get("type", "Account")
        repos = data.get("public_repos", 0)
        return "GitHub (@handle/org)", f"TAKEN ({kind}, public_repos={repos})"
    return "GitHub (@handle/org)", f"UNKNOWN (HTTP {code}; rate-limited or unreachable)"


def check_npm(name: str) -> tuple[str, str]:
    pkg = name.lower()
    code, data = fetch_json(f"https://registry.npmjs.org/{urllib.parse.quote(pkg)}")
    if code == 404:
        return "npm package", "AVAILABLE (404)"
    if code == 200 and isinstance(data, dict):
        latest = data.get("dist-tags", {}).get("latest", "?")
        return "npm package", f"TAKEN (latest={latest})"
    return "npm package", f"UNKNOWN (HTTP {code})"


def check_pypi(name: str) -> tuple[str, str]:
    pkg = name.lower()
    code, data = fetch_json(f"https://pypi.org/pypi/{urllib.parse.quote(pkg)}/json")
    if code == 404:
        return "PyPI package", "AVAILABLE (404)"
    if code == 200 and isinstance(data, dict):
        ver = data.get("info", {}).get("version", "?")
        return "PyPI package", f"TAKEN (version={ver})"
    return "PyPI package", f"UNKNOWN (HTTP {code})"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check App Store, package registries, and GitHub handles.")
    parser.add_argument("name", help="Candidate brand/app name (alphanumeric and hyphens)")
    parser.add_argument("--country", default="us", help="Apple App Store 2-letter storefront code (default: us)")
    parser.add_argument("--skip-packages", action="store_true", help="Skip npm and PyPI checks (non-dev consumer brand)")
    args = parser.parse_args()

    if not LABEL_RE.match(args.name):
        print(f"Error: invalid candidate name '{args.name}' (use alphanumeric and hyphens only).", file=sys.stderr)
        return 1

    checks = [
        lambda: check_apple_app_store(args.name, args.country),
        lambda: check_github(args.name),
    ]
    if not args.skip_packages:
        checks.extend([
            lambda: check_npm(args.name),
            lambda: check_pypi(args.name),
        ])

    print(f"=== Ecosystem & Handle Report: {args.name} ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(checks)) as pool:
        results = list(pool.map(lambda fn: fn(), checks))

    for label, status in results:
        print(f"{label:<24} {status}")

    slug = urllib.parse.quote(args.name.lower())
    print("\nManual / Web-Search Verification (avoid raw curl HTTP status checks):")
    print(f"  Google Play:  site:play.google.com/store/apps \"{args.name}\"")
    print(f"  X / Twitter:  site:x.com/{slug}  (or open https://x.com/{slug})")
    print(f"  Instagram:    site:instagram.com/{slug}  (or open https://www.instagram.com/{slug}/)")
    print(f"  LinkedIn:     site:linkedin.com/company/{slug}")
    print(f"  Reddit:       site:reddit.com/user/{slug}  (or site:reddit.com/r/{slug})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
