"""Shared pytest fixtures for AI API comparison tool tests."""

import json
import pytest
from unittest.mock import Mock
from typing import Dict, List, Any


@pytest.fixture
def mock_openai_response_with_citations():
    """
    Mock OpenAI Responses API response object with URL citations.

    Simulates the structure of OpenAI's response with annotations containing
    url_citation types, matching the actual API structure.
    """
    mock_response = Mock()
    mock_response.output_text = "Machine learning is a subset of artificial intelligence."

    # Create mock annotations with url_citation types
    mock_annotation_1 = Mock()
    mock_annotation_1.type = "url_citation"
    mock_annotation_1.url = "https://example.com/ml-guide"
    mock_annotation_1.title = "Machine Learning Guide"
    mock_annotation_1.location = {"start": 0, "end": 20}

    mock_annotation_2 = Mock()
    mock_annotation_2.type = "url_citation"
    mock_annotation_2.url = "https://example.com/ai-basics"
    mock_annotation_2.title = "AI Basics"
    mock_annotation_2.location = {"start": 21, "end": 40}

    mock_response.annotations = [mock_annotation_1, mock_annotation_2]

    return mock_response


@pytest.fixture
def mock_openai_response_without_citations():
    """
    Mock OpenAI response without any citations.

    Tests handling of responses that don't include citation annotations.
    """
    mock_response = Mock()
    mock_response.output_text = "This is a response without citations."
    mock_response.annotations = []

    return mock_response


@pytest.fixture
def mock_openai_response_missing_attributes():
    """
    Mock OpenAI response with missing or malformed annotation attributes.

    Tests robustness when API returns incomplete citation data.
    """
    mock_response = Mock()
    mock_response.output_text = "Response with partial citations."

    # Annotation missing url attribute - use spec to control attributes
    mock_annotation_1 = Mock(spec=['type', 'title', 'location'])
    mock_annotation_1.type = "url_citation"
    mock_annotation_1.title = "Title Only"
    # No url attribute - will raise AttributeError with spec

    # Annotation missing title attribute - use spec to control attributes
    mock_annotation_2 = Mock(spec=['type', 'url', 'location'])
    mock_annotation_2.type = "url_citation"
    mock_annotation_2.url = "https://example.com/url-only"
    # No title attribute - will raise AttributeError with spec

    # Non-citation annotation type
    mock_annotation_3 = Mock()
    mock_annotation_3.type = "other_type"
    mock_annotation_3.url = "https://example.com/ignored"

    mock_response.annotations = [mock_annotation_1, mock_annotation_2, mock_annotation_3]

    return mock_response


@pytest.fixture
def mock_gemini_response_with_grounding():
    """
    Mock Gemini API response object with Google Search grounding metadata.

    Simulates the structure of Gemini's response with grounding_chunks containing
    web URIs and titles.
    """
    mock_response = Mock()
    mock_response.text = "Quantum computing uses quantum mechanics principles."

    # Create mock grounding metadata structure
    mock_web_1 = Mock()
    mock_web_1.uri = "https://example.com/quantum-computing"
    mock_web_1.title = "Quantum Computing Explained"

    mock_chunk_1 = Mock()
    mock_chunk_1.web = mock_web_1

    mock_web_2 = Mock()
    mock_web_2.uri = "https://example.com/quantum-mechanics"
    mock_web_2.title = "Quantum Mechanics Basics"

    mock_chunk_2 = Mock()
    mock_chunk_2.web = mock_web_2

    mock_grounding_metadata = Mock()
    mock_grounding_metadata.grounding_chunks = [mock_chunk_1, mock_chunk_2]

    mock_candidate = Mock()
    mock_candidate.grounding_metadata = mock_grounding_metadata

    mock_response.candidates = [mock_candidate]

    return mock_response


@pytest.fixture
def mock_gemini_response_without_grounding():
    """
    Mock Gemini response without grounding metadata.

    Tests handling of responses that don't include grounding chunks.
    """
    mock_response = Mock()
    mock_response.text = "Response without grounding."
    mock_response.candidates = []

    return mock_response


@pytest.fixture
def mock_gemini_response_missing_attributes():
    """
    Mock Gemini response with missing or malformed grounding attributes.

    Tests robustness when API returns incomplete grounding data.
    """
    mock_response = Mock()
    mock_response.text = "Response with partial grounding."

    # Chunk missing title - use spec to control attributes
    mock_web_1 = Mock(spec=['uri'])
    mock_web_1.uri = "https://example.com/uri-only"
    # No title attribute - will raise AttributeError with spec

    mock_chunk_1 = Mock()
    mock_chunk_1.web = mock_web_1

    # Chunk missing uri - use spec to control attributes
    mock_web_2 = Mock(spec=['title'])
    mock_web_2.title = "Title Only"
    # No uri attribute - will raise AttributeError with spec

    mock_chunk_2 = Mock()
    mock_chunk_2.web = mock_web_2

    mock_grounding_metadata = Mock()
    mock_grounding_metadata.grounding_chunks = [mock_chunk_1, mock_chunk_2]

    mock_candidate = Mock()
    mock_candidate.grounding_metadata = mock_grounding_metadata

    mock_response.candidates = [mock_candidate]

    return mock_response


