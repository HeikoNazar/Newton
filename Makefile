.PHONY: build test run clean help

build:
	docker compose build

test: build
	docker compose run --rm api pytest -v

run:
	docker compose up

clean:
	docker compose down -v
	rm -rf .venv __pycache__ */__pycache__ .pytest_cache
