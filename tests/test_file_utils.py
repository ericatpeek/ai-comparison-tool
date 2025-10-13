"""
Unit tests for file_utils.py

Tests load_api_keys and load_queries_from_file functions with various
file formats, error conditions, and environment variable fallbacks.
"""

import os
import json
import pytest
from unittest.mock import patch, mock_open, Mock
from utils.file_utils import load_api_keys, load_queries_from_file


class TestLoadAPIKeys:
    """Test API key loading from config files and environment variables."""

    def test_load_api_keys_from_file(self, temp_json_file, sample_api_keys):
        """
        Test successful loading of API keys from JSON config file.

        Validates that all keys are loaded correctly when file exists.
        """
        result = load_api_keys(temp_json_file)

        assert result['openai'] == sample_api_keys['openai']
        assert result['gemini'] == sample_api_keys['gemini']
        assert result['anthropic'] == sample_api_keys['anthropic']

    def test_load_api_keys_missing_file_with_env_vars(self, clear_env_vars, mock_env_vars):
        """
        Test loading API keys when config file doesn't exist but env vars are set.

        Validates environment variable fallback mechanism.
        """
        result = load_api_keys('nonexistent_file.json')

        assert result['openai'] == mock_env_vars['OPENAI_API_KEY']
        assert result['gemini'] == mock_env_vars['GEMINI_API_KEY']

    def test_load_api_keys_file_takes_precedence_over_env(
        self,
        temp_json_file,
        sample_api_keys,
        mock_env_vars
    ):
        """
        Test that config file values take precedence over environment variables.

        Validates configuration hierarchy: file > environment.
        """
        result = load_api_keys(temp_json_file)

        # File values should override env vars
        assert result['openai'] == sample_api_keys['openai']
        assert result['openai'] != mock_env_vars['OPENAI_API_KEY']

    def test_load_api_keys_partial_file_with_env_fallback(
        self,
        tmp_path,
        clear_env_vars,
        mock_env_vars
    ):
        """
        Test loading when config file has partial keys and env vars fill gaps.

        Validates that missing keys in file fall back to environment variables.
        """
        # Create config with only OpenAI key
        partial_config = {"openai": "sk-file-openai-key"}
        file_path = tmp_path / "partial_keys.json"
        with open(file_path, 'w') as f:
            json.dump(partial_config, f)

        result = load_api_keys(str(file_path))

        # OpenAI from file
        assert result['openai'] == "sk-file-openai-key"
        # Gemini from env var
        assert result['gemini'] == mock_env_vars['GEMINI_API_KEY']

    def test_load_api_keys_no_file_no_env(self, clear_env_vars):
        """
        Test loading when neither config file nor environment variables exist.

        Validates that None values are returned for missing keys.
        """
        result = load_api_keys('nonexistent_file.json')

        assert result['openai'] is None
        assert result['gemini'] is None

    def test_load_api_keys_malformed_json(self, temp_malformed_json_file, clear_env_vars):
        """
        Test loading with malformed JSON file.

        Validates error handling and fallback to environment variables.
        """
        result = load_api_keys(temp_malformed_json_file)

        # Should not crash, should return dict with None values
        assert isinstance(result, dict)
        assert result['openai'] is None
        assert result['gemini'] is None

    def test_load_api_keys_empty_json_file(self, tmp_path, clear_env_vars):
        """
        Test loading from empty JSON file ({}).

        Validates handling of valid but empty configuration.
        """
        empty_config = {}
        file_path = tmp_path / "empty.json"
        with open(file_path, 'w') as f:
            json.dump(empty_config, f)

        result = load_api_keys(str(file_path))

        assert isinstance(result, dict)
        assert result['openai'] is None
        assert result['gemini'] is None

    def test_load_api_keys_default_file_path(self, monkeypatch, clear_env_vars):
        """
        Test loading with default config file path 'api_keys.json'.

        Validates default parameter behavior.
        """
        # Mock os.path.exists to return False for default path
        with patch('os.path.exists', return_value=False):
            result = load_api_keys()  # Use default 'api_keys.json'

            assert isinstance(result, dict)
            assert result['openai'] is None
            assert result['gemini'] is None

    def test_load_api_keys_file_read_permission_error(self, tmp_path, clear_env_vars):
        """
        Test handling of file permission errors.

        Validates graceful error handling when file can't be read.
        """
        file_path = tmp_path / "no_permission.json"
        file_path.touch()

        # Mock open to raise PermissionError
        with patch('builtins.open', side_effect=PermissionError("Access denied")):
            with patch('os.path.exists', return_value=True):
                result = load_api_keys(str(file_path))

                # Should not crash, should return dict with None values
                assert isinstance(result, dict)
                assert result['openai'] is None

    @pytest.mark.parametrize("env_key,config_key", [
        ('OPENAI_API_KEY', 'openai'),
        ('GEMINI_API_KEY', 'gemini')
    ])
    def test_load_api_keys_individual_env_var_mapping(
        self,
        env_key,
        config_key,
        monkeypatch,
        clear_env_vars
    ):
        """
        Test that specific environment variables map to correct config keys.

        Validates individual environment variable to config key mappings.
        """
        test_value = f"test-{config_key}-key"
        monkeypatch.setenv(env_key, test_value)

        result = load_api_keys('nonexistent_file.json')

        assert result[config_key] == test_value


