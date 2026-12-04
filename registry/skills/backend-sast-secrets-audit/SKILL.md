---
name: backend-sast-secrets-audit
description: >-
  Run a read-only backend SAST and secret-leak hygiene audit using Opengrep
  (LGPL-2.1 engine with open rules) and Gitleaks (`--redact`, SARIF output)
  paired with targeted OWASP API Top 10 / ASVS manual-assist review. Use when
  auditing backend services or APIs for hardcoded secrets, injection, SSRF,
  path traversal, unsafe deserialization, weak crypto, or BOLA/IDOR risks
  before release or remediation. Do not use for host/OS hardening or live
  exploitation.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [security, sast, secrets, opengrep, gitleaks, sarif, owasp, api, backend, audit]
---

# Backend SAST & Secrets Hygiene Audit

Perform a deterministic, **read-only-first** static analysis and secret-hygiene audit across backend codebases and Git history before proposing or applying code patches or repository history rewrites.

## 1. Pre-Flight Rules & License Hygiene

1. **Read-only discovery first:** Do not edit source files, `.gitleaks.toml`, or Git history during the audit phase.
2. **Enforce strict redaction:** Never print raw tokens, private keys, passwords, or credential strings to stdout, logs, or chat. Write SARIF reports outside tracked workspace paths (e.g., `/tmp/audit-sarif/`).
3. **Verify tools & rule licensing:**
   - Confirm `gitleaks` and `opengrep` binaries come from trusted package managers or checksum-verified releases.
   - **License boundary:** Opengrep's engine is **LGPL-2.1**, suitable for OSS and commercial pipelines. By contrast, `semgrep-rules` under the **Semgrep Rules License v1.0** permits internal business use only and **prohibits** redistribution, embedding in OSS/commercial products, or managed SaaS delivery. Use permissively licensed `opengrep-rules` or project-owned YAML rules wherever rules are shared or bundled.
4. **Inspect existing suppressions & ignore rules:** Review `.gitignore` (confirm `.env*`, `*.pem`, `*.key` patterns are covered), `.gitleaks.toml` allowlists, and inline `nosemgrep` / `noopengrep` comments to ensure no real vulnerabilities or live secrets were silenced improperly.

## 2. Gitleaks Redacted Secret Scan (History + Working Tree)

1. Scan full Git commit history with redaction enabled and emit SARIF 2.1.0:
   ```bash
   mkdir -p /tmp/audit-sarif
   gitleaks git . --redact --report-format sarif --report-path /tmp/audit-sarif/gitleaks-git.sarif -v
   ```
2. Scan the working tree (`dir`) to catch untracked env files, local configs, and build outputs missed by `git`:
   ```bash
   gitleaks dir . --redact --report-format sarif --report-path /tmp/audit-sarif/gitleaks-dir.sarif -v
   ```
3. Triage each hit using rule ID, commit SHA, file path, line number, and entropy/context:
   - Distinguish live credentials, revoked keys, and synthetic test fixtures.
   - Never re-run without `--redact` or print raw secret values to verify findings.

## 3. Opengrep SAST Scan to SARIF

1. Run Opengrep with open-licensed or internal rulesets and emit SARIF 2.1.0:
   ```bash
   opengrep scan --config <open-rules-path> --sarif-output /tmp/audit-sarif/opengrep.sarif .
   ```
2. Keep scope accurate:
   - Only pass `--exclude` for test/fixture directories after confirming production entrypoints never import them.
   - Scan multi-file dataflows across controllers, services, and data-access helpers rather than single files in isolation.
3. Consolidate `/tmp/audit-sarif/opengrep.sarif` and `/tmp/audit-sarif/gitleaks-*.sarif` using OASIS SARIF 2.1.0 fields (`runs[].results[].ruleId`, `level`, `locations[].physicalLocation`) to group findings by rule ID, CWE, severity, and reachability from untrusted inputs:
   ```bash
   jq -r '.runs[].results[] | [.level, .ruleId, .locations[0].physicalLocation.artifactLocation.uri] | @tsv' /tmp/audit-sarif/opengrep.sarif
   ```

## 4. Targeted OWASP API & Backend Manual-Assist Review

Automated SAST cannot verify domain authorization logic. Inspect route handlers, auth middleware, and persistence layers against OWASP API Security Top 10 (2023) and OWASP ASVS:

