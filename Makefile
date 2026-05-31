.PHONY: install test coverage lint format check clean

install:
	pip install -e ".[dev]"

test:
	pytest tests/ -v

coverage:
	pytest tests/ --cov=src/latex_tools --cov-report=term-missing

lint:
	ruff check src/ tests/

format:
	black src/ tests/

check: lint format-check
	ruff check src/ tests/
	mypy src/

format-check:
	black --check src/ tests/

clean:
	rm -rf build/ dist/ *.egg-info .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true