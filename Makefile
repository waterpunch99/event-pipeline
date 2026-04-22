.PHONY: up down logs rebuild clean

up:
	docker compose --env-file .env up --build

down:
	docker compose down

logs:
	docker compose logs -f

rebuild:
	docker compose --env-file .env up --build --force-recreate

clean:
	docker compose down -v