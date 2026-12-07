.PHONY: up down logs test

up:
	docker compose up --build -d
	@echo "Running at http://localhost:8000"

down:
	docker compose down

logs:
	docker compose logs -f

test:
	python3 -m venv .venv
	.venv/bin/pip install -q -r requirements.txt pytest
	.venv/bin/pytest -q