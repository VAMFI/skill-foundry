# Primary Sources & Reference Notes

Retrieval date: `2026-12-03`

## 1. Vulnerability, SBOM & IaC Scanners

- **Aqua Security Trivy Documentation**:
  `https://trivy.dev/docs/latest/`
  Authoritative reference for `trivy fs`, `trivy image`, `trivy config`, `trivy sbom`, `--scanners` (`vuln`, `misconfig`, `secret`, `license`), `--format` (`sarif`, `cyclonedx`, `spdx-json`), `--ignore-unfixed`, `--download-db-only`, and `--skip-db-update`.
- **Anchore Syft (SBOM Generator)**:
  `https://github.com/anchore/syft`
  Official source and CLI documentation for inspecting container images, directories, and archives to generate CycloneDX and SPDX SBOMs across OS and language ecosystems.
- **Anchore Grype (Vulnerability Scanner)**:
  `https://github.com/anchore/grype`
  Official source and CLI documentation for matching container images, filesystems, and Syft/CycloneDX/SPDX SBOMs against vulnerability databases, including `grype db update`, `grype db status`, `grype db check`, `--only-fixed`, and `-o sarif`.
- **Checkov Documentation (Welcome & Basics / CLI Reference)**:
  `https://www.checkov.io/1.Welcome/`
  `https://www.checkov.io/2.Basics/`
  Official reference for IaC policy scanning across Terraform, Kubernetes, Dockerfile, CloudFormation, and Helm, including `-d`, `--framework`, `--skip-check`, `--output sarif`, `--output-file-path`, and `--soft-fail`.
- **Vuls Documentation (Architecture & Scan Usage)**:
  `https://vuls.io/docs/en/architecture.html`
  `https://vuls.io/docs/en/usage-scan.html`
  Official documentation for agentless Linux/FreeBSD SSH vulnerability scanning, `fast` / `fast-root` / `deep` scan modes, `vuls configtest`, `vuls scan`, `vuls report`, and local OVAL (`goval-dictionary`) and NVD (`go-cve-dictionary`) database matching.

## 2. Interchange Formats & Prioritization Standards

- **OASIS SARIF 2.1.0 Specification**:
  `https://www.oasis-open.org/standard/sarifv2-1-os/`
  `https://github.com/oasis-tcs/sarif-spec`
  Standard Static Analysis Results Interchange Format (SARIF) v2.1.0 specification and JSON schema used for portable security scan reporting across CI/CD and code-scanning tools.
- **OWASP CycloneDX Specification**:
  `https://cyclonedx.org/`
  `https://github.com/CycloneDX/specification`
  Official CycloneDX SBOM standard and schemas for software component inventory, dependency graphs, and VEX/vulnerability interchange.
- **CISA Known Exploited Vulnerabilities (KEV) Catalog**:
  `https://www.cisa.gov/known-exploited-vulnerabilities-catalog`
  Authoritative catalog of CVEs with confirmed active exploitation in the wild, used to prioritize immediate P0 remediation over raw CVSS severity alone.
