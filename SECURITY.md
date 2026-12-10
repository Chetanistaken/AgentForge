
# Security Policy

## Overview

Security is an important consideration in AgentForge.

AgentForge includes foundational security mechanisms such as permission management, execution policies, approval workflows, audit logging, and controlled tool execution.

However, AgentForge is currently under active development and should not yet be considered fully production-hardened.

## Supported Versions

Security updates are intended for the latest maintained version.

| Version | Supported |
|---|---|
| 0.1.x | Yes |
| Below 0.1.0 | No |

## Reporting a Vulnerability

If you discover a security vulnerability in AgentForge, please report it responsibly.

**Please do not disclose security vulnerabilities through public GitHub issues.**

Instead:

1. Visit the [AgentForge repository](https://github.com/Chetanistaken/AgentForge).
2. Check whether private vulnerability reporting is enabled under the repository's Security tab.
3. If available, submit a private vulnerability report.
4. Otherwise, contact the repository maintainer privately through GitHub.

When reporting a vulnerability, include:

- A clear description of the vulnerability.
- The affected component or module.
- Steps to reproduce the issue.
- Potential security impact.
- Suggested mitigation, if known.

Please avoid including real API keys, passwords, personal information, or other sensitive data in reports.

## Security Areas

The following areas deserve particular attention:

### 1. Tool Execution

AgentForge provides centralized tool execution with permission checks, policies, approval workflows, and audit logging.

Applications should:

- Follow the principle of least privilege.
- Explicitly configure tool permissions.
- Require approval for sensitive operations.
- Review execution audit logs.

### 2. Filesystem Access

Filesystem operations should remain restricted to authorized workspace locations.

Applications should review path validation, symbolic links, file permissions, and deployment-specific filesystem restrictions.

### 3. HTTP and Network Access

HTTP operations can introduce server-side request forgery (SSRF) and other network security risks.

Applications should:

- Restrict access to trusted destinations.
- Validate URLs and redirects.
- Apply network-level restrictions.
- Avoid exposing internal services.
- Review DNS resolution and private network access controls.

### 4. Memory and User Isolation

AgentForge supports conversation-scoped and owner-scoped memory.

Applications must:

- Authenticate users independently.
- Supply trusted user IDs from the authentication layer.
- Prevent users from selecting or impersonating another user's owner ID.
- Protect persistent memory files.
- Treat retrieved memory as untrusted contextual information.

AgentForge does not independently authenticate users.

### 5. LLM Providers and Credentials

Applications should:

- Store API credentials in environment variables or secure secret managers.
- Never commit API keys to source control.
- Avoid logging sensitive prompts, credentials, or provider responses.
- Review the data-handling policies of external LLM providers.

### 6. Memory and Prompt Injection

Memory contents and external tool outputs must be treated as untrusted input.

Applications should not allow retrieved memory or external content to override system instructions, permissions, or security policies.

## Security Limitations

AgentForge is an actively developed framework.

Its current security mechanisms provide a foundation, not a guarantee of protection against every attack.

Before production deployment, applications should conduct their own security assessment, threat modeling, penetration testing, and infrastructure review.

## Responsible Disclosure

We appreciate responsible security research and reports that help improve AgentForge.

Please allow the maintainer reasonable time to investigate and address reported vulnerabilities before publicly disclosing them.
