# Contributing to K8s Template Engine

Thank you for your interest in contributing to K8s Template Engine! This document provides guidelines and instructions for contributing.

## Development Setup

### Prerequisites

- Python 3.10 or higher
- pip
- git

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd k8s-template-engine
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install development dependencies:
```bash
make install-dev
# or
pip install -e ".[dev]"
```

## Development Workflow

### Running Tests

```bash
# Run all tests
make test

# Run tests with coverage
make test-cov

# Run specific test file
pytest tests/test_models.py

# Run specific test
pytest tests/test_models.py::test_resource_requirements
```

### Code Quality

We use several tools to maintain code quality:

#### Formatting

```bash
# Format code with black
make format
```

#### Linting

```bash
# Run all linters
make lint

# Run mypy for type checking
mypy src/

# Run ruff for linting
ruff check src/ tests/
```

#### Auto-fix

```bash
# Auto-fix linting issues
ruff check --fix src/ tests/
```

### Code Style

- Follow PEP 8 guidelines
- Use type hints for all function signatures
- Maximum line length: 100 characters
- Use descriptive variable and function names
- Write docstrings for all public modules, classes, and functions

### Example Docstring

```python
def generate_manifests(
    self,
    config: MicroserviceConfig,
    environment: Optional[str] = None,
) -> Dict[str, str]:
    """Generate Kubernetes manifests from configuration.

    Args:
        config: Microservice configuration
        environment: Optional environment name to apply overrides

    Returns:
        Dictionary mapping resource type to manifest content

    Raises:
        ValueError: If environment doesn't exist
    """
    pass
```

## Making Changes

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Your Changes

- Write clear, concise commit messages
- Add tests for new features
- Update documentation as needed
- Ensure all tests pass
- Run linters and formatters

### 3. Test Your Changes

```bash
# Run tests
make test

# Check code quality
make lint
make format
```

### 4. Commit Your Changes

```bash
git add .
git commit -m "feat: add new feature"
# or
git commit -m "fix: resolve bug in template engine"
```

Commit message format:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `test:` for test changes
- `refactor:` for code refactoring
- `chore:` for maintenance tasks

### 5. Submit a Pull Request

1. Push your branch to your fork
2. Open a pull request against the main branch
3. Describe your changes in the PR description
4. Link any related issues
5. Wait for review

## Adding New Features

### Adding a New Kubernetes Resource

1. Create a Jinja2 template in `src/k8s_template_engine/templates/`
2. Add a render method in `engine.py`
3. Update `generate_manifests()` to conditionally include the resource
4. Add Pydantic models if needed in `models.py`
5. Update documentation and examples
6. Add tests

Example:

```python
# In engine.py
def _render_configmap(self, config: MicroserviceConfig) -> str:
    """Render ConfigMap manifest."""
    template = self.jinja_env.get_template("configmap.yaml.j2")
    return template.render(config=config)

# In generate_manifests()
if config.spec.config_map.enabled:
    manifests["configmap"] = self._render_configmap(config)
```

### Adding New Configuration Options

1. Add Pydantic model in `models.py`
2. Update templates to use the new configuration
3. Add examples demonstrating the new option
4. Update README.md
5. Add tests

## Testing Guidelines

### Test Structure

```
tests/
├── __init__.py
├── test_models.py        # Pydantic model tests
├── test_engine.py        # Template engine tests
└── test_schema_export.py # Schema export tests
```

### Writing Tests

- Use descriptive test names: `test_feature_description`
- Use fixtures for common setup
- Test both success and failure cases
- Aim for high code coverage (>80%)

Example:

```python
def test_merge_environment_overrides():
    """Test merging environment-specific overrides."""
    # Arrange
    engine = TemplateEngine()
    config = create_sample_config()

    # Act
    merged = engine.merge_environment_overrides(config, "dev")

    # Assert
    assert merged.ha.replicas == 1
```

## Documentation

### Updating Documentation

- Update README.md for user-facing changes
- Add docstrings for new functions and classes
- Update examples if configuration schema changes
- Add inline comments for complex logic

### Documentation Structure

- README.md: User guide and quick start
- CONTRIBUTING.md: This file
- examples/: Example configuration files
- Inline docstrings: API documentation

## Release Process

1. Update version in `pyproject.toml`
2. Update CHANGELOG.md
3. Create a git tag
4. Build and publish to PyPI

## Questions?

If you have questions or need help:

1. Check existing issues and discussions
2. Open a new issue with your question
3. Be specific and provide context

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person
- Help others learn and grow

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
