"""
Integration tests for AI API Comparison Tool.

Tests end-to-end workflows across core scripts and utilities,
validating complete user scenarios with mocked API calls.
"""

import os
import csv
import json
import pytest
from unittest.mock import patch, Mock, MagicMock
from datetime import datetime

# Import core modules
from core import batch_dual_provider_websearch
from core import batch_desktop_conversation
from utils.file_utils import load_queries_from_file, load_api_keys


class TestBatchDualProviderIntegration:
    """Integration tests for batch_dual_provider_websearch.py workflow."""

    @patch('core.batch_dual_provider_websearch.call_gemini_grounding_api')
    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_complete_workflow_both_providers_success(
        self,
        mock_sleep,
        mock_openai,
        mock_gemini,
        tmp_path
    ):
        """
        Test complete workflow: load queries → call APIs → write CSV.

        Validates end-to-end processing with both providers successful.
        """
        # Setup: Create queries file
        queries_file = tmp_path / "queries.txt"
        queries_file.write_text("What is AI?\nWhat is ML?")

        # Setup: Create output CSV path
        output_file = tmp_path / "results.csv"

        # Setup: Mock successful API responses
        mock_openai.return_value = {
            'content': 'OpenAI response',
            'citations': [],
            'citation_urls': ['https://example.com'],
            'citation_titles': ['Example'],
            'success': True,
            'error': None
        }

        mock_gemini.return_value = {
            'content': 'Gemini response',
            'citations': [],
            'citation_urls': ['https://gemini.example.com'],
            'citation_titles': ['Gemini Example'],
            'success': True,
            'error': None
        }

        # Execute: Process batch
        api_keys = {'openai': 'test-key', 'gemini': 'test-key'}
        queries = ['What is AI?', 'What is ML?']

        stats = batch_dual_provider_websearch.process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            openai_model='gpt-4o',
            gemini_model='gemini-2.5-flash',
            openai_delay=0.1,
            gemini_delay=0.1,
            verbose=False
        )

        # Verify: Statistics are correct
        assert stats['total_queries'] == 2
        assert stats['openai_successful'] == 2
        assert stats['openai_failed'] == 0
        assert stats['gemini_successful'] == 2
        assert stats['gemini_failed'] == 0
        assert stats['openai_with_citations'] == 2
        assert stats['gemini_with_citations'] == 2

        # Verify: CSV file was created
        assert output_file.exists()

        # Verify: CSV content is correct
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

            assert len(rows) == 2
            assert rows[0]['prompt'] == 'What is AI?'
            assert rows[0]['openai_response'] == 'OpenAI response'
            assert rows[0]['gemini_response'] == 'Gemini response'
            assert rows[0]['openai_success'] == 'True'
            assert rows[0]['gemini_success'] == 'True'
            assert 'example.com' in rows[0]['openai_citation_urls']
            assert 'gemini.example.com' in rows[0]['gemini_citation_urls']

    @patch('core.batch_dual_provider_websearch.call_gemini_grounding_api')
    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_complete_workflow_mixed_success_failure(
        self,
        mock_sleep,
        mock_openai,
        mock_gemini,
        tmp_path
    ):
        """
        Test workflow with mixed success/failure from providers.

        Validates that one provider's failure doesn't stop the other.
        """
        output_file = tmp_path / "results.csv"

        # Setup: OpenAI succeeds, Gemini fails
        mock_openai.return_value = {
            'content': 'OpenAI response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        mock_gemini.return_value = {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': 'API quota exceeded'
        }

        # Execute
        api_keys = {'openai': 'test-key', 'gemini': 'test-key'}
        queries = ['Test query']

        stats = batch_dual_provider_websearch.process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify: Stats reflect mixed results
        assert stats['openai_successful'] == 1
        assert stats['openai_failed'] == 0
        assert stats['gemini_successful'] == 0
        assert stats['gemini_failed'] == 1

        # Verify: CSV contains both results
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            row = next(reader)

            assert row['openai_success'] == 'True'
            assert row['gemini_success'] == 'False'
            assert row['gemini_error'] == 'API quota exceeded'

    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_csv_append_behavior(self, mock_sleep, tmp_path):
        """
        Test that CSV append mode works correctly.

        Validates that multiple batches append to same file.
        """
        output_file = tmp_path / "results.csv"
        api_keys = {'openai': None, 'gemini': None}  # No keys available

        # First batch
        batch_dual_provider_websearch.process_batch_dual_provider(
            queries=['Query 1'],
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Second batch
        batch_dual_provider_websearch.process_batch_dual_provider(
            queries=['Query 2'],
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify: Both batches in file
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

            assert len(rows) == 2
            assert rows[0]['prompt'] == 'Query 1'
            assert rows[1]['prompt'] == 'Query 2'


class TestBatchDesktopConversationIntegration:
    """Integration tests for batch_desktop_conversation.py workflow."""

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_complete_workflow_success(
        self,
        mock_sleep,
        mock_openai,
        tmp_path
    ):
        """
        Test complete workflow for batch desktop conversation.

        Validates query loading → API calls → CSV output.
        """
        # Setup: Output file
        output_file = tmp_path / "batch_results.csv"

        # Setup: Mock API responses
        mock_openai.return_value = {
            'content': 'Response text',
            'citations': [{'url': 'https://test.com', 'title': 'Test'}],
            'citation_urls': ['https://test.com'],
            'citation_titles': ['Test'],
            'success': True,
            'error': None
        }

        # Execute
        queries = ['Query 1', 'Query 2', 'Query 3']
        stats = batch_desktop_conversation.process_batch_with_web_search(
            queries=queries,
            api_key='test-key',
            output_file=str(output_file),
            model='gpt-4o',
            delay=0.1,
            verbose=False
        )

        # Verify: Stats
        assert stats['total_queries'] == 3
        assert stats['successful'] == 3
        assert stats['failed'] == 0
        assert stats['queries_with_citations'] == 3
        assert stats['total_citations'] == 3

        # Verify: CSV file
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

            assert len(rows) == 3
            assert all(row['success'] == 'True' for row in rows)
            assert all('test.com' in row['citation_urls'] for row in rows)

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_citation_formatting(self, mock_sleep, mock_openai, tmp_path):
        """
        Test that citations are correctly formatted in CSV.

        Validates pipe-separated URL and title handling.
        """
        output_file = tmp_path / "results.csv"

        # Mock response with multiple citations
        mock_openai.return_value = {
            'content': 'Response',
            'citations': [
                {'url': 'https://site1.com', 'title': 'Title 1'},
                {'url': 'https://site2.com', 'title': 'Title 2'},
                {'url': 'https://site3.com', 'title': None}  # Missing title
            ],
            'citation_urls': ['https://site1.com', 'https://site2.com', 'https://site3.com'],
            'citation_titles': ['Title 1', 'Title 2'],
            'success': True,
            'error': None
        }

        # Execute
        batch_desktop_conversation.process_batch_with_web_search(
            queries=['Test query'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=False
        )

        # Verify: Pipe-separated format
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            row = next(reader)

            assert row['num_citations'] == '3'
            assert 'site1.com|site2.com|site3.com' in row['citation_urls']
            # Citation titles should handle None gracefully
            assert 'Title 1|Title 2' in row['citation_titles']


class TestFileUtilsIntegration:
    """Integration tests for file_utils module with real files."""

    def test_api_keys_file_precedence(self, tmp_path, monkeypatch):
        """
        Test that file-based keys override environment variables.

        Validates configuration hierarchy.
        """
        # Setup: Environment variable
        monkeypatch.setenv('OPENAI_API_KEY', 'env-key')

        # Setup: Config file with different key
        config_file = tmp_path / "api_keys.json"
        config_file.write_text('{"openai": "file-key"}')

        # Execute
        api_keys = load_api_keys(str(config_file))

        # Verify: File takes precedence
        assert api_keys['openai'] == 'file-key'
        assert api_keys['openai'] != 'env-key'

    def test_queries_file_formats_json_array(self, tmp_path):
        """
        Test loading queries from JSON array format.

        Validates JSON format support.
        """
        # Setup: JSON array file
        queries_file = tmp_path / "queries.json"
        queries_file.write_text('["Query 1", "Query 2", "Query 3"]')

        # Execute
        queries = load_queries_from_file(str(queries_file))

        # Verify
        assert len(queries) == 3
        assert queries[0] == "Query 1"

    def test_queries_file_formats_json_object(self, tmp_path):
        """
        Test loading queries from JSON object format.

        Validates {"queries": [...]} format.
        """
        # Setup: JSON object file
        queries_file = tmp_path / "queries.json"
        queries_file.write_text('{"queries": ["Q1", "Q2"]}')

        # Execute
        queries = load_queries_from_file(str(queries_file))

        # Verify
        assert len(queries) == 2
        assert queries[0] == "Q1"

    def test_queries_file_formats_text(self, tmp_path):
        """
        Test loading queries from plain text format.

        Validates one-query-per-line format.
        """
        # Setup: Text file
        queries_file = tmp_path / "queries.txt"
        queries_file.write_text('Query 1\n"Query 2"\nQuery 3')

        # Execute
        queries = load_queries_from_file(str(queries_file))

        # Verify
        assert len(queries) == 3
        assert queries[1] == "Query 2"  # Quotes stripped


class TestErrorHandlingIntegration:
    """Integration tests for error handling across modules."""

    @patch('core.batch_dual_provider_websearch.call_gemini_grounding_api')
    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_api_failure_mid_batch(
        self,
        mock_sleep,
        mock_openai,
        mock_gemini,
        tmp_path
    ):
        """
        Test that API failure for one query doesn't stop batch.

        Validates resilience in batch processing.
        """
        output_file = tmp_path / "results.csv"

        # Setup: First query succeeds, second fails, third succeeds
        call_count = [0]

        def openai_side_effect(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] == 2:
                return {
                    'content': None,
                    'citations': [],
                    'citation_urls': [],
                    'citation_titles': [],
                    'success': False,
                    'error': 'Network timeout'
                }
            return {
                'content': f'Response {call_count[0]}',
                'citations': [],
                'citation_urls': [],
                'citation_titles': [],
                'success': True,
                'error': None
            }

        mock_openai.side_effect = openai_side_effect
        mock_gemini.return_value = {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': 'No API key'
        }

        # Execute
        api_keys = {'openai': 'test-key', 'gemini': None}
        queries = ['Q1', 'Q2', 'Q3']

        stats = batch_dual_provider_websearch.process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify: Processing continued despite failure
        assert stats['total_queries'] == 3
        assert stats['openai_successful'] == 2
        assert stats['openai_failed'] == 1

        # Verify: All queries in CSV
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 3

    def test_empty_query_file(self, tmp_path):
        """
        Test handling of empty query file.

        Validates graceful handling of edge case.
        """
        # Setup: Empty file
        queries_file = tmp_path / "empty.txt"
        queries_file.write_text('')

        # Execute
        queries = load_queries_from_file(str(queries_file))

        # Verify: Empty list returned, no crash
        assert queries == []

    def test_nonexistent_query_file(self):
        """
        Test handling of nonexistent file.

        Validates error handling for missing files.
        """
        # Execute
        queries = load_queries_from_file('nonexistent_file.txt')

        # Verify: Empty list, no crash
        assert queries == []

    def test_malformed_json_query_file(self, tmp_path):
        """
        Test handling of malformed JSON.

        Validates fallback to text parsing.
        """
        # Setup: Invalid JSON
        queries_file = tmp_path / "malformed.json"
        queries_file.write_text('{"invalid": json content\nQuery as text')

        # Execute: Should fall back to text parsing
        queries = load_queries_from_file(str(queries_file))

        # Verify: Parsed as text (2 lines)
        assert len(queries) == 2


class TestStatisticsCalculation:
    """Integration tests for statistics calculation accuracy."""

    @patch('core.batch_dual_provider_websearch.call_gemini_grounding_api')
    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_citation_statistics_accuracy(
        self,
        mock_sleep,
        mock_openai,
        mock_gemini,
        tmp_path
    ):
        """
        Test that citation statistics are calculated correctly.

        Validates citation counting logic.
        """
        output_file = tmp_path / "results.csv"

        # Setup: Varying citation counts
        openai_responses = [
            {  # Query 1: 3 citations
                'content': 'Response',
                'citations': [],
                'citation_urls': ['url1', 'url2', 'url3'],
                'citation_titles': ['T1', 'T2', 'T3'],
                'success': True,
                'error': None
            },
            {  # Query 2: 0 citations
                'content': 'Response',
                'citations': [],
                'citation_urls': [],
                'citation_titles': [],
                'success': True,
                'error': None
            },
            {  # Query 3: 2 citations
                'content': 'Response',
                'citations': [],
                'citation_urls': ['url4', 'url5'],
                'citation_titles': ['T4', 'T5'],
                'success': True,
                'error': None
            }
        ]

        mock_openai.side_effect = openai_responses
        mock_gemini.return_value = {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': 'No key'
        }

        # Execute
        api_keys = {'openai': 'test-key', 'gemini': None}
        queries = ['Q1', 'Q2', 'Q3']

        stats = batch_dual_provider_websearch.process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify: Statistics are correct
        assert stats['openai_with_citations'] == 2  # Only Q1 and Q3
        assert stats['openai_total_citations'] == 5  # 3 + 0 + 2
        assert stats['openai_successful'] == 3