1. **BOLA / IDOR & Authz Bypass (API1, API3, API5):**
   - Verify object-level ownership/tenant predicates (`record.owner_id == principal.id`) on every read, update, and delete query.
   - Confirm explicit function-level role middleware on admin/internal endpoints and field allowlists on input DTOs (prevent mass assignment).
2. **SQL & Command Injection:**
   - Require parameterized queries or bound prepared statements across all repositories and migrations.
   - Flag raw SQL string interpolation and subprocess execution with shell evaluation (`shell=True`, `sh -c`, concatenated command strings).
3. **SSRF (API7):**
   - Trace user-controlled URLs, webhooks, or host parameters into outbound HTTP/socket clients.
   - Enforce scheme/port allowlists, block loopback (`127.0.0.1`, `::1`), link-local metadata (`169.254.169.254`), and private ranges, and validate resolved IPs after DNS lookup.
4. **Path Traversal:**
   - Canonicalize user-supplied paths (`realpath` / normalized join), verify the result stays strictly inside the intended base directory, and reject symlinks escaping the root.
5. **Unsafe Deserialization:**
   - Flag `pickle`, unsafe `yaml.load`, Java `ObjectInputStream`, PHP `unserialize`, and Ruby `Marshal` on untrusted payloads; require JSON/protobuf with schema validation.
6. **Weak Cryptography:**
   - Flag MD5/SHA-1 for passwords or integrity, ECB mode, static IVs/salts, hardcoded JWT secrets, and non-CSPRNG tokens; require Argon2id/bcrypt/scrypt for passwords and AEAD (AES-GCM/ChaCha20-Poly1305) with CSPRNG nonces.
7. **Broken Auth, Resource Bounds & Misconfiguration (API2, API4, API8, API10):**
   - Verify strict JWT signature, `alg`, `iss`, and `aud` validation (reject `none` and algorithm confusion).
   - Confirm request size limits, rate limiting on auth/expensive routes, disabled production stack traces, and schema validation on third-party API responses.

## 5. Severity Rubric & Verification Gate

- **Critical:** Live production secrets in repo/history; unauthenticated RCE/SQLi; cross-tenant BOLA on sensitive data; unguarded SSRF reaching cloud metadata.
- **High:** Broken function-level authz; path traversal; unsafe deserialization; hardcoded JWT signing keys; weak password hashing.
- **Medium:** Mass assignment without privilege impact; weak TLS/cipher defaults; overly broad `nosemgrep`/`.gitleaks.toml` suppressions; missing rate/size bounds on expensive flows.
- **Low:** Non-exploitable defense-in-depth findings; stale dev-only fixtures without real credentials.

**Remediation & Verification Gate (mandatory before closing):**
1. **Rotate & revoke first:** Immediately revoke/rotate confirmed live secrets at the provider before altering code or Git history (assume exposed commits were scraped).
2. **Scrub Git history safely:** Obtain explicit approval before rewriting shared branches. In a fresh clone, use `git-filter-repo`:
   ```bash
   git-filter-repo --sensitive-data-removal --invert-paths --path <leaked-file>
   # Or replace inline strings via --replace-text <expressions-file>
   ```
   Force-push rewritten refs, request server cache/fork cleanup, and have collaborators re-clone.
3. **Patch & re-verify:** Apply minimal, test-backed fixes, run the test suite, and re-run **both** Gitleaks (`--redact`) and Opengrep (`--sarif-output`) to confirm zero remaining findings.

## Failure Modes to Avoid

- **Running Gitleaks without `--redact`:** Prints live credentials into terminal output, CI logs, or agent context, compounding exposure.
- **Treating SAST zero-findings as authorization proof:** Static rules miss business-logic BOLA/IDOR, missing tenant filters, and multi-step authz bypasses.
- **Deleting a leaked key from `HEAD` without rotating it:** The secret remains recoverable in Git history, forks, and caches; rotation is mandatory.
- **Ignoring Semgrep Rules License v1.0 in OSS/commercial tools:** Bundling or hosting Semgrep-maintained rules in products or SaaS violates their license; pair Opengrep with open or custom rules.
- **Scanning only `dir` or only `git`:** Scanning `dir` alone misses committed history leaks; scanning `git` alone misses untracked env files and build artifacts.
- **Force-pushing history rewrites without team coordination:** Stale collaborator clones reintroduce scrubbed commits on the next merge/push unless re-cloned.

See [references/sources.md](references/sources.md) for primary specifications and tool documentation.
