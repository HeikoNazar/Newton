
# Code Checker - Cross-platform Makefile
# Works with GNU Make on Windows, macOS and Linux.

.PHONY: build test run clean help

IMAGE ?= newton
PORT ?= 5000

help:
	@echo "Code Checker"
	@echo "  make build   Build Docker image"
	@echo "  make test    Run pytest suite"
	@echo "  make run     Start Flask application"
	@echo "  make clean   Remove generated files"

build:
	docker build -t $(IMAGE) .

test:
	docker run --rm $(IMAGE) python -m pytest -q

run:
	@echo "Application: http://localhost:$(PORT)/"
	docker run --rm -p $(PORT):5000 $(IMAGE)


clean:
	python -c "import shutil; shutil.rmtree('instance', ignore_errors=True); [shutil.rmtree(p, ignore_errors=True) for p in __import__('pathlib').Path('.').rglob('__pycache__')]"
