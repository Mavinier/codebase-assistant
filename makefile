.PHONY: test lint format format-check quality fix test-integration
COMPOSE_TEST = docker compose -f compose.test.yaml

test:
	uv run pytest tests/unit

lint:
	uv run ruff check .

format:
	uv run ruff format .

fix:
	uv run ruff check . --fix
	uv run ruff format .

format-check:
	uv run ruff format --check .

quality: lint format-check test

tidy: format fix quality

test-integration:
	test -f .env.test \
		&& $(COMPOSE_TEST) up -d --wait \
		&& uv run --env-file .env.test alembic -x target=test upgrade head \
		&& uv run --env-file .env.test pytest tests/integration; \
		status=$$?; \
		$(COMPOSE_TEST) down -v; \
		exit $$status

test-integration-local:
	test -f .env.test \
		&& uv run --env-file .env.test alembic -x target=test upgrade head \
		&& uv run --env-file .env.test pytest tests/integration; \
		status=$$?; \
		exit $$status
