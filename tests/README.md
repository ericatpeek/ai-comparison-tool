# Test Suite

This directory will contain the test suite for the AI API Comparison Tool.

## Planned Implementation

Tests will be implemented using **pytest** with the following structure:

- `test_api_clients.py` - Unit tests for API client wrappers
- `test_citation_utils.py` - Tests for citation extraction logic
- `test_file_utils.py` - Tests for configuration and file loading
- `conftest.py` - Shared pytest fixtures

## Running Tests

Once implemented, run tests with:

```bash
pytest tests/ -v
pytest tests/ --cov=core --cov=utils  # With coverage
```

## Test Coverage Goals

- Target: 80%+ code coverage
- Focus areas: API error handling, citation parsing, file loading edge cases
