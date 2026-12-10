# Secure Multi-Tenant Healthcare Management System

## Phase 1, Milestone 1

This milestone contains only the Flask application factory, SQLAlchemy model foundation, and initial Alembic migration for the approved database entities. Authentication, API endpoints, AI tools, triage, and frontend functionality are intentionally not implemented here.

## Setup

1. Create or activate the project virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and replace every placeholder with local values. Do not commit `.env`.
4. Create an empty PostgreSQL database and user matching `DATABASE_URL`.

## Migration commands

```text
flask --app app:create_app db upgrade
flask --app app:create_app db downgrade base
```

The migration requires `DATABASE_URL` and `SECRET_KEY` to be present in the environment or `.env`. It creates the Phase 1 schema only.

## Tests

PostgreSQL is required for the integration tests because they exercise composite foreign keys, partial unique indexes, and PostgreSQL-specific behavior.

```text
python -m pytest -q
```

Tests are skipped when `DATABASE_URL` is not configured. Test results must be recorded from actual execution; this document does not claim any result.
