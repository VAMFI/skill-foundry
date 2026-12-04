---
name: linux-server-security-audit
description: >-
  Run a read-only-first security audit and lockout-safe hardening verification
  on Linux servers (Debian, Ubuntu, RHEL) with a conditional Proxmox VE host
  module when `pveversion` is present. Use when auditing host security posture,
  verifying SSH, firewall, kernel sysctl, secrets hygiene, or Proxmox VE
  exposure before applying hardening changes. Do not use for application-layer
  code review, penetration testing/exploitation, or unapproved live mutations.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [linux, security, audit, hardening, openssh, sysctl, nftables, proxmox, debian, rhel]
---

# Linux Server Security Audit (with Proxmox VE Module)

Perform a deterministic, **read-only-first** security audit across Debian/Ubuntu/RHEL hosts, plus Proxmox VE when `pveversion` is installed. Collect evidence and classify findings by severity before proposing any change.

## Pre-Flight Rules

- **Read-only discovery first:** Do not edit configs, restart daemons, or load firewall rules during the audit phase.
- **Redact secrets:** Report only file paths, owners, and permission modes—never print password hashes, private keys, API tokens, or `.env` values.
- **Detect host profile:** Check `/etc/os-release`, `uname -r`, and whether `command -v pveversion >/dev/null` succeeds (activates Step 6).

## 1. OS, Kernel, Patch & Repo Hygiene

1. Verify OS support lifecycle, running kernel, and reboot requirement:
   ```bash
   cat /etc/os-release && uname -r
   test -f /var/run/reboot-required && echo "REBOOT_REQUIRED" || true
   command -v needs-restarting >/dev/null && needs-restarting -r || true
   ```
2. Inspect pending updates, repo origins, and automated security patching:
   - **Debian/Ubuntu:** `apt-cache policy`, `apt-get -s upgrade`, `systemctl status apt-daily-upgrade.timer`, `unattended-upgrades --dry-run --debug`, and verify `/etc/apt/apt.conf.d/50unattended-upgrades` origins.
   - **RHEL/Rocky/Alma:** `dnf repolist`, `dnf check-update --security`, `systemctl status dnf-automatic.timer`.

## 2. Identity, Root/Sudo, PAM, SSH (`sshd -T`) & Auth Hardening

1. Inspect **effective** OpenSSH settings (not just `/etc/ssh/sshd_config`, which misses defaults and `sshd_config.d/*.conf` first-match overrides):
   ```bash
   sshd -T | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|permitemptypasswords|pubkeyauthentication|maxauthtries|x11forwarding|allowtcpforwarding|allowusers|allowgroups|port|listenaddress) '
   ```
   When `Match` blocks exist, test with `sshd -T -C user=<user>,addr=<ip>`.
2. Flag weak SSH defaults: `passwordauthentication yes`, `kbdinteractiveauthentication yes`, `permitemptypasswords yes`, `permitrootlogin yes`, `maxauthtries > 4`, or unrestricted user scope.
3. Audit privileged accounts and auth controls:
   - UID-0 accounts: `awk -F: '$3==0 {print $1}' /etc/passwd` (expect only `root`).
   - Login-capable users: `awk -F: '$7 !~ /(nologin|false|sync)$/ {print $1":"$7}' /etc/passwd`.
   - Password lock/empty status (without printing hashes): `passwd -S -a 2>/dev/null || awk -F: '($2==""){print $1}' /etc/shadow`.
   - Sudo policy: `visudo -c` and inspect `/etc/sudoers` + `/etc/sudoers.d/*` for `NOPASSWD: ALL` or wildcard command rules.
   - PAM lockout: verify `pam_faillock` in `/etc/pam.d/`.

## 3. Network Exposure, Sockets, Firewall & Proxies/Tunnels

1. Enumerate listening sockets and bind addresses (`0.0.0.0`/`::` vs loopback/management IP):
   ```bash
   ss -tulnp
   ```
