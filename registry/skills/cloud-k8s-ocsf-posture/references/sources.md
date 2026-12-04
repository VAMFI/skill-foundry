# Primary Sources & Reference Notes

Retrieval date: `2026-12-03`

## 1. Prowler Multi-Cloud & Kubernetes Posture

- **Prowler Open Source Documentation**:
  `https://docs.prowler.com/projects/prowler-open-source/en/latest/`
  Authoritative reference for multi-cloud and Kubernetes assessment providers (`aws`, `gcp`, `azure`, `kubernetes`), read-only IAM/RBAC prerequisites (`SecurityAudit`, `ViewOnlyAccess`, GCP `Viewer` + `Service Usage Consumer`, Azure `Reader`, read-only Kubernetes `ClusterRole`), `--output-formats json-ocsf` (`-M`), and partition selection (`PROWLER_AWS_PARTITION`).

## 2. Open Cybersecurity Schema Framework (OCSF)

- **OCSF Schema Browser**:
  `https://schema.ocsf.io/`
  Canonical OCSF schema registry defining event categories, profiles (`cloud`), and dictionary attributes including `cloud_partition`, `region`, `account`, and `resources`.
- **OCSF Detection Finding (`class_uid: 2004`)**:
  `https://schema.ocsf.io/classes/detection_finding`
  Schema specification for security detection findings (`finding_info`, `severity_id`, `status_code`, `resources`, `evidences`) emitted by tools including Prowler's `json-ocsf` output.
- **OCSF Compliance Finding (`class_uid: 2003`)**:
  `https://schema.ocsf.io/classes/compliance_finding`
  Schema specification for cloud posture and compliance control evaluations (`compliance`, `resources`, `status_id`).

## 3. Kubescape Kubernetes Posture & SARIF Output

- **Kubescape Official Documentation**:
  `https://kubescape.io/docs/`
  Official documentation covering static manifest/Helm/Kustomize scanning vs. live cluster scanning, Rego-based security controls and frameworks (`nsa`, `mitre`, `cis`), and `--format sarif --output <file>.sarif` reporting.

## 4. VEX Specifications (OpenVEX v0.2.0 & CycloneDX VEX)

- **OpenVEX Specification Repository**:
  `https://github.com/openvex/spec`
  `https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md`
  Authoritative OpenVEX v0.2.0 (`@context`: `https://openvex.dev/ns/v0.2.0`) specification defining minimal JSON-LD VEX documents, `products` and nested `subcomponents` identified by `purl`, `not_affected` status, and required CISA-aligned `justification` labels.
- **OWASP CycloneDX VEX Capability**:
  `https://cyclonedx.org/`
  `https://cyclonedx.org/capabilities/vex/`
  Official OWASP CycloneDX specification for embedded and independent VEX documents, `BOM-Link` URN deep-linking to specific components/vulnerabilities, and exploitability analysis states.
