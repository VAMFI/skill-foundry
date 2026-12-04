# Primary Sources & Reference Notes

Retrieval date: `2026-12-03`

## 1. Opengrep SAST Engine & Rule Licensing

- **Opengrep Official Repository (`opengrep/opengrep`)**:
  `https://github.com/opengrep/opengrep`
  Documents the community-maintained LGPL-2.1 static analysis engine, multi-language AST/taint scanning, and SARIF output (`--sarif-output`).
- **Opengrep Official Site**:
  `https://opengrep.dev/`
  Project overview, governance, and CLI/rule compatibility documentation.
- **Opengrep Open Rules Repository (`opengrep/opengrep-rules`)**:
  `https://github.com/opengrep/opengrep-rules`
  Open-source rule collection compatible with the Opengrep engine.
- **Semgrep Rules License v1.0**:
  `https://semgrep.dev/legal/rules-license`
  Authoritative legal terms for Semgrep-maintained rules: allows internal business use and modification, while restricting redistribution, third-party SaaS hosting, and embedding in competing products.

## 2. Gitleaks Secret Scanning & History Scrubbing

- **Gitleaks Official Repository (`gitleaks/gitleaks`)**:
  `https://github.com/gitleaks/gitleaks`
  Authoritative CLI reference for `git` (commit history) and `dir` (working tree/files) subcommands, `--redact` secret masking, `--report-format sarif`, and `--report-path`.
- **GitHub Docs — Removing Sensitive Data from a Repository**:
  `https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository`
  Canonical procedure for revoking exposed credentials first, rewriting repository history with `git-filter-repo` (`--sensitive-data-removal`), force-pushing, and preventing recontamination from stale clones or forks.

## 3. OWASP API & Backend Security Standards

- **OWASP API Security Top 10 (2023 Edition)**:
  `https://owasp.org/API-Security/editions/2023/en/0x11-t10/`
  Defines critical API vulnerability classes including Broken Object Level Authorization (API1:2023), Broken Authentication (API2:2023), Broken Object Property Level Authorization (API3:2023), Broken Function Level Authorization (API5:2023), and Server-Side Request Forgery (API7:2023).
- **OWASP Application Security Verification Standard (ASVS)**:
  `https://owasp.org/www-project-application-security-verification-standard/`
  Measurable verification requirements for access control, input validation, deserialization, cryptography, and backend/API hardening.

## 4. SARIF 2.1.0 Interchange Standard

- **OASIS SARIF Version 2.1.0 Specification**:
  `https://docs.oasis-open.org/sarif/sarif/v2.1.0/os/sarif-v2.1.0-os.html`
  Official OASIS standard defining the Static Analysis Results Interchange Format (`runs`, `tool`, `results`, `locations`, `fingerprints`) emitted by Opengrep and Gitleaks.
- **OASIS SARIF 2.1.0 Errata 01 JSON Schema**:
  `https://docs.oasis-open.org/sarif/sarif/v2.1.0/errata01/os/schemas/sarif-schema-2.1.0.json`
  Canonical JSON Schema for validating generated SARIF output files.
