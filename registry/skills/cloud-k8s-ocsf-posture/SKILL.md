---
name: cloud-k8s-ocsf-posture
description: >-
  Run read-only multi-cloud (AWS, GCP, Azure) and Kubernetes security posture
  audits using Prowler (`--output-formats json-ocsf`), Kubescape
  (`--format sarif`), and scoped OpenVEX v0.2.0 or CycloneDX VEX
  (`not_affected` triage) feeding into `kavach` correlation and Policy-as-Code
  gates. Use when auditing cloud accounts, Kubernetes clusters, or IaC/Helm
  manifests for IAM, exposure, and RBAC drift before remediation. Do not use
  for live exploitation or unapproved cloud/cluster mutations.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [security, cloud, kubernetes, prowler, kubescape, ocsf, sarif, openvex, cyclonedx, posture]
---

# Cloud & Kubernetes OCSF Posture Audit

Run a deterministic, **read-only-first** multi-cloud and Kubernetes posture audit. Normalize cloud checks into OCSF JSON, emit Kubernetes SARIF 2.1.0 findings, triage non-exploitable CVEs with strictly scoped VEX statements, correlate exposure paths in `kavach` and Policy-as-Code gates, and verify human-approved IaC/RBAC fixes against drift.

## 1. Read-Only Least-Privilege Identity Check

1. **Verify read-only credentials before scanning (fail closed on admin/write roles):**
   - **AWS:** Run `aws sts get-caller-identity` and confirm the assumed role attaches AWS-managed `SecurityAudit` and `ViewOnlyAccess` (never `AdministratorAccess`). Set `export PROWLER_AWS_PARTITION="aws-us-gov"` (or `aws-cn`) when auditing non-commercial partitions.
   - **GCP:** Run `gcloud auth list` and verify IAM grants `roles/viewer` and `roles/serviceusage.serviceUsageConsumer` at project, folder, or organization scope (never `roles/editor` or `roles/owner`).
   - **Azure:** Run `az account show` and verify the service principal holds built-in `Reader` at subscription or management-group scope (never `Contributor` or `Owner`).
   - **Kubernetes:** Inspect `$KUBECONFIG` (`kubectl config current-context` and `kubectl auth can-i --list`) and verify a read-only `ClusterRole` (`get`, `list`, `watch` on non-secret metadata). Pin the target cluster context explicitly before scanning.
2. **Isolate scan outputs:** Write artifacts into a gitignored directory (`mkdir -p posture-reports`) so account IDs, ARNs, and cluster topologies are never committed.

## 2. Prowler OCSF & Kubescape SARIF Posture Capture

1. **Capture Prowler posture in OCSF JSON (`--output-formats json-ocsf`):**
   ```bash
   prowler aws --output-formats json-ocsf -o posture-reports -F aws-posture
   prowler gcp --output-formats json-ocsf -o posture-reports -F gcp-posture
   prowler azure --output-formats json-ocsf -o posture-reports -F azure-posture
   prowler kubernetes --kubeconfig "$KUBECONFIG" --output-formats json-ocsf -o posture-reports -F k8s-prowler
   ```
2. **Capture Kubescape SARIF for both static manifests and live cluster frameworks:**
   ```bash
   kubescape list frameworks
   kubescape scan ./k8s --format sarif --output posture-reports/kubescape-iac.sarif
   kubescape scan framework nsa --kubeconfig "$KUBECONFIG" --format sarif --output posture-reports/kubescape-nsa.sarif
   kubescape scan framework mitre --kubeconfig "$KUBECONFIG" --format sarif --output posture-reports/kubescape-mitre.sarif
   ```
   - Static manifest scans anchor findings to repository file paths and line numbers for PR gates; live-cluster scans cover runtime RBAC, network policies, and API-server controls that static YAML cannot resolve.
3. **Preserve OCSF `cloud_partition` (`class_uid` 2003/2004) and exposure fields:**
   ```bash
   jq -r '.[] | select(.status_code=="FAIL") | [.severity, (.cloud.cloud_partition // .resources[0].cloud_partition // "unknown"), .cloud.region, .finding_info.uid, .finding_info.title] | @tsv' posture-reports/*.ocsf.json
   ```

## 3. Scoped OpenVEX v0.2.0 & CycloneDX VEX Triage

