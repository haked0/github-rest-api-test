.PHONY: up down test test-unit test-integration test-integration-clean

up:
	docker compose up -d postgres postgres_test

down:
	docker compose down

test:
	poetry run pytest -q

test-unit:
	poetry run pytest -q -m "not integration"

test-integration:
	docker compose up -d postgres_test
	poetry run pytest -q -m integration

test-integration-clean:
	docker compose up -d postgres_test
	poetry run pytest -q -m integration
	docker compose stop postgres_test
