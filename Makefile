.PHONY: run install test

run:
	uv run python main.py

install:
	uv sync
	uv run pyinstaller --clean --noconfirm screenshot-saver.spec
	bash scripts/install-local.sh

test:
	uv run pytest -q
