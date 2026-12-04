# Primary Sources & Reference Notes

Retrieval date: `2026-12-03`

## 1. OASIS SARIF 2.1.0 Specification

- **OASIS SARIF Version 2.1.0 Specification**:
  `https://docs.oasis-open.org/sarif/sarif/v2.1.0/os/sarif-v2.1.0-os.html`
  Authoritative specification defining the `result` object (§3.27), `partialFingerprints` for stable cross-run result matching, `suppressions` (`inSource` vs `external`, `status`), `level`, and `physicalLocation`.
- **OASIS SARIF 2.1.0 Errata 01 JSON Schema**:
  `https://docs.oasis-open.org/sarif/sarif/v2.1.0/errata01/os/schemas/sarif-schema-2.1.0.json`
  Canonical JSON Schema for validating normalized multi-scanner SARIF 2.1.0 outputs before policy evaluation.

## 2. Open Policy Agent (OPA & Rego)

- **OPA CLI Reference**:
  `https://www.openpolicyagent.org/docs/cli`
  Documents `opa eval` exit-status gating flags (`--fail` for positive assertions and `--fail-defined` for violation/deny sets) and `opa test`.
- **Using OPA in CI/CD Pipelines**:
  `https://www.openpolicyagent.org/docs/cicd`
  Official patterns for integrating `opa eval` and `opa test` into CI/CD pipelines as deterministic pre-merge and pre-deploy gates.
- **OPA Policy Language (Rego) & Time Built-ins**:
  `https://www.openpolicyagent.org/docs/policy-language`
  Defines declarative Rego rule semantics (`import rego.v1`, deny-by-default sets) and temporal built-ins (`time.now_ns()`, `time.parse_rfc3339_ns()`).
- **OPA Policy Testing**:
  `https://www.openpolicyagent.org/docs/policy-testing`
  Official unit-testing framework (`opa test`) for verifying gate thresholds, exposure budgets, and waiver expiry edge cases.

## 3. GitHub Code Scanning SARIF Integration

- **GitHub Docs — SARIF Support for Code Scanning**:
  `https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support`
  Documents how GitHub uses `partialFingerprints` (`primaryLocationLineHash`), stable file paths, `ruleId`, `runAutomationDetails.id` categories, and upload limits (25,000 results/run soft limit, top 5,000 prioritized by severity).

## 4. OWASP DefectDojo Documentation

- **DefectDojo — SARIF File Parser**:
  `https://docs.defectdojo.com/supported_tools/parsers/file/sarif/`
  Documents dynamic `runs[].tool.driver.name` test typing, single-tool-per-test enforcement for reimports, `partialFingerprints` mapping, and SARIF suppression handling.
- **DefectDojo — Risk Acceptances**:
  `https://docs.defectdojo.com/triage_findings/findings_workflows/os__risk_acceptance/`
  Documents time-bounded risk acceptance workflows, mandatory expiration dates, and automatic finding reactivation upon expiry.
- **DefectDojo — SLA Configuration**:
  `https://docs.defectdojo.com/asset_modelling/os_hierarchy/os__sla_configuration/`
  Documents severity-based remediation SLA enforcement anchored to first-detected timestamps and reactivation behavior.
- **DefectDojo — Deduplication**:
  `https://docs.defectdojo.com/triage_findings/finding_deduplication/about_deduplication/`
  Documents fingerprint/hash matching across reimports and tools to handle location drift without creating duplicate findings.
