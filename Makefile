.PHONY: install install-dev test lint format clean help

help:
	@echo "K8s Template Engine - Makefile Commands"
	@echo ""
	@echo "Usage:"
	@echo "  make install       Install package"
	@echo "  make install-dev   Install package with development dependencies"
	@echo "  make test          Run tests"
	@echo "  make test-cov      Run tests with coverage"
	@echo "  make lint          Run linters (mypy, ruff)"
	@echo "  make format        Format code (black)"
	@echo "  make clean         Clean build artifacts"
	@echo "  make export-schema Export JSON Schema"
	@echo "  make example-dev   Generate example manifests for dev"
	@echo "  make example-prod  Generate example manifests for prod"

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

test:
	pytest tests/

test-cov:
	pytest tests/ --cov=src/k8s_template_engine --cov-report=html --cov-report=term

lint:
	mypy src/
	ruff check src/ tests/

format:
	black src/ tests/
	ruff check --fix src/ tests/

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

export-schema:
	k8s-template export-schema -o .

example-dev:
	k8s-template generate examples/simple-api.microservice.yaml -e dev -o manifests/dev

example-prod:
	k8s-template generate examples/simple-api.microservice.yaml -e prod -o manifests/prod

example-advanced:
	k8s-template generate examples/advanced-api.microservice.yaml -e prod -o manifests/advanced

validate-examples:
	k8s-template validate examples/simple-api.microservice.yaml
	k8s-template validate examples/advanced-api.microservice.yaml
