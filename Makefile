.PHONY: up down logs ps test lint seed smoke chaos

up:
	@test -f .env || cp .env.example .env
	docker compose up -d --build

down:
	docker compose down -v

ps:
	docker compose ps

logs:
	docker compose logs -f --tail=100

seed:
	python scripts/seed.py

smoke:
	bash scripts/smoke_test.sh

chaos:
	bash scripts/chaos.sh

lint:
	ruff check services/ scripts/

test:
	pytest services/ -v
