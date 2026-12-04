---
name: tls-http-surface-audit
description: >-
  Perform a strictly passive, non-exploitative audit of TLS posture,
  certificates, HTTP security headers, cookie/CORS settings, and
  socket-to-edge reverse-proxy exposure on authorized targets. Use when
  verifying public HTTPS endpoints, proxy headers, or host-to-edge exposure
  diffs before or after hardening. Do not use for active exploitation,
  fuzzing, brute-forcing, or unauthorized target scanning.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [tls, https, security-headers, cors, cookies, reverse-proxy, audit, owasp]
---

# TLS & HTTP Surface Audit

Execute a deterministic, **strictly passive** audit of TLS endpoints, HTTP response headers, cookie/CORS policies, and host-to-edge socket exposure on explicitly authorized targets.

## Guardrails & Authorization

- **Authorized targets only:** Confirm written scope, target hostnames, and ports before issuing any probe.
- **Strictly passive:** Read-only protocol handshakes, header fetches, and local socket/config inspection only. **Never** run fuzzers, path/credential brute-forcers, load generators, or exploit payloads.
- **Public edge first:** Measure the external DNS/CDN/reverse-proxy endpoint (`<host>` or RFC 5737 test IP `203.0.113.10`) alongside host sockets—never rely solely on `127.0.0.1` upstream checks.

## 1. Target & Edge Topology Inventory

1. Record every in-scope FQDN, TLS port, CDN/WAF/tunnel layer (`cloudflared`, load balancer, Nginx, Caddy, Traefik, HAProxy), and origin IP.
2. Map expected public ports (`80/tcp`, `443/tcp`) vs internal-only admin/app ports (e.g., `127.0.0.1:8080`, `::1:3000`).
3. Verify HTTP-to-HTTPS redirect behavior (`curl -sSI -o /dev/null -w '%{http_code} %{redirect_url}\n' http://<host>/`) expects `301`/`308` to `https://<host>/`.

## 2. Passive TLS, Certificate & Cipher Checks

1. Run a passive protocol, cipher, and certificate audit with `testssl.sh` (non-intrusive JSON export for deterministic diffing):
   ```bash
   testssl.sh --quiet --jsonfile tls-audit.json https://<host>:443
   ```
   Use `--sneaky` or `--fast` when minimizing probe footprint on rate-limited edges.
2. Verify certificate chain, SANs, expiry, ALPN, OCSP stapling, and TLS 1.2/1.3 negotiation with `openssl`:
   ```bash
   openssl s_client -connect <host>:443 -servername <host> -alpn h2,http/1.1 -status </dev/null 2>/dev/null \
     | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
   openssl s_client -connect <host>:443 -servername <host> -tls1_2 </dev/null 2>/dev/null | grep -E 'Protocol|Cipher'
   openssl s_client -connect <host>:443 -servername <host> -tls1_3 </dev/null 2>/dev/null | grep -E 'Protocol|Cipher'
   ```
   (Confirm full intermediate chain with `-showcerts` and check `OCSP Response Status` in the `-status` output.)
3. Flag findings against TLSRef Intermediate/Modern baselines: TLS 1.0/1.1 enabled, weak/non-PFS/CBC ciphers, expired/self-signed public certs, missing intermediate chain, or hostname/SAN mismatch.

## 3. Passive HTTP Headers, Cookies & CORS Inspection

1. Capture response headers passively without following redirects (`curl -sSI`) and on key app/API paths:
   ```bash
   curl -sSI https://<host>/
   ```
2. Verify presence and values of core OWASP security headers:
   - `Strict-Transport-Security`: e.g., `max-age=31536000` (stage before adding `includeSubDomains`; defer `preload`).
   - `Content-Security-Policy`: avoid `unsafe-inline` / `unsafe-eval` / `*` script sources; prefer `object-src 'none'` and `frame-ancestors` (pair with `X-Frame-Options: DENY` or `SAMEORIGIN` for legacy fallback).
   - `X-Content-Type-Options: nosniff`
   - `Referrer-Policy`: `strict-origin-when-cross-origin` or `no-referrer`
   - `Permissions-Policy`: deny unused hardware/sensors (e.g., `camera=(), microphone=(), geolocation=()`)
   - **Banner hygiene:** Flag detailed `Server` versions, `X-Powered-By`, or `X-AspNet-Version` leakage.
