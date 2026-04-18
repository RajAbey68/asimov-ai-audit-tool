# ASIMOV AI Audit Tool - Test Suite

This directory contains the test suite for the ASIMOV AI Governance Audit Tool.

## Structure

```
tests/
├── __init__.py           # Package initialization
├── conftest.py          # Pytest configuration and shared fixtures
├── test_config.py       # Configuration system tests
├── test_app_startup.py  # Application startup validation tests
└── test_app_basic.py    # Basic Flask app functionality tests
```

## Running Tests

### Run all tests
```bash
pytest
```

### Run with verbose output
```bash
pytest -v
```

### Run specific test file
```bash
pytest tests/test_config.py
```

### Run specific test class
```bash
pytest tests/test_config.py::TestBaseConfig
```

### Run specific test
```bash
pytest tests/test_config.py::TestBaseConfig::test_config_has_required_attributes
```

### Run tests with coverage report
```bash
pytest --cov=. --cov-report=html --cov-report=term-missing
```

### Run only fast tests (skip slow ones)
```bash
pytest -m "not slow"
```

### Run only security tests
```bash
pytest -m security
```

## Test Categories

Tests are marked with pytest markers for organization:

- **unit**: Unit tests for individual functions
- **integration**: Integration tests for multiple components
- **security**: Security-related tests
- **slow**: Tests that take a long time
- **skip**: Tests to skip for now

## Test Coverage Goals

Target: **80%+ code coverage**

Current coverage:
- Configuration module: ~95%
- Startup validation: ~85%
- Flask app structure: ~70%

View coverage report:
```bash
pytest --cov=. --cov-report=html
open htmlcov/index.html
```

## Fixtures

The `conftest.py` file provides shared fixtures:

### `temp_db`
Creates a temporary SQLite database file for testing.

```python
def test_something(temp_db):
    # Use temp_db path for testing
    assert os.path.exists(temp_db)
```

### `env_setup`
Sets up test environment variables.

```python
def test_something(env_setup):
    # FLASK_ENV, FLASK_DEBUG, FLASK_HOST, PORT, etc. are set
    assert os.environ['FLASK_ENV'] == 'testing'
```

### `app`
Creates a Flask app instance configured for testing.

```python
def test_something(app):
    assert app.config['TESTING'] == True
```

### `client`
Creates a test client for making HTTP requests.

```python
def test_something(client):
    response = client.get('/')
    assert response.status_code == 200
```

### `runner`
Creates a CLI test runner for testing Flask CLI commands.

```python
def test_something(runner):
    result = runner.invoke(app_cli_command)
    assert result.exit_code == 0
```

## Adding New Tests

1. Create a new test file: `test_module_name.py`
2. Import pytest and the modules to test
3. Create test classes and functions:
   ```python
   import pytest
   from module import function
   
   class TestFeature:
       def test_specific_behavior(self):
           assert function() == expected_value
   ```
4. Use fixtures from `conftest.py` as function parameters
5. Run `pytest` to verify tests pass

## Continuous Integration

Tests are automatically run by GitHub Actions on:
- Every push to the repository
- Every pull request

See `.github/workflows/tests.yml` for CI configuration.

## Troubleshooting

### Import errors
Make sure you're in the project root directory and the required packages are installed:
```bash
pip install -r requirements.txt
```

### Database errors
The test suite uses temporary in-memory or temporary file databases. Make sure `temp_db` fixture is used or database URI is set correctly.

### Environment variable issues
Use the `env_setup` or `monkeypatch` fixture to set environment variables for specific tests:
```python
def test_something(monkeypatch):
    monkeypatch.setenv('FLASK_ENV', 'production')
    # ... test code
```

## Performance

Expected test run time:
- All tests: ~5-10 seconds
- Configuration tests: ~2 seconds
- Startup validation: ~1 second
- App basic tests: ~2 seconds

If tests are running slower, check for:
- Unnecessary database operations
- Missing fixtures
- Slow external network calls (should be mocked)
