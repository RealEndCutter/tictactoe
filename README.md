# Tic-Tac-Toe

A browser game built with React, Flask, and PostgreSQL.

## Build and run with Docker Compose

Requires Bash and OpenSSL. Keep your existing `.env` if you already have a database.

```sh
./scripts/init-env.sh
docker compose up -d --build
```

Open http://localhost:8000. Compose runs Alembic and creates the computer account before startup.

## Local development

Use Node.js 24, Python 3.13 in a virtual environment and PostgreSQL 17.
Export `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD`.

```sh
npm --prefix src/frontend ci
npm --prefix src/frontend run build
python -m pip install -r requirements-dev.txt
export JWT_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
PYTHONPATH=src python -m backend.datasource.init_db
python src/backend/main.py
```

Open http://localhost:5000.

Run `pytest` with a test database. Without `POSTGRES_DB`, database tests are skipped.
Create migrations with `alembic -c src/backend/alembic.ini revision --autogenerate -m "description"`.
Review the revision, then rerun `init_db`. Keep `001_initial.sql` unchanged.

## GitHub Actions

- **CI** runs lint, TypeScript checks, backend tests and migration tests on pushes to `main` and pull requests targeting `main` or `develop`.
- **CD** deploys an existing image. Publish `ghcr.io/<owner>/<repo>:v1.0.1` separately before pushing the matching Git tag, or select **Actions → CD → Run workflow** and enter an existing version.

Optional VPS deployment:

1. Install Docker Compose and curl on the Linux server. Place the generated `.env` in `~/tictactoe/` and run `docker login ghcr.io` for private images.
2. Set `SSH_HOST`, `SSH_USER`, `SSH_PRIVATE_KEY` and `SSH_KNOWN_HOSTS` as `production` environment secrets. Use a verified SSH host key.
3. Set the repository variable `DEPLOY_ENABLED=true`. Each release saves a PostgreSQL dump in `~/tictactoe/backups/` before migration.

GitHub Actions runs [Docker Compose over SSH](scripts/deploy.sh). The VPS keeps the active image, two previous releases and seven backups. After a successful tag deployment, GHCR keeps the deployed version and four other recent releases. Cleanup requires Admin access to the package.
