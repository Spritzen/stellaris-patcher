# Day-to-day commands. `make check` must pass before a change is done.

PY := python3
export PYTHONPATH := src

.PHONY: check lint format test docs check-install

check: lint test docs  ## Lint, type-check, test and check doc links

lint:           ## Ruff (lint + format check) and mypy
	ruff check .
	ruff format --check .
	mypy

format:         ## Fix formatting and safe lint issues
	ruff format .
	ruff check --fix .

test:           ## Run the tests
	$(PY) -m pytest

check-install:  ## Check the fixes and merge rules against the installed game and mods
	$(PY) -m pytest -m check_install

docs:           ## Check that every link in the docs resolves
	$(PY) tools/check_links.py
