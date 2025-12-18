.PHONY: install test run docker-up

install:
	poetry install

test:
	poetry run pytest

run:
	poetry run uvicorn src.main:app --reload

docker-up:
	docker-compose up -d