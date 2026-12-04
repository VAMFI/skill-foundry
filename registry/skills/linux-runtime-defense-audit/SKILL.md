---
name: linux-runtime-defense-audit
description: >-
  Run a read-only runtime defense posture audit and observe-first rollout
  verification on Linux servers covering CrowdSec, Falco, Wazuh agent, AIDE,
  and Linux auditd. Use when auditing continuous detection/response coverage,
  verifying eBPF/kernel telemetry boundaries, checking anti-lockout allowlists,
  or tuning file integrity and audit disk safeguards. Do not use for static host
  hardening/SSH/firewall baseline audits (linux-server-security-audit) or
  unapproved live blocking rollouts.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [linux, runtime-defense, crowdsec, falco, wazuh, aide, auditd, ebpf, hids]
---

# Linux Runtime Defense Audit

Audit continuous runtime detection, file integrity, and automated response controls **read-only first**, then verify any new enforcement via an observe-first, lockout-safe rollout gate.

## Pre-Flight: Host vs. Container Kernel Capability Check

1. Identify virtualization/isolation boundary, kernel version, and BTF availability:
   ```bash
   systemd-detect-virt 2>/dev/null || true
   uname -r
   test -e /sys/kernel/btf/vmlinux && echo "BTF_AVAILABLE" || echo "NO_BTF"
   cat /proc/self/uid_map 2>/dev/null
   ```
2. Interpret telemetry placement before auditing or deploying agents:
   - **VM or bare-metal (`none`, `kvm`, `vmware`, `xen`):** Full kernel access; `auditd`, Falco (`modern_bpf` on kernels `>= 5.8` with BTF, or `kmod`), CrowdSec firewall bouncer, Wazuh, and AIDE can run locally.
   - **Unprivileged LXC/container (`lxc` with non-zero host UID offset in `uid_map`):** Cannot load kernel modules, eBPF probes, or host `auditd` rules. Deploy Falco, `auditd`, and host-level `nftables` bouncers on the **hypervisor/host**; restrict in-container scope to log shipping or user-space checks.

## 1. Audit Active Runtime Controls (Read-Only)

1. **CrowdSec (`cscli` & Bouncers):**
   ```bash
   systemctl is-active crowdsec crowdsec-firewall-bouncer 2>/dev/null || true
   cscli metrics 2>/dev/null
   cscli bouncers list 2>/dev/null
   cscli allowlists list 2>/dev/null
   cscli decisions list -l 20 2>/dev/null
   ```
   Verify bouncers have recent heartbeat pulls, parsers cover active services, and admin/monitoring CIDRs appear in `cscli allowlists`. Check `/etc/crowdsec/bouncers/crowdsec-firewall-bouncer.yaml` and `nft list ruleset` for coexistence with `fail2ban`.
2. **Falco (eBPF Syscall Detection):**
   ```bash
   systemctl is-active falco 2>/dev/null || true
   falco --version 2>/dev/null
   grep -E '^(engine:|  kind:|rules_files:|json_output:)' /etc/falco/falco.yaml 2>/dev/null
   journalctl -u falco -n 50 --no-pager 2>/dev/null | grep -iE 'drop|error|warn|driver' || true
   ```
   Confirm driver mode (`modern_bpf` vs `kmod`), rule load health, and zero dropped syscall ring-buffer events.
3. **Wazuh Agent (FIM / SCA / Log Forwarding):**
   ```bash
   systemctl is-active wazuh-agent 2>/dev/null || true
   grep -E '<(address|port|protocol|syscheck|sca|localfile|directories)' /var/ossec/etc/ossec.conf 2>/dev/null
   tail -n 30 /var/ossec/logs/ossec.log 2>/dev/null
   ```
   Confirm manager connectivity, SCA policy evaluation, and FIM `<syscheck>` coverage (`check_all="yes"`, `realtime="yes"`, or `whodata="yes"`).
4. **AIDE (File Integrity Baseline):**
   ```bash
   command -v aide >/dev/null && aide --version 2>/dev/null
   ls -la /var/lib/aide/ 2>/dev/null
   systemctl list-timers '*aide*' 2>/dev/null; grep -rn 'aide' /etc/cron* 2>/dev/null || true
   ```
   Verify an active baseline database exists (not only `.new`), scheduled `--check` jobs run, and exclusions in `/etc/aide/aide.conf` prevent volatile log/cache noise.
