---
name: backend-vuln-sbom-scan
description: >-
  Run read-only supply-chain, OS/app dependency, container image, and IaC
  misconfiguration audits using Trivy, Syft, Grype, Vuls, and Checkov with
  CycloneDX SBOMs and SARIF 2.1.0 outputs. Use when auditing repos, container
  images, Linux hosts, or IaC for CVEs and misconfigurations, triaging fixed
  vs unfixed findings, or verifying dependency upgrades. Do not use for live
  exploitation, unapproved package mutations, or application SAST/DAST.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [security, sbom, trivy, syft, grype, vuls, checkov, sarif, cyclonedx, supply-chain]
---

# Backend Vulnerability, SBOM & IaC Scan

Perform a deterministic, **read-only-first** supply-chain, host package, container image, and IaC security audit. Generate reproducible CycloneDX SBOMs, emit OASIS SARIF 2.1.0 reports, separate actionable fixed CVEs from unfixed noise, and verify fixes with a re-scan gate.

## 1. Pre-Flight Scope & DB/Cache Hygiene

1. **Inventory targets read-only:** List repo lockfiles (`go.sum`, `package-lock.json`, `Cargo.lock`, `uv.lock`), container `<image>@sha256:<digest>` refs, IaC roots (`terraform/`, `k8s/`, `Dockerfile`), and Linux host targets (`<target-ip>`, e.g., `198.51.100.10`). Do not edit manifests or lockfiles during discovery.
2. **Isolate report directory:** Write artifacts to a dedicated scratch/gitignored folder (`mkdir -p scan-reports`) so raw JSON/SARIF never gets committed accidentally.
3. **Refresh and verify vulnerability DBs before scanning:**
   - **Trivy:** Run `trivy image --download-db-only` (add `--download-java-db-only` for JVM targets). Use `--skip-db-update` only in air-gapped runs after verifying cache freshness.
   - **Grype:** Run `grype db update && grype db status` (or `grype db check`) to confirm active schema and recent build timestamp.
   - **Vuls:** Sync local `goval-dictionary` (OS vendor OVAL) and `go-cve-dictionary` (NVD) stores, define target hosts in `config.toml` with non-root key auth (`<ssh-key-path>`, `<target-ip>` / `198.51.100.10`), and verify SSH connectivity and sudo rules before scanning:
     ```bash
     vuls configtest -config=config.toml
     ```
4. **Prevent accidental secret exposure in shared reports:** Keep secret scanning isolated from shared CVE/IaC SARIF exports unless output redaction is enforced. For Trivy, explicitly pass `--scanners vuln` or `--scanners misconfig` so `secret` findings are not written into unredacted CI artifacts.

## 2. SBOM Generation (CycloneDX)

Generate a canonical CycloneDX JSON SBOM first so vulnerability matching is reproducible and diffable across builds and releases:

```bash
# Filesystem / repository dependencies (Trivy or Syft)
trivy fs --format cyclonedx --output scan-reports/trivy-fs.cdx.json .
syft scan dir:. -o cyclonedx-json=scan-reports/syft-fs.cdx.json

# Container image (prefer immutable @sha256 digest over mutable tag)
trivy image --format cyclonedx --output scan-reports/trivy-img.cdx.json <image>@sha256:<digest>
syft scan <image>@sha256:<digest> -o cyclonedx-json=scan-reports/syft-img.cdx.json
```

Note: Trivy `--format cyclonedx` omits vulnerability findings by default unless `--scanners vuln` is passed; keeping the component SBOM separate ensures clean inputs for downstream scanners and release attestations.

## 3. CVE & IaC Scan to SARIF

Emit OASIS SARIF 2.1.0 for uniform triage across dependency, image, SBOM, and IaC layers, plus Vuls OVAL/NVD reports for Linux hosts:

```bash
# Trivy: dependency CVEs, container CVEs, SBOM re-scan, and IaC misconfigurations
trivy fs --scanners vuln --format sarif --output scan-reports/trivy-fs.sarif .
trivy image --scanners vuln --format sarif --output scan-reports/trivy-img.sarif <image>@sha256:<digest>
trivy sbom --scanners vuln --format sarif --output scan-reports/trivy-sbom.sarif scan-reports/syft-img.cdx.json
trivy config --format sarif --output scan-reports/trivy-iac.sarif ./infra

# Grype: match CVEs against the Syft CycloneDX SBOM
grype sbom:scan-reports/syft-img.cdx.json -o sarif --file scan-reports/grype-img.sarif

# Checkov: IaC policy scan to SARIF (scope frameworks; use --soft-fail during baseline)
checkov -d ./infra --framework terraform kubernetes dockerfile --output sarif --output-file-path scan-reports/

# Vuls: agentless Linux OVAL/NVD scan (fast = non-root; fast-root = kernel/process checks)
vuls scan -config=config.toml -results-dir=scan-reports/vuls
vuls report -config=config.toml -results-dir=scan-reports/vuls -format-one-line-text
vuls report -config=config.toml -results-dir=scan-reports/vuls -format-json
```

