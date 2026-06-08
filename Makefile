.PHONY: install dev test lint format db-up db-down db-init

install:
	pip install -e ".[dev]"

dev:
	uvicorn cobranzas.main:app --reload --port 8080

test:
	pytest -v

lint:
	ruff check src tests scripts

format:
	ruff format src tests scripts

db-up:
	docker compose up -d postgres

db-down:
	docker compose down

db-init:
	python scripts/init_db.py
