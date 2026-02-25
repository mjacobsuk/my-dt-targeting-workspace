# Makefile for DT Targeting Workspace

.PHONY: help install install-py install-js test test-py test-js lint lint-py lint-js format clean

help:
	@echo "Available commands:"
	@echo "  make install      - Install all dependencies"
	@echo "  make install-py   - Install Python dependencies"
	@echo "  make install-js   - Install Node.js dependencies"
	@echo "  make test         - Run all tests"
	@echo "  make test-py      - Run Python tests"
	@echo "  make test-js      - Run JavaScript tests"
	@echo "  make lint         - Run all linters"
	@echo "  make lint-py      - Run Python linters"
	@echo "  make lint-js      - Run JavaScript linters"
	@echo "  make format       - Format all code"
	@echo "  make clean        - Clean build artifacts"

# Installation
install: install-py install-js

install-py:
	python3 -m pip install -r requirements.txt

install-js:
	npm install

# Testing
test: test-py test-js

test-py:
	pytest

test-js:
	npm test

# Linting
lint: lint-py lint-js

lint-py:
	flake8 src/ tests/
	mypy src/

lint-js:
	npm run lint

# Formatting
format:
	black src/ tests/
	npm run format

# Cleaning
clean:
	rm -rf __pycache__ .pytest_cache .coverage htmlcov
	rm -rf node_modules
	rm -rf dist build *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