5. **Linux `auditd` (Kernel Audit Trail):**
   ```bash
   systemctl is-active auditd 2>/dev/null || true
   auditctl -s 2>/dev/null
   auditctl -l 2>/dev/null
   grep -E '^(max_log_file|num_logs|max_log_file_action|space_left|space_left_action|admin_space_left|disk_full_action)' /etc/audit/auditd.conf 2>/dev/null
   ```
   Verify `enabled` state (`1` active or `2` immutable), adequate backlog `-b` (`lost 0`), self-auditing watches on `/etc/audit/`, and non-crashing disk safeguards.

## 2. Evaluate Coverage Gaps Across Core Threat Vectors

Map observed controls against four required runtime signals and flag missing layers:

| Threat Vector | Expected Signal Coverage | Primary Control(s) |
| :--- | :--- | :--- |
| **Auth Brute-Force** | SSH/API/panel failed logins, credential stuffing, active IP bans | CrowdSec parsers + bouncer; `auditd` login/PAM watches; Wazuh log analysis |
| **Privilege Escalation** | `sudo`/SUID execution, `/etc/passwd`/`shadow`/`sudoers` edits, UID transitions | `auditd` identity/priv-esc rules; Falco syscall rules; Wazuh FIM `whodata` |
| **Sensitive File Integrity** | Binary tampering (`/bin`, `/sbin`, `/usr/bin`), SSH/systemd/cron persistence | AIDE scheduled `--check`; Wazuh `<syscheck>` real-time; `auditd` `-w` rules |
| **Child Shells & Outbound Egress** | Web/service spawning `sh`/`bash`, reverse shells, unauthorized outbound transfer | Falco `modern_bpf` process/socket rules; egress firewall & DNS/connection logs |

## 3. Observe-First Rollout & Anti-Lockout Verification Gate

Apply changes **only after** capturing baseline evidence and completing every safety check below:

1. **CrowdSec Anti-Lockout Gate (mandatory before enabling any bouncer):**
   - Create and populate admin allowlists *first* using RFC 5737 / actual operator CIDRs:
     ```bash
     cscli allowlists create admin-trusted --description "Operator SSH, VPN, and monitoring CIDRs"
     cscli allowlists add admin-trusted 198.51.100.10/32 203.0.113.0/24
     cscli allowlists check 198.51.100.10
     ```
   - Keep an active SSH session open, start `crowdsec` in alert-only mode (`cscli decisions list`) to confirm zero false positives on admin IPs, and only then enable `crowdsec-firewall-bouncer` paired with a second fresh login check.
2. **Observe-First Telemetry Gate (Falco & Wazuh):**
   - Run Falco with alerting (`json_output` / syslog / forwarder) before wiring any automated response or container kill action; tune noisy macros/lists in `/etc/falco/falco_rules.local.yaml`.
   - Validate Wazuh `<syscheck>` exclusions and `agent` registration before enabling Active Response scripts.
3. **AIDE & `auditd` Lifecycle Gate:**
   - Initialize or refresh AIDE (`aide --init` or `aide --update`) **only on a clean, recently patched host** after inspecting diffs, then promote `aide.db.new.gz` to `aide.db.gz`.
   - Confirm `auditd.conf` sets `max_log_file_action = ROTATE` (with `num_logs`), `space_left_action = SYSLOG` (or alert), and `disk_full_action = SUSPEND` (avoid unexpected `HALT` unless compliance mandates it), test rule compilation (`augenrules --check` / `--load`), and keep `-e 2` immutable lock for last because unlocking requires a reboot.

## 4. Failure Modes to Avoid

- **Self-lockout via CrowdSec bouncer:** Enabling `crowdsec-firewall-bouncer` without populating `cscli allowlists` (and bouncer `ignore_ip` for loopback/management CIDRs) can drop active admin sessions on NAT gateways or noisy scanners.
- **Loading Falco eBPF inside unprivileged LXC:** Fails on missing `CAP_BPF`/`CAP_SYS_ADMIN` and restricted `tracefs`; deploy Falco on the host kernel to monitor all LXC guests transparently.
- **Colliding `fail2ban` + CrowdSec `nftables` hooks:** Running both against the same SSH/HTTP logs wastes memory, creates duplicate `nftables` tables, and causes asymmetric bans when allowlists drift; prefer CrowdSec alone or synchronize `ignoreip` and `banaction = nftables-multiport` explicitly.
- **`auditd` disk exhaustion or silent drops:** Omitting `max_log_file_action`/`space_left_action` fills `/var/log/audit`, while tiny `-b` backlogs drop kernel events under load (`auditctl -s` shows `lost > 0`).
- **Stale AIDE baselines:** Failing to run `aide --update` after OS patching floods operators with benign package diffs, masking real persistence or unauthorized binary replacement.

See [references/sources.md](references/sources.md) for official primary documentation.
