# Primary Sources & Reference Notes

Retrieval date: `2026-12-01`

## 1. Debian, RHEL & CIS Linux Security Baselines

- **Securing Debian Manual** (Debian Documentation Project):
  `https://www.debian.org/doc/manuals/securing-debian-manual/`
  Covers host minimization, patch management, account security, filesystem permissions, logging, and post-install audit workflows.
- **Debian Wiki — UnattendedUpgrades**:
  `https://wiki.debian.org/UnattendedUpgrades`
  Covers `/etc/apt/apt.conf.d/50unattended-upgrades`, `Origins-Pattern`, dry-run auditing (`unattended-upgrades --dry-run --debug`), `apt-daily-upgrade.timer`, and reboot notification flags.
- **CIS Benchmarks (Distribution Independent Linux, Debian, Ubuntu, RHEL)**:
  `https://www.cisecurity.org/cis-benchmarks`
  Standardized six-pillar baseline: Initial Setup (filesystems/updates/integrity), Services, Network Configuration & Firewalls, Logging & Auditing (`journald`/`auditd`), Access Control/Authentication (`sshd`/PAM/`sudo`), and System Maintenance (file permissions/UIDs).

## 2. OpenSSH Daemon Hardening

- **OpenBSD `sshd_config(5)` Manual**:
  `https://man.openbsd.org/sshd_config`
  Authoritative reference for `PermitRootLogin`, `PasswordAuthentication`, `KbdInteractiveAuthentication` (replacing deprecated `ChallengeResponseAuthentication`), `PermitEmptyPasswords`, `MaxAuthTries`, `AllowUsers`, `AllowGroups`, `Match` evaluation, and first-match precedence across `Include` drop-ins.
- **OpenBSD `sshd(8)` Manual**:
  `https://man.openbsd.org/sshd`
  Authoritative reference for `-t` (syntax validation before reload) and `-T [-C connection_spec]` (effective configuration dump with contextual `Match` block evaluation).

## 3. Linux Kernel `sysctl`, `systemd` & `nftables`

- **Linux Kernel Networking `ip-sysctl.rst`**:
  `https://docs.kernel.org/networking/ip-sysctl.html`
  Canonical documentation for `net.ipv4.tcp_syncookies`, `net.ipv4.conf.*.rp_filter` (`0` off, `1` strict, `2` loose — note asymmetric/bridge/VPN caveats), `accept_redirects`, `send_redirects`, and `accept_source_route`.
- **Linux Kernel Admin Guide `sysctl/kernel.rst` & `sysctl/fs.rst`**:
  `https://docs.kernel.org/admin-guide/sysctl/kernel.html`
  `https://docs.kernel.org/admin-guide/sysctl/fs.html`
  Canonical documentation for `kernel.kptr_restrict`, `kernel.dmesg_restrict`, `kernel.unprivileged_bpf_disabled`, `fs.protected_hardlinks`, and `fs.protected_symlinks`.
- **systemd `systemd-analyze(1)` & `journald.conf(5)`**:
  `https://www.freedesktop.org/software/systemd/man/systemd-analyze.html`
  `https://www.freedesktop.org/software/systemd/man/journald.conf.html`
  Service sandboxing exposure scoring (`systemd-analyze security`) and persistent journal storage (`Storage=persistent`).
- **nftables Official Wiki**:
  `https://wiki.nftables.org/wiki-nftables/index.php/Simple_ruleset_for_a_workstation`
  `inet` dual-stack IPv4/IPv6 stateful rulesets, ICMPv6 Neighbor Discovery requirements, syntax verification (`nft -c -f`), and live inspection (`nft list ruleset`).

## 4. Proxmox VE Security Administration

- **Proxmox VE Administration Guide (Index)**:
  `https://pve.proxmox.com/pve-docs/pve-admin-guide.html`
- **Proxmox VE `pveproxy(8)` Manual**:
  `https://pve.proxmox.com/pve-docs/pveproxy.8.html`
  Covers `/etc/default/pveproxy` (`LISTEN_IP`, `ALLOW_FROM`, `DENY_FROM`, `POLICY`) and port `8006` HTTPS binding behavior.
- **Proxmox VE Firewall Chapter**:
  `https://pve.proxmox.com/pve-docs/chapter-pve-firewall.html`
  Covers Datacenter (`/etc/pve/firewall/cluster.fw`), Node (`/etc/pve/nodes/<node>/host.fw`), and Guest NIC (`firewall=1`) firewall layers, `pve-firewall status`/`compile`, and anti-lockout rules for management ports (`8006`, `22`).
- **Proxmox VE User Management, TFA & API Tokens (`pveum`)**:
  `https://pve.proxmox.com/pve-docs/chapter-pveum.html`
  Covers `/etc/pve/user.cfg`, PAM/PVE/OIDC/LDAP realms, group-based ACLs, Two-Factor Authentication (TOTP/WebAuthn/YubiKey/recovery keys), and API token privilege separation (`privsep=1` vs `privsep=0`).
- **Proxmox VE Certificate Management (`pvenode cert`)**:
  `https://pve.proxmox.com/pve-docs/chapter-sysadmin.html#sysadmin_certificate_management`
  Covers cluster CA, custom TLS certificates, and ACME automation.
- **Proxmox VE Linux Containers (`pct`) — Unprivileged vs Privileged**:
  `https://pve.proxmox.com/pve-docs/chapter-pct.html`
  Covers user-namespace UID/GID mapping (`unprivileged: 1`) and host-escape blast radius of privileged containers.
- **Proxmox VE Package Repositories**:
  `https://pve.proxmox.com/pve-docs/chapter-sysadmin.html#sysadmin_package_repositories`
  Covers `pve-enterprise` (subscription-gated) vs `pve-no-subscription` and avoiding broken 401 update states.
