# Deployment guide

1. Provision PostgreSQL and a secret manager.
2. Configure `.env` or platform environment variables.
3. Set `APP_ENV=production`, a unique `SECRET_KEY` (32+ random characters), a PostgreSQL `DATABASE_URL`, and exact `CORS_ORIGINS`.
4. Build and deploy the API container.
5. Run `alembic upgrade head` as a release job before serving traffic.
6. Create the initial admin using `scripts/create_user.py` in a controlled environment.
7. Deploy the static frontend with `VITE_API_URL` pointing to the HTTPS API.
8. Put the API behind TLS and restrict database ingress.
9. Verify `/health`, `/ready`, login, and one complete approval workflow.
10. Configure monitoring, backups, alerts, and rollback procedures.

Do not commit `.env`, credentials, production database URLs, or signing keys.


## Bundled web container

Docker Compose also builds the React static site and serves it through Nginx on port `8080`. The Nginx container proxies API paths to the internal API service, adds baseline browser security headers, and applies a basic per-IP login request limit. Put a TLS proxy or managed HTTPS ingress in front of port 8080; do not expose the app over plain HTTP to the public internet.
