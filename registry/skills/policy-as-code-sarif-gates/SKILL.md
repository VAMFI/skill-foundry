---
name: policy-as-code-sarif-gates
description: >-
  Design and enforce deterministic Policy-as-Code security gates using OASIS
  SARIF 2.1.0 normalization (`partialFingerprints`), Open Policy Agent (`opa`)
  exposure-aware budgets, time-bounded risk waivers with mandatory expiry
  enforcement, baseline drift diffing (`--fail-on`), and CI/CD plus agentic
  remediation verification loops (`SARIF -> Policy Gate -> Human-Approved
  Drop-In Patch -> Re-Verify`). Use when building or auditing automated
  security release gates, multi-scanner SARIF deduplication, or SLA-driven
  waiver workflows. Do not use for running raw SAST/SBOM scanners or manual
  penetration testing.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [security, policy-as-code, sarif, opa, rego, cicd, defectdojo, waivers, governance, gates]
---

# Policy-as-Code & SARIF Security Gates

Enforce deterministic, auditable release gates across multi-scanner security findings using OASIS SARIF 2.1.0, Open Policy Agent (Rego), and time-bounded exception lifecycles.

## 1. Normalize Multi-Scanner Results to SARIF 2.1.0

1. **Validate schema & required fields:** Confirm every scanner report conforms to the OASIS SARIF 2.1.0 JSON Schema (`runs[].tool.driver.name`, `results[].ruleId`, `level`, `locations[].physicalLocation`).
2. **Stabilize `partialFingerprints`:**
   - Emit or preserve `results[].partialFingerprints` (such as `primaryLocationLineHash`) so GitHub Code Scanning and OWASP DefectDojo match logically identical findings across line shifts.
   - Normalize `artifactLocation.uri` to deterministic repository-relative paths before gating or uploading; shifting temporary or absolute build paths break fingerprint matching and cause duplicate alert churn.
   - Keep `ruleId` consistent across tool upgrades, assign each distinct scanner or configuration a unique `runAutomationDetails.id` (category), and import one underlying tool per DefectDojo Test.
3. **Inspect normalization & respect ingestion bounds:**
   ```bash
   jq -r '.runs[] | .tool.driver.name as $tool | .results[] | [$tool, .level, .ruleId, (.partialFingerprints | keys | join(",")), .locations[0].physicalLocation.artifactLocation.uri] | @tsv' merged.sarif
   ```
   - Keep uploaded runs within platform bounds (GitHub Code Scanning enforces a 25,000 results/run soft limit, truncating above 5,000 prioritized by severity); split oversized runs by category before upload.

## 2. Exposure-Aware Budgets & Rego Policy Thresholds

1. **Assemble a single deterministic gate input:** Combine normalized SARIF runs, active external waivers, baseline fingerprints, and service metadata (`exposure`: `public` | `internal` | `dev`, `tier`) into `gate-input.json`.
2. **Enforce exposure-aware budgets in Rego (`import rego.v1`):**
   - **Public / Internet-facing (`exposure == "public"`):** Zero tolerance (`deny`) for `error` (Critical/High) findings, unwaived reachable CVEs, or confirmed secret hits.
   - **Internal / Non-prod:** Permit bounded Medium/Low findings only within severity SLA windows; escalate to `deny` once the SLA expires.
   ```rego
   package security.gate
   import rego.v1

   deny contains msg if {
       input.service.exposure == "public"
       some run in input.sarif.runs
       some res in run.results
       res.level == "error"
       not active_waiver(res)
       msg := sprintf("public gate blocked: %s (%s)", [res.ruleId, res.locations[0].physicalLocation.artifactLocation.uri])
   }
   ```
3. **Unit-test and evaluate with strict exit codes:**
   ```bash
   opa test policies/ -v
   opa eval --fail-defined -i gate-input.json -d policies/ "data.security.gate.deny[msg]"
   ```
   - Use `--fail-defined` for violation/deny sets (exits non-zero whenever any `deny` rule fires) and `--fail` for positive `allow` assertions (exits non-zero if `false` or `undefined`).

