# Security checklist

## Implemented in this repository
- scrypt password hashing
- Signed JWT bearer access tokens with expiry
- Role checks and resource-level visibility checks
- Request validation and bounded input sizes
- Explicit CORS origin allowlist
- Production startup check for weak signing secret
- No default demo users or default production passwords
- Secrets loaded from environment configuration
- PostgreSQL row locking for approval decisions
- Audit events committed in the same transaction as state changes

## Required before a real public deployment
- Use HTTPS only; terminate TLS at a trusted reverse proxy or ingress
- Generate and store `SECRET_KEY` in a secrets manager
- Use a dedicated database user with least privilege
- Restrict database network access and enable encrypted connections
- Configure backups and test restoration
- Add monitoring, alerting, and centralized log retention
- Run dependency, container, and application security scans
- Review token storage and XSS posture for the chosen frontend hosting model
- Add rate limiting and account lockout at the edge or application layer
- Conduct an independent security review and threat model
- Decide data retention, privacy, and audit-log retention policies

JWT access tokens are short-lived but do not currently support refresh-token rotation or server-side revocation. For higher assurance, integrate an OIDC provider and use its session/token lifecycle.
