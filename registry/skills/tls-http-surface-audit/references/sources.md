# Primary Sources & Reference Notes

Retrieval date: `2026-12-03`

## 1. TLS Protocol & Server Configuration Standards

- **RFC 8446 — The Transport Layer Security (TLS) Protocol Version 1.3** (IETF):
  `https://www.rfc-editor.org/info/rfc8446`
  Canonical specification for TLS 1.3 handshake, AEAD-only cipher suites, forward secrecy, and removal of legacy weak primitives.
- **TLSRef Server-Side TLS Guidelines & Configurator** (community successor to retired MozillaWiki `Server_Side_TLS`):
  `https://docs.tlsref.org/`
  `https://configurator.tlsref.org/`
  Defines the **Modern** (TLS 1.3-only) and **Intermediate** (TLS 1.2 + TLS 1.3 with forward-secret AEAD suites) server profiles across Nginx, Apache, HAProxy, and Caddy.
- **`testssl.sh` Official Documentation & CLI Reference**:
  `https://github.com/drwetter/testssl.sh`
  Primary reference for passive TLS/cipher/certificate enumeration and machine-readable `--jsonfile` / `--json-pretty` output.

## 2. HTTP Semantics, Security Headers, Cookies & CORS

- **RFC 9110 — HTTP Semantics** (IETF):
  `https://www.rfc-editor.org/info/rfc9110`
  Authoritative specification for HTTP methods, status codes, redirect semantics, and header field parsing across HTTP/1.1, HTTP/2, and HTTP/3.
- **RFC 6797 — HTTP Strict Transport Security (HSTS)** (IETF):
  `https://www.rfc-editor.org/info/rfc6797`
  Defines `Strict-Transport-Security`, `max-age`, `includeSubDomains`, and browser HTTPS enforcement behavior.
- **OWASP Secure Headers Project (OSHP)**:
  `https://owasp.org/www-project-secure-headers/`
  `https://github.com/owasp/secure-headers-project`
  Maintains recommended values, deprecation guidance, and server configuration examples for `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, and header-leakage hygiene.
- **MDN Web Docs — HTTP Security Headers, Cookies & CORS**:
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers`
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Strict-Transport-Security`
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP`
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS`
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie`
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Content-Type-Options`
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Referrer-Policy`
  `https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Permissions-Policy`
  Browser compatibility and directive behavior for CSP, HSTS, `Set-Cookie` (`Secure`, `HttpOnly`, `SameSite`), and credentialed CORS constraints.