2. Inspect active packet filters for **both IPv4 and IPv6** parity (default inbound `drop`/`reject`, stateful `established,related`, loopback allow):
   ```bash
   nft list ruleset 2>/dev/null; iptables -S 2>/dev/null; ip6tables -S 2>/dev/null
   ufw status verbose 2>/dev/null; firewall-cmd --list-all 2>/dev/null
   ```
3. Inventory reverse proxies and tunnels: check `nginx`/`caddy`/`traefik`/`haproxy` configs, `wg show`, `tailscale status`, `cloudflared` services, and active SSH forwarding listeners.

## 4. Filesystem, Secrets Exposure, SUID & Persistence

1. Verify core file modes: `/etc/shadow` (`640`/`600`), `/etc/passwd` (`644`), `/etc/ssh/sshd_config` (`600`), SSH host private keys (`600`).
2. Check for over-permissive credential files (mode > `0600` or group/world readable) across `/root`, `/home`, `/etc`, `/opt`, `/srv`, `/var/backups`:
   ```bash
   find /root /home /opt /srv -maxdepth 4 \( -name '*.env*' -o -name '*.pem' -o -name '*.key' -o -name 'authorized_keys' -o -name 'id_*' \) -perm /077 -ls 2>/dev/null
   ```
3. Audit SUID/SGID binaries, unsticky world-writable dirs, and sensitive mount flags (`nodev,nosuid,noexec` on `/tmp`, `/var/tmp`, `/dev/shm`):
   ```bash
   find / -xdev \( -perm -4000 -o -perm -2000 \) -type f 2>/dev/null
   find / -xdev -type d \( -perm -0002 ! -perm -1000 \) 2>/dev/null
   mount | grep -E ' (/tmp|/var/tmp|/dev/shm) '
   ```
4. Inventory persistence and unit exposure: `systemctl list-unit-files --state=enabled`, `systemctl list-timers --all`, `systemd-analyze security`, `/etc/cron*`, `/var/spool/cron/crontabs`.

## 5. Kernel `sysctl`, MAC, Logging, Brute-Force & Backups

1. Check kernel/network hardening parameters:
   ```bash
   sysctl net.ipv4.tcp_syncookies net.ipv4.conf.all.rp_filter net.ipv4.conf.all.accept_redirects net.ipv4.conf.all.send_redirects net.ipv4.conf.all.accept_source_route net.ipv6.conf.all.accept_redirects kernel.kptr_restrict kernel.dmesg_restrict kernel.unprivileged_bpf_disabled fs.protected_hardlinks fs.protected_symlinks 2>/dev/null
   ```
   Target baseline: `tcp_syncookies=1`, `accept_redirects=0`, `send_redirects=0`, `accept_source_route=0`, `kptr_restrict>=1`, `dmesg_restrict=1`, `protected_hardlinks=1`, `protected_symlinks=1`.
2. Verify MAC enforcement: `aa-status` (Debian/Ubuntu AppArmor) or `getenforce && sestatus` (RHEL SELinux).
3. Verify logging, brute-force controls, and integrity/backups: persistent journal (`/var/log/journal`, `Storage=persistent`), `auditd` (`systemctl is-active auditd`, `auditctl -l`), `fail2ban-client status` / `crowdsec` / `sshguard`, backup schedule/encryption/off-host copy, and AIDE/package verification (`debsums -c` / `rpm -Va`).

## 6. Conditional Proxmox VE Module (Only if `pveversion` Exists)