3. Inspect `Set-Cookie` attributes on auth/session responses: require `Secure`, `HttpOnly`, and `SameSite=Lax` or `SameSite=Strict` (`SameSite=None` must pair with `Secure`).
4. Check CORS policy passively with an untrusted `Origin` header (and preflight `OPTIONS` if needed):
   ```bash
   curl -sSI -H "Origin: https://untrusted.example" https://<host>/api/
   curl -sSI -X OPTIONS -H "Origin: https://untrusted.example" \
     -H "Access-Control-Request-Method: POST" https://<host>/api/
   ```
   Flag `Access-Control-Allow-Origin: *` or arbitrary `Origin` reflection paired with `Access-Control-Allow-Credentials: true`, and verify `Vary: Origin` is present whenever dynamic origins are allowed.

## 4. Internal Socket-to-Edge Exposure Diff

1. On the origin host (read-only), inspect listening sockets, active packet filters, and reverse-proxy bindings:
   ```bash
   ss -tulnp
   nft list ruleset 2>/dev/null || { iptables -S 2>/dev/null; ip6tables -S 2>/dev/null; }
   ufw status verbose 2>/dev/null || true
   ```
2. Diff internal bindings against the intended public edge:
   - Flag upstream app/admin ports bound to `0.0.0.0:<port>` or `[::]:<port>` without host firewall blocks—attackers reaching `<target-ip>:<port>` bypass the reverse proxy, TLS, and WAF.
   - Verify IPv4/IPv6 firewall parity so `[::]` listeners do not leak past IPv4-only rules.
   - Check reverse-proxy and tunnel configs (`/etc/nginx/`, `/etc/caddy/`, `/etc/traefik/`, `/etc/haproxy/`, `cloudflared` ingress) for duplicate header injection, unauthenticated HTTP vhosts, or stale upstream targets.

## 5. Severity Rubric & Staged Remediation Gate

- **Critical:** Expired/invalid public cert; plaintext admin/app port directly exposed past proxy; reflected `Origin` or `*` with `Access-Control-Allow-Credentials: true`; session cookies lacking `Secure` over HTTP.
- **High:** TLS 1.0/1.1 or weak non-PFS ciphers; missing HTTP->HTTPS redirect; missing HSTS; missing `HttpOnly`/`SameSite` on session cookies; IPv6 firewall bypass on backend ports.
- **Medium:** Missing or overly permissive `CSP`, `X-Content-Type-Options`, `Referrer-Policy`, or `Permissions-Policy`; duplicate conflicting proxy headers; verbose `Server`/`X-Powered-By` banners.
- **Low:** Missing OCSP stapling or minor TLS 1.2 cipher ordering refinements.

**Staged Remediation & Re-Verification Gate:**
1. Back up target proxy/firewall files before editing and validate config syntax (`nginx -t`, `caddy validate`, `haproxy -c -f`, `nft -c -f`).
2. Stage `Content-Security-Policy-Report-Only` before enforcing strict `CSP` on complex apps, and roll out HSTS conservatively (`max-age=300` -> `31536000`) before enabling `includeSubDomains` or `preload`.
3. Confirm with the operator before modifying live proxy/firewall rules, then re-run `testssl.sh --jsonfile`, `curl -sSI`, and `ss -tulnp` against the **public edge** and host to verify the fix.

## Failure Modes to Avoid

- **Testing `127.0.0.1` instead of the public edge:** Misses CDN/LB TLS termination, real certificate chains, and edge-rewritten headers.
- **Enabling HSTS `preload` prematurely:** Locks browsers out of any HTTP-only subdomain until removed from browser preload lists.
- **Permissive credentialed CORS:** Reflecting untrusted `Origin` values or pairing `*` with `Access-Control-Allow-Credentials: true` enables cross-origin data theft.
- **Ignoring `[::]` IPv6 listeners or double headers:** IPv6 sockets bypass IPv4-only rules, and setting security headers at both app and proxy creates conflicting policies.
- **Crossing into active scanning:** Never run directory brute-forcers, fuzzers, or exploit tools under a passive surface audit.

See [references/sources.md](references/sources.md) for primary specifications and guidance.