## 4. Exposure, Reachability & Fixed-Version Triage

1. **Separate fixed vs. unfixed findings:** Never mix unfixable upstream noise into actionable upgrade queues. Run paired filtered views to isolate patchable CVEs:
   ```bash
   trivy image --scanners vuln --ignore-unfixed --format sarif --output scan-reports/trivy-fixed.sarif <image>@sha256:<digest>
   grype sbom:scan-reports/syft-img.cdx.json --only-fixed -o sarif --file scan-reports/grype-fixed.sarif
   ```
2. **Classify by KEV, reachability, and runtime vs. dev-only scope:**
   - **P0 (Immediate):** CISA KEV-listed CVEs, actively exploitable findings in internet-facing services, live OS packages flagged by Vuls OVAL, or public-exposure IaC misconfigurations.
   - **P1 (Next Release):** High/Critical CVEs with available fixes in runtime/production dependencies or container base layers.
   - **P2 (Scheduled):** Medium/Low runtime CVEs, or vulnerabilities confined to dev/test/build-only scopes (verify exclusion from production builds).
   - **P3 (Track & Mitigate):** Unfixed upstream CVEs or unreachable symbols; document compensating controls (network segmentation, WAF, flag disablement) and VEX/waiver review dates.

## 5. Safe Upgrade, Pinning & Re-Scan Verification Gate

1. **Prefer minimal compatible remediations:** Apply OS vendor security patches, patch/minor dependency bumps, or updated base image digests rather than blind major-version upgrades.
2. **Maintain lockfile and IaC integrity:** Regenerate lockfiles cleanly (`npm ci` / `uv lock` / `go mod tidy`), pin container base images by `@sha256:<digest>`, and run unit/integration tests plus `terraform validate` / `plan` before accepting changes.
3. **Mandatory Verification Gate:** Re-generate the CycloneDX SBOM and re-run the exact Trivy, Grype, Checkov, and Vuls commands against the updated target. Enforce a fixed-CVE and IaC severity gate and confirm all targeted P0/P1 findings drop to zero (or carry a scoped, documented waiver) with no new regressions:
   ```bash
   trivy image --scanners vuln --ignore-unfixed --severity HIGH,CRITICAL --exit-code 1 <image>@sha256:<new-digest>
   trivy config --severity HIGH,CRITICAL --exit-code 1 ./infra
   grype sbom:scan-reports/syft-img-retest.cdx.json --only-fixed --fail-on high
   checkov -d ./infra --framework terraform kubernetes --hard-fail-on HIGH
   ```

## Failure Modes to Avoid

- **Mixing unfixed noise with actionable upgrades:** Unfiltered reports cause alert fatigue and stalled CI gates, while ignoring unfixed CVEs entirely hides P3 compensating-control work. Always split `--ignore-unfixed` / `--only-fixed` outputs from unfixed tracking.
- **Scanning secrets into unredacted reports:** Enabling `secret` scanners (e.g., Trivy `--scanners secret` or Checkov secret checks without redaction) into shared SARIF/CI logs risks exposing credential snippets. Run secret scans separately with output redaction.
- **Blind major-version upgrades without lockfile/test verification:** Auto-bumping major versions to clear a CVE often breaks runtime APIs or transitive pins. Inspect changelogs, update lockfiles deterministically, and pass tests before re-scanning.
- **Stale vulnerability DBs:** Running `--skip-db-update` or outdated Grype/Vuls OVAL/NVD dictionaries produces false negatives. Check DB timestamps (`grype db status`, Trivy DB metadata, Vuls dictionary sync) at pre-flight.
- **Overbroad IaC suppressions:** Global `--skip-check` flags mask future drift; scope exclusions per resource/check with justification and expiry.

See [references/sources.md](references/sources.md) for official tool specifications and primary documentation.
