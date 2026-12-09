.PHONY: install run test

install:
	pip install -r requirements-dev.txt

run:
	python -m apps.quiz

test:
	python -m pytest tests/ -q
