# Brand Name Research Report Template & Screening Snippets

Use this template for Phase 6 deliverables and these commands for Phase 2–4 verification.

## Candidate Generation Seed (Phase 2)

Seed fresh, AI-cliché-filtered coined roots before curating per territory:

```bash
./scripts/generate-candidates.py --profile clean --limit 80
./scripts/generate-candidates.py --roots "ver,sol,mar,kor,tal,ren" --suffixes "a,is,o,en,va,lo,ra" --limit 80
```

## Two-Mode Domain Screening (Phase 3 & Phase 4)

```bash
# Phase 3 (Mode 1 — fast parallel RDAP across 1-2 primary TLDs; avoids WHOIS rate limits)
./scripts/check-domains.sh --bulk "com app" kova velis taro
printf "kova\nvelis\ntaro\n" | ./scripts/check-domains.sh --bulk-stdin "com app"

# Phase 4 (Mode 2 — full 14-TLD deep sweep with RDAP + WHOIS registrar/expiry metadata)
./scripts/check-domains.sh kova
```

## App Store, Package & Reliable Handle Verification (Phase 4)

Run the API checker first (queries Apple iTunes Search API, GitHub API, npm, and PyPI):

```bash
./scripts/check-ecosystem.py <candidate> --country us
# For non-developer consumer brands:
./scripts/check-ecosystem.py <candidate> --country ca --skip-packages
```

For login-walled or bot-blocked platforms where raw `curl` HTTP status codes are unreliable (HTTP `200`/`403`/`429` regardless of handle existence), verify via web search or browser instead:
- Google Play Store: `site:play.google.com/store/apps "<name>"`
- X / Twitter: `site:x.com/<name>`
- Instagram: `site:instagram.com/<name>`
- LinkedIn: `site:linkedin.com/company/<name>`
- Reddit: `site:reddit.com/user/<name>` or `site:reddit.com/r/<name>`

---

## Final Report Template (Phase 6)

```markdown
# Brand Name Research Report
## Date: [YYYY-MM-DD]
## Brief: [1-sentence summary]
## Target Nice Classes: [e.g., Class 9, Class 42]

---

## Finalist #1: [NAME]
**Pronunciation:** [phonetic guide / IPA]
**Wordmark / Concatenation Check:** `name` / `Name` / `nameapp.com` / `getname.com` — [PASS / FLAG]
**INTA Tier:** [Fanciful / Arbitrary / Suggestive]
**Etymology:** [exact roots, morphemes, or construction]
**Weighted Score:** [X.XX] / 10

### Domain Availability (Mode 2 — RDAP + WHOIS)
| TLD | Status | Verified Method | Notes (Registrar / Expiry) |
|-----|--------|-----------------|----------------------------|
| .com | LIKELY AVAILABLE / REGISTERED / ACTIVE / UNKNOWN | RDAP + WHOIS | |
| .app | | | |
| .io | | | |
| .co | | | |
| .ca | | | |

### App Store, Package & Social Ecosystem
| Channel | Target | Status | Notes |
|---------|--------|--------|-------|
| Apple App Store | "<name>" | CLEAR / PARTIAL / CONFLICT | |
| Google Play Store | "<name>" | CLEAR / PARTIAL / CONFLICT | |
| GitHub | @name | AVAILABLE / TAKEN | |
| npm / PyPI | name | AVAILABLE / TAKEN / N/A | |
| X / Instagram / LinkedIn | @name | Web-verified / Manual check needed | |
| Reddit | u/name | AVAILABLE / TAKEN / UNKNOWN | |

### Company & Phonetic Conflicts
- **Severity:** NONE / LOW / MEDIUM / HIGH / BLOCKING
- [Brutally honest findings from web search]

### Trademark Pre-Screen (Tier 1 + Tier 2 — Not Legal Advice)
- **USPTO Trademark Search (US):** [live/dead exact + phonetic matches in target Nice classes]
- **WIPO Global Brand DB:** [findings]
- **CIPO (Canada) / EUIPO TMview (EU):** [findings]

### Linguistic & Pharma Screening
| Language | Similar Word / Sound-Alike | Meaning | Risk Level |
|----------|----------------------------|---------|------------|
| English | | | |
| French | | | |
| Spanish | | | |
| German | | | |
| Japanese | | | |
| Hindi | | | |

### Red Flags
- [List every material risk prominently — never bury concerns in footnotes]

### Scorecard
| Criteria | Weight | Score (1–10) | Weighted | Notes |
|----------|--------|--------------|----------|-------|
| Memorability | 20% | | | |
| Pronounceability | 15% | | | |
| Domain & ecosystem availability | 15% | | | |
| Trademark clearance | 15% | | | |
| Spellability & eye-test | 10% | | | |
| Emotional resonance | 10% | | | |
| Differentiation | 10% | | | |
| Scalability | 5% | | | |
| **Total** | **100%** | | **[X.XX]** | |

---
[Repeat for Finalists #2–#5]

## Final Recommendation
- **Top Pick & Reasoning:** [honest pick, no sugar-coating]
- **Runner-Up:** [fallback option and tradeoff]
- **Next Steps:** [confirm domain checkout at registrar, verify App Store Connect bundle/name reservation, engage trademark counsel for formal clearance filing, secure social handles]
```