## 3. Time-Bounded Risk Waivers (Mandatory Expiry)

1. **Ban permanent inline suppressions for high-risk rules:** Reject undocumented `inSource` `suppressions` (`kind: "inSource"`) on High/Critical rules. Require external waiver records (or DefectDojo Risk Acceptances) with `fingerprint` (matching `partialFingerprints`), `rule_id`, `scope`, `owner`, `approved_by`, `ticket`, `justification`, and RFC 3339 `expires_at` bounded by severity SLA.
2. **Auto-fail expired or malformed waivers in Rego:**
   ```rego
   waiver_valid(w) if {
       w.expires_at != ""
       time.now_ns() <= time.parse_rfc3339_ns(w.expires_at)
   }
   ```
   - `time.now_ns()` is fixed once at evaluation start for intra-run determinism; malformed or out-of-range timestamps make `time.parse_rfc3339_ns` evaluate to `undefined`, failing closed (`not waiver_valid(w)`).
3. **Preserve SLA clocks:** Configure DefectDojo Risk Acceptances with mandatory expiration dates that reactivate expired findings automatically without resetting the original first-detected SLA clock.

## 4. Safe Remediation & Agentic Verification Loop

Execute the closed-loop workflow: `SARIF -> Policy Gate -> Human-Approved Drop-In Patch -> Re-Verify`.

1. **Triage failing `deny` outputs:** Group blocked findings by `partialFingerprints` and `ruleId`, extracting `artifactLocation.uri`, `region.startLine`, and remediation guidance.
2. **Generate minimal drop-in patches:** Propose targeted, test-backed code or dependency patches without altering Rego thresholds or injecting inline suppressions.
3. **Require human approval:** Keep patch application, waiver approvals, and policy edits strictly human-gated—never permit an automated agent to silence rules or weaken gate budgets.
4. **Re-verify:** Re-run scanners, re-normalize SARIF, and re-run `opa eval --fail-defined` on the patched working tree.

## 5. Post-Fix Baseline Drift Gate (`--fail-on`)

1. **Diff against protected-branch baseline:** Compare candidate PR `partialFingerprints` against the `main` SARIF baseline to isolate net-new regressions from tracked SLA backlog.
   ```rego
   is_new_finding(res) if {
       some fp in res.partialFingerprints
       not fp in input.baseline_fingerprints
   }
   ```
2. **Enforce drift gating in CI:** Pass `--fail-on=new` (or evaluate `is_new_finding(res)` in `deny`) so any newly introduced finding above budget or newly expired waiver fails the PR immediately.
3. **Mandatory Verification Gate (before merge):**
   - Confirm normalized SARIF passes `sarif-schema-2.1.0.json` validation with consistent relative URIs and `partialFingerprints`.
   - Confirm `opa test policies/ -v` passes positive, negative, baseline-drift, and expired-waiver unit tests.
   - Confirm post-patch scanner re-run and `opa eval --fail-defined` exit `0` with zero unwaived drift regressions.

## Failure Modes to Avoid

- **Shifting absolute paths in SARIF:** Breaks `partialFingerprints` matching across builds, closing and reopening identical alerts as duplicates.
- **Unbounded or permanent waivers:** Accumulates silent risk; always enforce RFC 3339 `expires_at` and fail closed when missing or unparseable.
- **Running `opa eval` without `--fail` or `--fail-defined`:** Prints violations to stdout while returning exit code `0`, silently passing broken CI gates.
- **Mixing multiple tools in one DefectDojo SARIF test:** Breaks reimport state tracking; isolate one `tool.driver.name` per test and category.
- **Agent self-suppression loops:** Letting automated fixers add `suppressions` or edit Rego policies defeats the gate; keep policy and waiver changes human-approved.

See [references/sources.md](references/sources.md) for primary specifications and tool documentation.
