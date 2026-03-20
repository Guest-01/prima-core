.PHONY: dev-up dev-down dev-logs build run stop clean

dev-up:
	docker compose -f docker-compose.dev.yml up --build -d

dev-down:
	docker compose -f docker-compose.dev.yml down

dev-logs:
	docker compose -f docker-compose.dev.yml logs -f

build:
	docker build -t prima-core .

run:
	docker run -d --name prima-core -p 8000:8000 prima-core

stop:
	docker stop prima-core && docker rm prima-core

clean:
	docker compose -f docker-compose.dev.yml down -v --rmi local
