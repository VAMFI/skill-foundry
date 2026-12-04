# Primary Sources & Reference Notes

Retrieval date: `2026-12-03`

## 1. CrowdSec (Security Engine, AllowLists & Firewall Bouncers)

- **CrowdSec Official Documentation Portal**:
  `https://docs.crowdsec.net/`
  Covers Local API (LAPI) architecture, log acquisition, scenario parsers, `cscli metrics`, `cscli decisions`, and remediation component registration (`cscli bouncers`).
- **CrowdSec Centralized AllowLists (`cscli allowlists`)**:
  `https://docs.crowdsec.net/u/getting-started/concepts/#controlling-exemptions-allowlists`
  Authoritative reference for LAPI-level IP/CIDR allowlists (`cscli allowlists create|add|list|check`), blocklist filtering, and preventing downstream firewall bouncers from blocking trusted operator addresses.

## 2. Falco (CNCF Runtime Security & eBPF Syscall Detection)

- **Falco Official Documentation**:
  `https://falco.org/docs/`
  Covers deployment architecture, `falco.yaml` configuration, alert outputs, and host-level visibility across containers.
- **Falco Kernel Event Source & Drivers (`modern_bpf` vs `kmod`)**:
  `https://falco.org/docs/concepts/event-sources/kernel/`
  Canonical reference for the embedded CO-RE `modern_bpf` probe (Linux kernel `>= 5.8`, BTF, BPF ring buffers), `kmod` fallback, `libscap` schema negotiation, and dropped syscall event monitoring.
- **Falco Rules, Macros & Lists**:
  `https://falco.org/docs/concepts/rules/`
  Covers YAML rule syntax (`rule`, `desc`, `condition`, `output`, `priority`, `tags`), reusable `macro` definitions, `list` tuning, and MITRE ATT&CK mapping.

## 3. Wazuh Agent (FIM / Syscheck & SCA)

- **Wazuh File Integrity Monitoring (FIM) Overview**:
  `https://documentation.wazuh.com/current/user-manual/capabilities/file-integrity/index.html`
  Covers `wazuh-syscheckd`, real-time file event monitoring (`realtime="yes"`), and Linux `auditd` attribution (`whodata="yes"`).
- **Wazuh `syscheck` Configuration Reference (`ossec.conf`)**:
  `https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/syscheck.html`
  Authoritative schema for `<syscheck>`, `<frequency>`, `<directories>`, `check_all`, `report_changes`, and ignore patterns.
- **Wazuh Security Configuration Assessment (SCA)**:
  `https://documentation.wazuh.com/current/user-manual/capabilities/sec-config-assessment/index.html`
  `https://documentation.wazuh.com/current/user-manual/capabilities/sec-config-assessment/how-to-configure.html`
  Covers CIS benchmark YAML policy evaluation (`/var/ossec/ruleset/sca/`), `<sca>` scan intervals, and policy enable/disable overrides.

## 4. AIDE (Advanced Intrusion Detection Environment)

- **AIDE Official Project & Manual**:
  `https://aide.github.io/`
  `https://aide.github.io/doc/`
  Authoritative documentation for `/etc/aide/aide.conf` attribute macros, exclusion rules (`!`), database initialization (`aide --init`), scheduled integrity checks (`aide --check`), and post-patch baseline updates (`aide --update`).

## 5. Linux Audit Subsystem (`auditd` & `auditctl`)

- **Linux Audit Project Documentation & Userspace**:
  `https://github.com/linux-audit/audit-documentation`
  `https://github.com/linux-audit/audit-userspace`
  Official upstream repositories containing field/message dictionaries, `augenrules` compilation from `/etc/audit/rules.d/`, and baseline STIG/OSPP rule templates.
- **`auditd.conf(5)` & `auditctl(8)` Linux Manual Pages**:
  `https://man7.org/linux/man-pages/man5/auditd.conf.5.html`
  `https://man7.org/linux/man-pages/man8/auditctl.8.html`
  Canonical reference for `max_log_file`, `num_logs`, `max_log_file_action`, `space_left`, `space_left_action`, `admin_space_left`, `disk_full_action`, backlog sizing (`-b`), failure mode (`-f`), rule listing (`-l`), status (`-s`), and immutable lock (`-e 2`).
