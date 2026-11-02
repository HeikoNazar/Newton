# Targets: make build | make test | make run | make clean
# Override examples:  make run PORT=4000
# ---------------------------------------------------------------------------

.PHONY: build test run clean help

PORT ?= 5000
VENV := .venv
PYTHON := $(VENV)/bin/python

help:
	@echo "Code Checker - Makefile"
	@echo "  make build   create virtualenv and install dependencies"
	@echo "  make test    run the pytest suite (fails if any test fails)"
	@echo "  make run     start the Flask web app"
	@echo "  make clean   remove generated files"
	@echo "Current PORT default: $(PORT)"

# Re-installs only when requirements.txt changes
$(VENV)/.installed: requirements.txt
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt
	touch $@

build: $(VENV)/.installed

test: build
	$(PYTHON) -m pytest -v

run: build
	PORT=$(PORT) $(PYTHON) app.py

clean:
	rm -rf $(VENV) __pycache__ */__pycache__ .pytest_cache htmlcov .coverage
	find uploads -type f ! -name .gitkeep -delete 2>/dev/null || true
	# Week 9+: docker compose down -v