@pytest.fixture
def sample_api_keys() -> Dict[str, str]:
    """
    Sample API keys for testing configuration loading.

    Returns valid API key format for different providers.
    """
    return {
        "openai": "sk-proj-test-key-1234567890",
        "gemini": "test-gemini-key-abcdefg",
        "anthropic": "sk-ant-test-key-xyz"
    }


@pytest.fixture
def sample_queries_json_array() -> List[str]:
    """
    Sample queries in JSON array format.

    Tests standard JSON array query loading.
    """
    return [
        "What is machine learning?",
        "Explain quantum computing",
        "What are neural networks?"
    ]


@pytest.fixture
def sample_queries_json_object() -> Dict[str, List[str]]:
    """
    Sample queries in JSON object format with 'queries' key.

    Tests alternative JSON object query format.
    """
    return {
        "queries": [
            "What is artificial intelligence?",
            "How does deep learning work?",
            "What is natural language processing?"
        ]
    }


@pytest.fixture
def sample_queries_text() -> str:
    """
    Sample queries in text format (one per line).

    Tests plain text file query loading with various edge cases.
    Note: The file_utils code removes quotes before removing commas,
    so "text", becomes "text" after quote removal, then text after comma removal.
    """
    return """What is supervised learning?
"What is unsupervised learning?"
"What is reinforcement learning?"

What is transfer learning?
    What is meta-learning?

"""


@pytest.fixture
def temp_json_file(tmp_path, sample_api_keys):
    """
    Create a temporary JSON file with API keys.

    Args:
        tmp_path: pytest's temporary directory fixture
        sample_api_keys: API keys fixture

    Returns:
        Path to temporary JSON file
    """
    file_path = tmp_path / "test_api_keys.json"
    with open(file_path, 'w') as f:
        json.dump(sample_api_keys, f)
    return str(file_path)


@pytest.fixture
def temp_malformed_json_file(tmp_path):
    """
    Create a temporary malformed JSON file for error testing.

    Args:
        tmp_path: pytest's temporary directory fixture

    Returns:
        Path to temporary malformed JSON file
    """
    file_path = tmp_path / "malformed.json"
    with open(file_path, 'w') as f:
        f.write('{"invalid": json content')
    return str(file_path)


@pytest.fixture
def temp_queries_json_array(tmp_path, sample_queries_json_array):
    """
    Create a temporary JSON array queries file.

    Args:
        tmp_path: pytest's temporary directory fixture
        sample_queries_json_array: JSON array queries fixture

    Returns:
        Path to temporary queries file
    """
    file_path = tmp_path / "queries_array.json"
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(sample_queries_json_array, f)
    return str(file_path)


@pytest.fixture
def temp_queries_json_object(tmp_path, sample_queries_json_object):
    """
    Create a temporary JSON object queries file.

    Args:
        tmp_path: pytest's temporary directory fixture
        sample_queries_json_object: JSON object queries fixture

    Returns:
        Path to temporary queries file
    """
    file_path = tmp_path / "queries_object.json"
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(sample_queries_json_object, f)
    return str(file_path)


@pytest.fixture
def temp_queries_text(tmp_path, sample_queries_text):
    """
    Create a temporary text queries file.

    Args:
        tmp_path: pytest's temporary directory fixture
        sample_queries_text: Text queries fixture

    Returns:
        Path to temporary queries file
    """
    file_path = tmp_path / "queries.txt"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(sample_queries_text)
    return str(file_path)


@pytest.fixture
def temp_empty_file(tmp_path):
    """
    Create a temporary empty file for edge case testing.

    Args:
        tmp_path: pytest's temporary directory fixture

    Returns:
        Path to temporary empty file
    """
    file_path = tmp_path / "empty.txt"
    file_path.touch()
    return str(file_path)


@pytest.fixture
def mock_env_vars(monkeypatch):
    """
    Set up mock environment variables for API keys.

    Args:
        monkeypatch: pytest's monkeypatch fixture

    Returns:
        Dictionary of environment variables set
    """
    env_vars = {
        'OPENAI_API_KEY': 'sk-env-openai-key-test',
        'GEMINI_API_KEY': 'env-gemini-key-test'
    }

    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)

    return env_vars


@pytest.fixture
def clear_env_vars(monkeypatch):
    """
    Clear all API-related environment variables.

    Ensures clean state for testing environment variable fallback logic.

    Args:
        monkeypatch: pytest's monkeypatch fixture
    """
    env_vars = ['OPENAI_API_KEY', 'GEMINI_API_KEY', 'ANTHROPIC_API_KEY']
    for var in env_vars:
        monkeypatch.delenv(var, raising=False)
