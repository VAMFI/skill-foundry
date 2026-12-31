---
name: brand-namer
description: >-
  Guides professional brand, app, product, company, and domain naming research
  using INTA mark-strength classification, Nice trademark classes, cliche-filtered
  candidate generation, two-mode ICANN RDAP/WHOIS domain verification, Apple App
  Store and package ecosystem screening, two-tier USPTO/WIPO/CIPO trademark
  checks, multilingual safety, reliable social handle verification, weighted
  scoring, and structured finalist reports. Use when naming a company, app,
  product, feature, or rebrand. Do not use for formal legal trademark filings,
  marketing taglines, or product positioning (use gtm-positioning-brief).
license: MIT
metadata:
  author: RGCsAGupta
  version: "2.2.0"
  tags: [branding, naming, app-naming, domains, rdap, whois, trademarks, app-store, strategy]
---

# Brand Namer — Professional Brand & App Naming SOP

Produce distinctive, pronounceable, linguistically safe, and domain/ecosystem/trademark-screened name finalists—never unscreened brainstorm lists, AI-cliché slop, or "no DNS = available" guesses.

Read [references/naming-methodology.md](./references/naming-methodology.md) for INTA classifications, Lexicon's Diamond Framework, phonosemantics, Nice classes, and the AI-cliché banlist; use [references/report-template.md](./references/report-template.md) for the finalist report layout; cite [references/sources.md](./references/sources.md) for official registries.

## 6-Phase Workflow

### Phase 1 — Strategic Foundation & Territories
1. **Extract brief & constraints:** Product/app function, target buyer, desired feel, syllable/length targets, required TLDs (`.com` vs. `.app`/`.io`/`.co`/`.ca`), target markets/languages, avoid list, distribution channels (App Store / Play Store / npm / PyPI / web), and relevant **Nice Classification** classes (e.g., Class 9 apps/software/hardware, Class 35 commerce/ads, Class 36 fintech, Class 42 SaaS, Class 43 food/hospitality). Ask clarifying questions before generating if incomplete, and summarize back in 3–4 bullets.
2. **Map competitive naming whitespace:** Research 10–20 competitors, classify each on the **INTA Mark Strength Spectrum** (`Generic -> Descriptive -> Suggestive -> Arbitrary -> Fanciful/Coined`), and list overused tropes to avoid.
3. **Define 3–5 conceptual territories:** Frame suggestive, abstract/fanciful, metaphorical, arbitrary, portmanteau, or foreign-word territories (reject generic, descriptive, and cold acronym concepts) and get user alignment before generation.

### Phase 2 — High-Volume Generation & Etymology (Anti-Cliché)
Generate **200+ candidates** (40–60 per territory, **one territory per batch** to prevent LLM drift; scale toward **1,000+** in crowded `.com` markets).
- **Apply the AI-Cliché Banlist:** Reject overused suffixes/roots (`-ify`, `-ly`, `-io`, `-ai`, `-ix`, `-hub`, `-flow`, `-aura`, `-nova`, `-lumina`, `-nexus`, `-vortex`, `-pulse`, `-sync`, `-craft`, `-verse`, `-forge`, `-zen`, `-spark`, `-pilot`, `-mind`) unless explicitly requested.
- **Combine 6 techniques:** Morpheme mining, sound symbolism, CV/CVC matrices, cross-language roots (5+ families), surgical blends, and phonetic respellings. Seed fresh coined lists with:
  ```bash
  ./scripts/generate-candidates.py --profile clean --roots "ver,sol,mar,kor" --limit 80
  ```
- Record exact etymology/construction for every surviving candidate ("made-up word" is not sufficient).

### Phase 3 — Fast Hygiene & Bulk RDAP Domain Screening
Filter cheaply before deep screening:
1. **Pronunciation & Phone-Spelling Gate:** Single obvious pronunciation, 1–3 syllables (`<= 12` chars), passes phone spelling without C-vs-K ambiguity.
2. **Wordmark & Concatenation Eye-Test:** Inspect in `lowercase`, `TitleCase`, and concatenated domains (`<name>app.com`, `get<name>.com`, `<name>hq.com`) for accidental word merges or awkward letter clusters (`rn` vs `m`, `cl` vs `d`).
3. **INTA Gate:** Reject Generic and Descriptive names; keep **Suggestive, Arbitrary, or Fanciful/Coined**.
4. **Mode 1 — Fast Parallel Bulk Domain Screen:** Check only the 1–2 primary TLDs across candidates using parallel DNS + ICANN RDAP (avoids WHOIS rate limits):
   ```bash
   ./scripts/check-domains.sh --bulk "com app" <cand1> <cand2> ...
   ```
   **Never equate "no DNS" with availability.** Keep only `LIKELY AVAILABLE` (RDAP `404`) or explicitly flagged `UNKNOWN` candidates for Phase 4.

