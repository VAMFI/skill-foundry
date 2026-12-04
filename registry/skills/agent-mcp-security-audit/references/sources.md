# Primary Sources & Reference Notes

Retrieval date: `2026-12-03`

## 1. Model Context Protocol (MCP) Specifications & Security Guidance

- **MCP Authorization Specification (`2026-07-28`)**:
  `https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization`
  Normative OAuth 2.1 authorization requirements for MCP HTTP transports, including authorization server discovery, PKCE, scope challenge handling, and mandatory RFC 8707 `resource` parameter binding to the canonical server URI.
- **MCP Security Best Practices (`2026-07-28`)**:
  `https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices`
  Official threat and mitigation reference covering the Confused Deputy problem, token passthrough prohibition, SSRF, local MCP server compromise, `stdio` proxy risks, mix-up attacks, localhost redirect URI impersonation, and scope minimization.
- **MCP Tools Specification (`2026-07-28`)**:
  `https://modelcontextprotocol.io/specification/2026-07-28/server/tools`
  Defines `tools/list` schema structure (`name`, `description`, `inputSchema`, annotations) and security notes regarding untrusted tool metadata and human-in-the-loop review.
- **MCP Transports Specification (`2026-07-28`)**:
  `https://modelcontextprotocol.io/specification/2026-07-28/basic/transports`
  Defines local `stdio` and Streamable HTTP transport mechanics, loopback binding, and `Origin` header validation requirements.

## 2. OAuth 2.0 Audience Binding Standard

- **IETF RFC 8707 — Resource Indicators for OAuth 2.0**:
  `https://www.rfc-editor.org/info/rfc8707`
  Standards-track specification defining the `resource` request parameter so authorization servers mint audience-restricted (`aud`) access tokens bound to a specific target resource server.

## 3. OWASP GenAI & Agentic Security Standards

- **OWASP Top 10 for LLM Applications**:
  `https://genai.owasp.org/llm-top-10/`
  Baseline taxonomy for prompt injection, sensitive information disclosure, supply-chain vulnerabilities, and excessive agency in LLM-integrated systems.
- **OWASP Top 10 for Agentic Applications for 2026**:
  `https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/`
  Autonomous agent risk taxonomy (`ASI01`–`ASI10`) covering agent goal hijacking, tool misuse and exploitation, supply-chain compromise, and delegated credential abuse.
- **OWASP Practical Guide for Secure MCP Server Development**:
  `https://genai.owasp.org/resource/a-practical-guide-for-secure-mcp-server-development/`
  Engineering guidance on schema validation, least-privilege permissions, session isolation, and hardened MCP server deployment.
