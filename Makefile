VENV := .venv

.PHONY: all setup lint format format-check test clean

all: lint format-check test

PYTHON_VERSION ?= 3.14

$(VENV)/.installed: requirements_test.txt
	uv venv --allow-existing --python $(PYTHON_VERSION) $(VENV)
	uv pip install --python $(VENV) --quiet -r requirements_test.txt
	touch $@

setup: $(VENV)/.installed

lint: setup
	$(VENV)/bin/ruff check .

format-check: setup
	$(VENV)/bin/ruff format --check .

format: setup
	$(VENV)/bin/ruff format .

test: setup
	$(VENV)/bin/pytest

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache __pycache__