1. **Bind `not_affected` statements to exact product/PURL scopes (never global CVEs):**
   - **OpenVEX v0.2.0:** Match `vulnerability.name`, exact `products[].identifiers.purl`, and nested `subcomponents[].identifiers.purl` with a CISA-aligned `justification` (`vulnerable_code_not_present`, `vulnerable_code_not_in_execute_path`, `component_not_present`, `vulnerable_code_cannot_be_controlled_by_adversary`, or `inline_mitigations_already_exist`) and `impact_statement`:
     ```json
     {
       "@context": "https://openvex.dev/ns/v0.2.0",
       "@id": "https://example.org/vex/release-1",
       "author": "Platform Security",
       "timestamp": "2026-12-03T00:00:00Z",
       "version": 1,
       "statements": [{
         "vulnerability": {"name": "CVE-2021-44228"},
         "products": [{
           "@id": "pkg:oci/api-service@sha256:0000",
           "subcomponents": [{"@id": "pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1"}]
         }],
         "status": "not_affected",
         "justification": "vulnerable_code_not_present",
         "impact_statement": "JndiLookup class stripped at build time."
       }]
     }
     ```
   - **CycloneDX VEX:** Use independent or embedded VEX documents linked via `BOM-Link` URNs so component version and digest changes invalidate stale triage automatically.
2. **Reject unscoped suppressions:** Never apply wildcard or cluster-wide CVE allowlists; non-matching `purl` digests or missing justifications must continue to fail Policy-as-Code gates.

## 4. Exposure, IAM Path Prioritization (`kavach` & Policy Gates)

Feed Prowler `.ocsf.json`, Kubescape `.sarif`, and scoped VEX documents into `kavach` correlation and Policy-as-Code (`opa`) gates, ranking findings by reachability and blast radius:

- **P0 (Immediate):** Public exposure (`0.0.0.0/0` ingress, public storage/DB, exposed K8s `LoadBalancer`/`NodePort`, or public API server) paired with wildcard/admin IAM or `cluster-admin` RBAC, or non-VEXed CISA KEV CVEs.
- **P1 (Next Release):** Cross-account trust gaps, unencrypted sensitive stores, privileged pod `securityContext` (`privileged: true`, `hostPID`, `hostNetwork`), or multi-hop IAM escalation paths within a partition.
- **P2 (Scheduled):** Internal-only hardening gaps, missing cloud/cluster audit logs, or medium findings inside SLA windows.
- **P3 (Tracked Guardrail):** Confirmed `not_affected` CVEs with valid scoped VEX or documented compensating network/IAM controls.

## 5. Human-Approved IaC/RBAC Fix & Drift Re-Verification Gate

1. **Propose fixes as declarative IaC/RBAC PRs:** Author least-privilege Terraform/OpenTofu, Helm, Kustomize, or Kubernetes `Role`/`ClusterRole` patches in source control—never apply ad-hoc live cloud IAM or cluster RBAC mutations.
2. **Require human approval before merge or apply:** Review `terraform plan`, `kubectl diff`, and Policy-as-Code outputs with a human operator prior to deployment.
3. **Mandatory Verification Gate:** After applying approved changes, re-run Prowler (`--output-formats json-ocsf`), Kubescape (`--format sarif`), and `kavach` / Policy-as-Code evaluation against the updated manifests and target environment:
   - Confirm zero unwaived P0/P1 findings and zero net-new baseline drift.
   - Confirm `cloud_partition`, account/project IDs, and resource exposure flags remain intact in `.ocsf.json`.
   - Confirm every suppressed CVE maps to an active, PURL-scoped OpenVEX v0.2.0 or CycloneDX BOM-Link assertion.

## Failure Modes to Avoid

- **Running Prowler with admin write credentials:** Using `AdministratorAccess`, `Owner`, or `Contributor` risks accidental modification and violates least privilege; enforce `SecurityAudit`/`ViewOnlyAccess`, GCP `Viewer`, Azure `Reader`, and read-only K8s RBAC.
- **Global CVE suppression via unscoped VEX:** Broad CVE exclusions mask vulnerable workloads sharing the same cluster; always require exact `purl` + `subcomponents` (OpenVEX v0.2.0) or `BOM-Link` (CycloneDX VEX) matching and justification.
- **Ignoring `cloud_partition` or public-exposure flags in OCSF:** Dropping partition fields (`aws` vs `aws-us-gov`/`aws-cn`) or network exposure attributes corrupts multi-cloud compliance mapping and hides P0 internet-facing risk.
- **Auto-mutating live cloud IAM without IaC PR review:** Direct console or CLI policy edits create state drift and outages; gate all IAM and RBAC remediations through reviewed IaC PRs.
- **Conflating manifest and live-cluster Kubescape SARIF:** Static manifest scans miss cluster-wide RBAC/node checks while live scans lack repo file/line URIs; execute both separately and tag each run distinctly.

See [references/sources.md](references/sources.md) for primary specifications and tool documentation.
