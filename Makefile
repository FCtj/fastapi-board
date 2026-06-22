up:
	docker compose up --build -d

up-prod-like:
	docker compose -f docker-compose.yml up --build -d

down:
	docker compose down

logs:
	docker compose logs -f

ps:
	docker compose ps

shell:
	docker compose exec web bash

db:
	docker exec -it fastapi-board-db psql -U postgres -d fastapi_board

migrate:
	docker compose exec web alembic upgrade head

revision:
	docker compose exec web alembic revision --autogenerate -m "$(m)"

test:
	docker compose exec web pytest -m "not integration" -v

test-integration:
	docker compose exec web pytest -m integration -v

test-all:
	docker compose exec web pytest -v

coverage:
	docker compose exec web pytest --cov=app --cov-report=term-missing