1. **Version & Repos:** Run `pveversion -v`; verify `pve-enterprise` (with active key) or `pve-no-subscription` is cleanly configured without 401 failures or unintended `pve-test`.
2. **`pveproxy` Binding & TLS:** Inspect `/etc/default/pveproxy` (`LISTEN_IP`, `ALLOW_FROM`, `POLICY`), `ss -tulnp | grep 8006`, and `pvenode cert info` (expiry, ACME/trusted CA vs self-signed).
3. **IAM, TFA & API Tokens:** Inspect `pveum user list`, `pveum acl list`, `pveum user token list <user>`, and `/etc/pve/user.cfg`. Require TFA on human admin logins, prefer group ACLs, and flag API tokens with `privsep=0`, missing expiry, or `Administrator` scope.
4. **PVE Firewall:** Check `pve-firewall status`, `/etc/pve/firewall/cluster.fw`, `/etc/pve/nodes/<node>/host.fw`, and guest NIC `firewall=1` flags.
5. **LXC/VM Isolation & Cluster SSH:** Inspect `pct list` / `pct config <id>` and `qm list` / `qm config <id>`. Flag privileged LXC (`unprivileged: 0` or unset), dangerous bind-mounts/capabilities, or unnecessary host passthrough. Verify cluster status (`pvecm status`) before recommending SSH root changes.

## 7. Severity Rubric & Lockout-Safe Remediation Gate

- **Critical:** Unauthenticated remote admin exposure; root password SSH on untrusted networks; world-readable private keys/production secrets; rogue persistence; privileged LXC facing untrusted traffic.
- **High:** Missing host firewall or IPv6 firewall gap; SSH password auth enabled; missing TFA on PVE admin; EOL OS or unpatched security CVEs; broad `NOPASSWD: ALL`; `pveproxy` port `8006` exposed broadly without IP/VPN restriction.
- **Medium:** No unattended security updates; weak `sysctl`/high `systemd-analyze security` exposure; no brute-force mitigation; volatile `journald`; PVE API token `privsep=0`/no expiry; self-signed TLS on shared networks.
- **Low:** Defense-in-depth gaps (AIDE, partition mount flags, minor service sandboxing).

**Lockout-Safe Remediation Gate (mandatory before any change):**
1. Present prioritized findings with exact diffs and obtain explicit confirmation before touching SSH, firewall, PAM, `sudoers`, or `pveproxy`.
2. Back up target files before editing and validate syntax (`sshd -t`, `visudo -c`, `nft -c -f`, `pve-firewall compile`).
3. Keep the active session open; arm an auto-rollback timer (e.g., `systemd-run --on-active=120s`) before applying remote SSH/firewall changes; verify a **second** fresh login before disarming.
4. Re-run the affected read-only audit command to verify the fix.

## Failure Modes to Avoid

- **Reading `sshd_config` alone:** Misses compiled defaults and first-match `sshd_config.d/*.conf` drops; always verify with `sshd -T`.
- **IPv4-only firewall audits:** Always verify `ip6tables` or `inet` `nftables` rules; unfirewalled IPv6 bypasses IPv4 controls.
- **Breaking Proxmox clusters or firewalls:** Multi-node PVE requires key-based `root` SSH (`PermitRootLogin prohibit-password`, never blind `no`), and `pve-firewall` conflicts with unmanaged `ufw`/raw `nftables` stacks.
- **Locking yourself out via `/etc/default/pveproxy`:** Per `pveproxy(8)`, matching both `ALLOW_FROM` and `DENY_FROM="all"` under `POLICY="deny"` **denies** traffic; use `ALLOW_FROM="<cidrs>"`, `DENY_FROM="all"`, `POLICY="allow"` instead.
- **Debian 13 DEB822 `.sources` & journald-only `fail2ban`:** Add `Enabled: no` inside the existing stanza with **no blank line** (a blank line starts a malformed stanza); configure `fail2ban` with `backend = systemd` and `banaction = nftables-multiport` when `/var/log/auth.log` is absent.
- **Breaking remote IDE SSH sessions:** Keep `AllowTcpForwarding yes` (paired with `GatewayPorts no`) when active SSH sessions rely on local port forwarding for remote editors/language servers.
- **Blind `rp_filter=1` on routers/bridges/VPNs:** Strict reverse-path filtering drops legitimate asymmetric traffic on WireGuard, multi-homed, and Proxmox bridge hosts; verify topology first (use `2`/loose or per-interface tuning where needed).

See [references/sources.md](references/sources.md) for official primary documentation and benchmark references.
