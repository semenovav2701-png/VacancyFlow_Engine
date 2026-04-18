.PHONY: install build lint project

VENV = .venv

install:
	uv venv
	uv pip install -e .
	@echo "✅ Готово"

build:
	uv build

lint:
	uv pip install ruff black
	uv run ruff check src/
	uv run black src/

project:
	uv run src/main.py
