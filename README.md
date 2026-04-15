# FoundEver Take-home Interview Assignment

This is an Interview Assignment task. You can find the instructions below.

A small app to store [GitHub](https://docs.github.com/en/rest?apiVersion=2022-11-28) user reactions.

## Prerequisites

- Install [Docker](https://docs.docker.com/engine/install/)
- Install Python 3.12+
- Install [Poetry](https://python-poetry.org/)

## Configuration

1. Copy `.env.example` to `.env`.
2. Update credentials in `.env` if needed.
3. Start databases with `make up` (or `docker compose up -d postgres postgres_test`).

Example `.env` values:

```
POSTGRES_USER=foundever
POSTGRES_PASSWORD=change-me
POSTGRES_DB=foundever_db
POSTGRES_TEST_DB=foundever_test_db
DATABASE_URL=postgresql+psycopg://foundever:change-me@localhost:5432/foundever_db
DATABASE_URL_TEST=postgresql+psycopg://foundever:change-me@localhost:5433/foundever_test_db
```

## Run App

- Run full stack in Docker: `docker compose up --build`
- Run API locally: `poetry run uvicorn src.app.app:app --reload --host 0.0.0.0 --port 8000`

## Tests

- Run all tests: `make test`
- Run only unit tests: `make test-unit`
- Run only integration tests (uses `postgres_test`): `make test-integration`
- Run integration tests and stop test DB afterward: `make test-integration-clean`

## Assignment details

Spend no more than 2-3 hours on this project. Your goal is to implement all the `Requirements`
and complete `Extra goals` that fit the time frame.

Address the TODOs listed in the codebase and address them.

Project and extra goals assessment is based on completeness, production-readiness, and code quality.

Feel free to set some additional extra goals to make this project better if you have extra time left.

### Requirements

- Add create/remove/update/delete endpoints for `User` model
- Use `PostgreSQL` configured in `docker-compose.yml` as a data store

### Extra goals

- database connection
- logging
- tests
- packaging for deployment

## Packaging for deployment

This project is packaged as a Docker image and can be deployed to any container platform.

- Build image locally: `docker compose build app`
- Run image locally: `docker compose up app`
- The container runs `uvicorn` on port `8000`
- Runtime configuration is provided via environment variables (`DATABASE_URL`, `DATABASE_URL_TEST`, etc.)
- For production, use a managed PostgreSQL instance and set `DATABASE_URL` accordingly

Suggested production hardening steps:

- Publish versioned images to a container registry (for example `:v1.0.0` and `:git-sha`)
- Run vulnerability scanning in CI before release
- Keep secrets outside the image (environment variables or secret manager)
- Add readiness/liveness checks in your orchestration platform

Good luck!