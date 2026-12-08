
# Approva

**Approval workflows for teams — secure, auditable, and API-first.**

Approva is a full-stack approval management application for expense, leave, and purchase requests. It includes a FastAPI backend, React dashboard, PostgreSQL support, JWT authentication, role-based access control, sequential approval steps, audit events, database migrations, Docker deployment, automated tests, and operational documentation.

## Product capabilities

- User login with signed JWT access tokens and scrypt password hashing
- Roles: `requester`, `approver`, and `admin`
- Create and track expense, leave, and purchase requests
- Sequential approval chains; only the active approver can decide
- Approve/reject decisions with an immutable audit trail
- Request visibility limited to owners, assigned approvers, and admins
- PostgreSQL as the recommended production database; SQLite for local development
- Alembic schema migrations
- Health and readiness endpoints
- Configurable CORS, token lifetime, and trusted environment settings
- React dashboard with login, request creation, filtering, and decisions
- Docker Compose deployment with PostgreSQL
- Unit/API tests and a concurrent load-test utility

## Architecture

```text
Browser (React + Vite)
        |
        | HTTPS + Bearer JWT
        v
FastAPI application
  | auth / RBAC / workflow rules
  | Pydantic validation
  v
SQLAlchemy ORM
        |
        v
PostgreSQL  (SQLite supported for local development)

Alembic manages schema changes.
Audit events are committed with each workflow transition.
```

## Quick start — local development

Requirements: Python 3.11+, Node.js 20+, npm.

### 1. Backend

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python scripts/create_user.py --username admin --email admin@example.com --role admin
uvicorn app.main:app --reload
```

On Windows, copy `.env.example` to `.env` manually if `cp` is unavailable.

### 2. Frontend

```bash
cd web
npm install
npm run dev
```

Set `VITE_API_URL=http://127.0.0.1:8000` in `web/.env.local` if the API is not at the default URL. Open the Vite URL and sign in with the account created above.

### 3. Create users

Use the management script for each user. It prompts securely for a password.

```bash
python scripts/create_user.py --username maya --email maya@example.com --role requester
python scripts/create_user.py --username arun --email arun@example.com --role approver
```

## Docker deployment

1. Copy `.env.production.example` to `.env` for Docker deployment. For local development, use `.env.example`.
2. Set a long random `SECRET_KEY` and strong `POSTGRES_PASSWORD`.
3. Set `CORS_ORIGINS` to the exact frontend origin(s), and set `POSTGRES_PASSWORD`.
4. Run:

```bash
docker compose up --build -d
docker compose exec api alembic upgrade head
docker compose exec api python scripts/create_user.py --username admin --email admin@example.com --role admin
```

The web dashboard is served on port 8080 and proxies API traffic internally. The API is bound to localhost port 8000 for local administration. Put a TLS-terminating reverse proxy (for example Caddy, Nginx, or a managed ingress) in front of port 8080. Do not expose PostgreSQL publicly.

## Configuration

See `.env.example`. Important settings:

| Variable | Purpose |
|---|---|
| `APP_ENV` | `development` or `production` |
| `SECRET_KEY` | JWT signing secret; use a unique random value |
| `DATABASE_URL` | PostgreSQL or SQLite SQLAlchemy URL |
| `ACCESS_TOKEN_MINUTES` | Access token lifetime |
| `CORS_ORIGINS` | Comma-separated exact browser origins |
| `COOKIE_SECURE` | Reserved for secure cookie-based deployments; API currently uses bearer tokens |

The app refuses to start in production mode with the example/weak secret.

## Tests and quality checks

```bash
pytest -q
ruff check .
```

For a local API load check:

```bash
python scripts/load_test.py --url http://127.0.0.1:8000 --users 10 --requests 100
```

The script exercises the health endpoint. For capacity planning, benchmark realistic authenticated list/create/decision workloads against PostgreSQL on the intended deployment size.

## API overview

- `POST /auth/login`
- `GET /auth/me`
- `GET /health`
- `GET /ready`
- `GET /requests`
- `POST /requests`
- `GET /requests/{request_id}`
- `POST /requests/{request_id}/decision`
- `GET /requests/{request_id}/audit`

Interactive API documentation is available at `/docs` in development. In production, set `DOCS_ENABLED=false` if public API docs are not desired.

## Security notes

- Passwords are hashed with scrypt; plaintext passwords are never stored.
- Access tokens are signed JWTs and have a configurable short lifetime.
- Authorization is enforced server-side on every protected route.
- Input is validated and bounded.
- CORS is allowlist-based.
- Database credentials and signing keys are supplied through environment variables.
- Decisions use database transactions and row-level locking on PostgreSQL.
- Audit events record request creation and approval decisions.

Before a public production launch, also configure HTTPS, backups and restore drills, monitoring/alerting, log retention, dependency scanning, secret rotation, a managed database, and a security review. Add refresh-token rotation or an external OIDC provider if long-lived sessions are required.

## Scope and limitations

This is a portfolio-grade production-oriented application, not a compliance-certified product. Email notifications, SSO/OIDC, file attachments, multi-tenant organizations, advanced policy builders, and a formal migration/rollback runbook are future enhancements.