class TestLoadQueriesFromFile:
    """Test query loading from various file formats."""

    def test_load_queries_json_array(self, temp_queries_json_array, sample_queries_json_array):
        """
        Test loading queries from JSON array format.

        Validates standard JSON array query file loading.
        """
        result = load_queries_from_file(temp_queries_json_array)

        assert len(result) == len(sample_queries_json_array)
        assert result == sample_queries_json_array

    def test_load_queries_json_object(self, temp_queries_json_object, sample_queries_json_object):
        """
        Test loading queries from JSON object with 'queries' key.

        Validates alternative JSON object format: {"queries": [...]}
        """
        result = load_queries_from_file(temp_queries_json_object)

        assert len(result) == len(sample_queries_json_object['queries'])
        assert result == sample_queries_json_object['queries']

    def test_load_queries_text_file(self, temp_queries_text):
        """
        Test loading queries from text file (one per line).

        Validates text file parsing with various formatting:
        - Plain text lines
        - Lines with quotes
        - Lines with trailing commas
        - Empty lines (should be ignored)
        - Extra whitespace
        """
        result = load_queries_from_file(temp_queries_text)

        expected = [
            "What is supervised learning?",
            "What is unsupervised learning?",
            "What is reinforcement learning?",
            "What is transfer learning?",
            "What is meta-learning?"
        ]

        assert len(result) == len(expected)
        assert result == expected

    def test_load_queries_empty_file(self, temp_empty_file):
        """
        Test loading from empty file.

        Validates handling of files with no content.
        """
        result = load_queries_from_file(temp_empty_file)

        assert result == []

    def test_load_queries_missing_file(self):
        """
        Test loading from non-existent file.

        Validates error handling when file doesn't exist.
        """
        result = load_queries_from_file('nonexistent_queries.txt')

        assert result == []

    def test_load_queries_text_with_only_empty_lines(self, tmp_path):
        """
        Test text file with only empty lines and whitespace.

        Validates that empty lines are properly filtered out.
        """
        file_path = tmp_path / "empty_lines.txt"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("\n\n   \n\t\n\n")

        result = load_queries_from_file(str(file_path))

        assert result == []

    def test_load_queries_text_with_mixed_quotes(self, tmp_path):
        """
        Test text file with mixed single and double quotes.

        Validates that both quote types are properly stripped.
        """
        file_path = tmp_path / "mixed_quotes.txt"
        content = '''
"Double quoted query"
'Single quoted query'
No quotes query
        '''
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        result = load_queries_from_file(str(file_path))

        assert len(result) == 3
        assert result[0] == "Double quoted query"
        assert result[1] == "Single quoted query"
        assert result[2] == "No quotes query"

    def test_load_queries_text_with_trailing_commas(self, tmp_path):
        """
        Test text file with trailing commas on lines.

        Validates that trailing commas are properly removed.
        """
        file_path = tmp_path / "trailing_commas.txt"
        content = '''
Query one,
Query two  ,
Query three,
Query four
        '''
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        result = load_queries_from_file(str(file_path))

        assert len(result) == 4
        assert all(',' not in query for query in result)
        assert result[0] == "Query one"
        assert result[1] == "Query two"

    def test_load_queries_utf8_encoding(self, tmp_path):
        """
        Test loading queries with UTF-8 special characters.

        Validates proper encoding handling for international characters.
        """
        file_path = tmp_path / "utf8_queries.txt"
        queries_with_unicode = [
            "¿Qué es el aprendizaje automático?",
            "机器学习是什么？",
            "Qu'est-ce que l'apprentissage automatique?"
        ]

        with open(file_path, 'w', encoding='utf-8') as f:
            for query in queries_with_unicode:
                f.write(f"{query}\n")

        result = load_queries_from_file(str(file_path))

        assert len(result) == len(queries_with_unicode)
        assert result == queries_with_unicode

    def test_load_queries_json_object_without_queries_key(self, tmp_path):
        """
        Test JSON object without 'queries' key.

        Validates fallback to text parsing when JSON object is unexpected format.
        JSON object without 'queries' key will be treated as invalid JSON format,
        falling back to text parsing which reads the entire JSON as one line.
        """
        file_path = tmp_path / "wrong_key.json"
        content = {"other_key": ["query1", "query2"]}

        with open(file_path, 'w') as f:
            json.dump(content, f)

        result = load_queries_from_file(str(file_path))

        # Should parse as text (stringified JSON as one line)
        # Since JSON loads succeeds but doesn't have 'queries' key,
        # it falls through to text parsing
        assert len(result) == 1
        # The entire JSON becomes a single text line
        assert 'other_key' in result[0]

    def test_load_queries_json_with_nested_structure(self, tmp_path):
        """
        Test JSON with nested structure in queries.

        Validates that only string queries are accepted.
        """
        file_path = tmp_path / "nested.json"
        content = {
            "queries": [
                "Simple query",
                "Another query"
            ]
        }

        with open(file_path, 'w') as f:
            json.dump(content, f)

        result = load_queries_from_file(str(file_path))

        assert len(result) == 2
        assert all(isinstance(q, str) for q in result)

    def test_load_queries_malformed_json_falls_back_to_text(self, tmp_path):
        """
        Test that malformed JSON is parsed as text file.

        Validates fallback mechanism when JSON parsing fails.
        """
        file_path = tmp_path / "malformed.json"
        content = '''
        {"invalid": json content}
        This is actually a text query
        Another text query
        '''

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        result = load_queries_from_file(str(file_path))

        # Should parse as text, getting 3 lines (malformed JSON line + 2 queries)
        assert len(result) == 3

    def test_load_queries_text_with_only_quoted_empty_strings(self, tmp_path):
        """
        Test text file with empty quoted strings.

        Validates that empty strings in quotes are ignored.
        """
        file_path = tmp_path / "empty_quotes.txt"
        content = '''
""
''
"Valid query"
""
        '''

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        result = load_queries_from_file(str(file_path))

        # Only the valid query should be returned
        assert len(result) == 1
        assert result[0] == "Valid query"

    @pytest.mark.parametrize("json_content,expected_length", [
        (["query1"], 1),
        (["query1", "query2", "query3"], 3),
        ([], 0),
        ({"queries": ["q1", "q2"]}, 2),
        ({"queries": []}, 0)
    ])
    def test_load_queries_various_json_formats(self, tmp_path, json_content, expected_length):
        """
        Test loading from various valid JSON formats.

        Validates both array and object formats with different lengths.
        """
        file_path = tmp_path / "test_queries.json"
        with open(file_path, 'w') as f:
            json.dump(json_content, f)

        result = load_queries_from_file(str(file_path))

        assert len(result) == expected_length

    def test_load_queries_file_read_error(self, tmp_path):
        """
        Test handling of file read errors.

        Validates graceful error handling when file can't be read.
        """
        file_path = tmp_path / "no_permission.txt"
        file_path.touch()

        # Mock open to raise PermissionError
        with patch('builtins.open', side_effect=PermissionError("Access denied")):
            result = load_queries_from_file(str(file_path))

            # Should return empty list on error
            assert result == []

    def test_load_queries_very_long_line(self, tmp_path):
        """
        Test loading file with very long query line.

        Validates that long queries are handled correctly.
        """
        file_path = tmp_path / "long_query.txt"
        long_query = "What is " + "machine learning " * 100 + "?"

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(long_query)

        result = load_queries_from_file(str(file_path))

        assert len(result) == 1
        assert len(result[0]) > 1000
        assert result[0] == long_query

    def test_load_queries_mixed_line_endings(self, tmp_path):
        """
        Test file with mixed line endings (CRLF and LF).

        Validates cross-platform line ending handling.
        """
        file_path = tmp_path / "mixed_endings.txt"

        # Write file with mixed line endings
        with open(file_path, 'wb') as f:
            f.write(b"Query one\n")      # LF (Unix)
            f.write(b"Query two\r\n")    # CRLF (Windows)
            f.write(b"Query three\n")    # LF (Unix)

        result = load_queries_from_file(str(file_path))

        assert len(result) == 3
        assert result[0] == "Query one"
        assert result[1] == "Query two"
        assert result[2] == "Query three"