### Phase 4 — Deep Screening (Finalists Only)
Run all six checks on the top 10–15 survivors, narrowing to 3–5 finalists:
1. **Mode 2 — Full 14-TLD WHOIS + RDAP Audit:** Sweep `.com .io .co .ca .net .org .ai .app .dev .tech .cloud .xyz .me .cc` with creation/expiry/registrar metadata:
   ```bash
   ./scripts/check-domains.sh <candidate>
   ```
2. **App Store, Package & Reliable Handle Check:** Run the bundled API checker (Apple App Store iTunes API, GitHub user/org, npm, PyPI):
   ```bash
   ./scripts/check-ecosystem.py <candidate> --country us
   ```
   Check Google Play Store (`site:play.google.com/store/apps "<name>"`) plus X, Instagram, LinkedIn, and Reddit via `site:` web search or browser verification—**never rely on raw `curl` HTTP status codes for login-walled or bot-blocked social platforms.**
3. **Company & Phonetic Conflict Check:** Web-search `"<name>"` across industries for identical or sound-alike brands; rate severity `NONE / LOW / MEDIUM / HIGH / BLOCKING`.
4. **Two-Tier Trademark Pre-Screen (Not Legal Advice):**
   - **Tier 1 (Web Knockout — 10–15 survivors):** Web-search exact and phonetic conflicts across USPTO/WIPO/CIPO/EUIPO.
   - **Tier 2 (Direct Registry Lookup — final 3–5):** Check exact, plural, prefix, and phonetic equivalents directly on **USPTO Trademark Search**, **WIPO Global Brand Database**, **CIPO**, and **EUIPO TMview** in target Nice classes (distinguishing live vs. dead marks).
5. **Multilingual & Pharma Safety:** Screen meanings, profanity, slang, cultural taboos, and drug sound-alikes across 5+ target languages (English, French, Spanish, Portuguese, German, Italian, Japanese, Mandarin, Hindi, Arabic).

### Phase 5 — Weighted Scorecard
Score each finalist `1–10` and compute `sum(score * weight)`:
- **Memorability `20%`** (1–2 syllables, one-hearing recall)
- **Pronounceability `15%`** (single obvious pronunciation across target languages)
- **Domain & Ecosystem Availability `15%`** (`.com` + clean App Store/handle = `10`, `.app`/`.io`/`.co`/`.ca` = `7`, prefix/collision = `4`)
- **Trademark Clearance `15%`** (Tier 2 clean = `10`, unrelated class = `7`, same-class conflict = `2`; INTA bonus: Fanciful `+1`, Arbitrary `+0.5`)
- **Spellability `10%`** (clean phone spelling + visual eye-test)
- **Emotional Resonance `10%`** (fits desired brand feel)
- **Differentiation `10%`** (distinct from competitors & non-cliché)
- **Scalability `5%`** (works beyond current product scope)

### Phase 6 — Structured Final Report
Present **3–5 finalists** using [references/report-template.md](./references/report-template.md): pronunciation guide, etymology, INTA tier, RDAP/WHOIS domain table, App Store/package/handle table, company conflicts, Tier 1/2 trademark summary, multilingual matrix, prominent **Red Flags**, weighted scorecard, and a candid recommendation.

## Non-Negotiable Verification Gate

- **Never:** Recommend a name without RDAP/WHOIS verification; report "no DNS" as available; trust raw `curl` status codes on X/Instagram/LinkedIn; pitch descriptive names or AI-cliché slop; skip App Store checks when naming an app; hide red flags; present only 1 finalist.
- **Gate before completion:**
  - [ ] Every finalist's domains are verified via RDAP + WHOIS (Mode 2) with parked domains flagged clearly.
  - [ ] App Store / ecosystem collisions (`check-ecosystem.py` + Play Store when applicable), INTA tier, Nice classes, Tier 2 trademark lookup, and 5+ language checks are documented.
  - [ ] `3–5` finalists are presented with etymology, weighted scorecards, and prominent **Red Flags**.
