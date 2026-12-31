#!/usr/bin/env python3
"""Brand Namer — Systematic CV/CVC & Morpheme Candidate Generator with AI-Cliche Filter.

Generates fresh coined candidates with explicit etymology so naming sessions avoid
LLM slop drift (-ify, -ly, -io, -aura, -nova, -nexus, -pulse, -flow) past ~40 names.
"""

from __future__ import annotations

import argparse
import itertools
import re
import sys

# Overused AI/startup naming cliches to reject automatically.
CLICHE_SUBSTRINGS = (
    "aura",
    "nova",
    "lumina",
    "nexus",
    "vortex",
    "pulse",
    "sync",
    "craft",
    "verse",
    "forge",
    "pilot",
    "mind",
    "spark",
    "flow",
    "hub",
    "zen",
    "gpt",
    "bot",
)
CLICHE_SUFFIXES = ("ify", "ly", "io", "ai", "ix", "iq", "oo", "zy")

PROFILES: dict[str, tuple[list[str], list[str]]] = {
    "trust": (
        ["al", "an", "el", "en", "la", "le", "lo", "ma", "me", "mo", "na", "no", "ol", "or", "sa", "so", "va", "ve"],
        ["ra", "lo", "na", "va", "la", "ro", "ma", "da", "sa", "no", "len", "mar", "ven", "cor", "sol"],
    ),
    "speed": (
        ["ka", "ke", "ki", "pa", "pe", "pi", "ta", "te", "ti", "vi", "ze", "zi", "fe", "fi", "ri", "si"],
        ["ra", "ka", "ta", "va", "za", "ri", "ti", "ko", "to", "vo", "ren", "tek", "vex", "kin", "set"],
    ),
    "bold": (
        ["ba", "bo", "br", "da", "do", "dr", "ga", "go", "gr", "ka", "ko", "kr", "ma", "mo", "ta", "to"],
        ["ra", "ro", "da", "do", "ga", "go", "ka", "ko", "ba", "bo", "rak", "dor", "gar", "ton", "var"],
    ),
    "clean": (
        ["ca", "co", "ha", "he", "la", "li", "lu", "mi", "ne", "ni", "pa", "po", "ra", "re", "se", "si"],
        ["la", "lo", "na", "ne", "ra", "re", "sa", "se", "ta", "va", "vi", "lin", "ren", "sel", "ver"],
    ),
}

BAD_CLUSTER_RE = re.compile(r"(.)\1\1|[bcdfghjklmnpqrstvwxz]{4}|[aeiou]{3}|[qxz][bcdfghjklmnpqrstvwxz]")


def is_clean_candidate(word: str, min_len: int, max_len: int) -> bool:
    w = word.lower()
    if not (min_len <= len(w) <= max_len):
        return False
    if not w.isalpha():
        return False
    if any(c in w for c in CLICHE_SUBSTRINGS):
        return False
    if any(w.endswith(s) for s in CLICHE_SUFFIXES):
        return False
    if BAD_CLUSTER_RE.search(w):
        return False
    if not re.search(r"[aeiouy]", w):
        return False
    return True


def blend(root: str, suffix: str) -> str:
    r = root.strip().lower()
    s = suffix.strip().lower()
    if r and s and r[-1] == s[0]:
        return r + s[1:]
    return r + s


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate non-cliche coined brand candidates with etymology.")
    parser.add_argument("--profile", choices=sorted(PROFILES.keys()), default="clean", help="Phonetic profile")
    parser.add_argument("--roots", default="", help="Comma-separated custom root morphemes (overrides profile prefixes)")
    parser.add_argument("--suffixes", default="", help="Comma-separated custom suffixes (overrides profile suffixes)")
    parser.add_argument("--min-len", type=int, default=4)
    parser.add_argument("--max-len", type=int, default=9)
    parser.add_argument("--limit", type=int, default=60)
    args = parser.parse_args()

    default_roots, default_suffixes = PROFILES[args.profile]
    roots = [x.strip() for x in args.roots.split(",") if x.strip()] or default_roots
    suffixes = [x.strip() for x in args.suffixes.split(",") if x.strip()] or default_suffixes

    seen: set[str] = set()
    rows: list[tuple[str, str]] = []
    # Iterate suffixes outer so --limit yields balanced diversity across all roots.
    for s, r in itertools.product(suffixes, roots):
        if r.lower() == s.lower():
            continue
        cand = blend(r, s)
        if cand in seen:
            continue
        if is_clean_candidate(cand, args.min_len, args.max_len):
            seen.add(cand)
            rows.append((cand.capitalize(), f"{r} + -{s}"))
            if len(rows) >= args.limit:
                break

    print(f"# Generated {len(rows)} coined candidates (profile={args.profile}, cliche-filtered)")
    for name, etym in rows:
        print(f"{name}\t{etym}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
