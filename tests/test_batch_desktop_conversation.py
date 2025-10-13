"""
Unit tests for core/batch_desktop_conversation.py

Tests CLI arguments, batch processing logic, CSV output, and citation
formatting for the batch desktop conversation processor.
"""

import os
import sys
import csv
import pytest
from unittest.mock import patch, Mock, MagicMock
from datetime import datetime

from core.batch_desktop_conversation import (
    process_batch_with_web_search,
    print_summary,
    load_api_key,
    main
)


class TestProcessBatchWithWebSearch:
    """Test batch_desktop_conversation.process_batch_with_web_search function."""

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_successful_batch_processing(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test successful batch processing.

        Validates API calls, CSV output, and statistics.
        """
        output_file = tmp_path / "output.csv"

        # Mock successful API response
        mock_api.return_value = {
            'content': 'Test response',
            'citations': [{'url': 'https://test.com', 'title': 'Test'}],
            'citation_urls': ['https://test.com'],
            'citation_titles': ['Test'],
            'success': True,
            'error': None
        }

        # Execute
        queries = ['Query 1', 'Query 2']
        stats = process_batch_with_web_search(
            queries=queries,
            api_key='test-key',
            output_file=str(output_file),
            model='gpt-4o',
            delay=0.5,
            verbose=False
        )

        # Verify API called for each query
        assert mock_api.call_count == 2
        mock_api.assert_any_call(
            prompt='Query 1',
            api_key='test-key',
            model='gpt-4o',
            verbose=False
        )

        # Verify delay called between queries (not after last)
        assert mock_sleep.call_count == 1
        mock_sleep.assert_called_with(0.5)

        # Verify statistics
        assert stats['total_queries'] == 2
        assert stats['successful'] == 2
        assert stats['failed'] == 0
        assert stats['queries_with_citations'] == 2
        assert stats['total_citations'] == 2
        assert 'duration' in stats

        # Verify CSV file created
        assert output_file.exists()

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_csv_creation_and_headers(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test CSV file creation with correct headers.

        Validates field names and structure.
        """
        output_file = tmp_path / "output.csv"

        mock_api.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute
        process_batch_with_web_search(
            queries=['Test query'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=False
        )

        # Read and verify headers
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames

            expected_fields = [
                'timestamp', 'query_number', 'prompt',
                'response', 'num_citations', 'citation_urls',
                'citation_titles', 'success', 'error', 'model'
            ]

            for field in expected_fields:
                assert field in fieldnames

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_statistics_tracking_accuracy(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test accurate statistics tracking.

        Validates citation counting and success/failure tracking.
        """
        output_file = tmp_path / "output.csv"

        # Mock varying responses
        responses = [
            {  # Query 1: success with 3 citations
                'content': 'Response 1',
                'citations': [
                    {'url': 'u1', 'title': 't1'},
                    {'url': 'u2', 'title': 't2'},
                    {'url': 'u3', 'title': 't3'}
                ],
                'citation_urls': [],
                'citation_titles': [],
                'success': True,
                'error': None
            },
            {  # Query 2: success with 0 citations
                'content': 'Response 2',
                'citations': [],
                'citation_urls': [],
                'citation_titles': [],
                'success': True,
                'error': None
            },
            {  # Query 3: failure
                'content': None,
                'citations': [],
                'citation_urls': [],
                'citation_titles': [],
                'success': False,
                'error': 'API error'
            }
        ]

        mock_api.side_effect = responses

        # Execute
        stats = process_batch_with_web_search(
            queries=['Q1', 'Q2', 'Q3'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=False
        )

        # Verify statistics
        assert stats['total_queries'] == 3
        assert stats['successful'] == 2  # Q1 and Q2
        assert stats['failed'] == 1  # Q3
        assert stats['queries_with_citations'] == 1  # Only Q1
        assert stats['total_citations'] == 3  # From Q1

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_citation_data_formatting(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test citation data formatting in CSV.

        Validates pipe-separated URLs and titles.
        """
        output_file = tmp_path / "output.csv"

        # Mock response with multiple citations
        mock_api.return_value = {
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
        process_batch_with_web_search(
            queries=['Test query'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=False
        )

        # Verify CSV formatting
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            row = next(reader)

            # Check pipe-separated URLs
            assert row['num_citations'] == '3'
            assert 'site1.com|site2.com|site3.com' in row['citation_urls']

            # Check titles (with None handling)
            assert 'Title 1|Title 2' in row['citation_titles']

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_pipe_separated_citation_urls(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test pipe-separated citation URL formatting.

        Validates correct delimiter usage.
        """
        output_file = tmp_path / "output.csv"

        mock_api.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': ['https://url1.com', 'https://url2.com', 'https://url3.com'],
            'citation_titles': ['T1', 'T2', 'T3'],
            'success': True,
            'error': None
        }

        # Execute
        process_batch_with_web_search(
            queries=['Test'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=False
        )

        # Verify pipe-separated format
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            row = next(reader)

            assert row['citation_urls'] == 'https://url1.com|https://url2.com|https://url3.com'
            assert row['citation_titles'] == 'T1|T2|T3'

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_delay_between_queries(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test delay is applied between queries.

        Validates rate limiting behavior.
        """
        output_file = tmp_path / "output.csv"

        mock_api.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute with 3 queries
        process_batch_with_web_search(
            queries=['Q1', 'Q2', 'Q3'],
            api_key='test-key',
            output_file=str(output_file),
            delay=1.5,
            verbose=False
        )

        # Verify delay called between queries (2 times for 3 queries)
        assert mock_sleep.call_count == 2
        mock_sleep.assert_called_with(1.5)

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_last_query_skip_delay(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test that delay is skipped after last query.

        Validates efficient batch completion.
        """
        output_file = tmp_path / "output.csv"

        mock_api.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute with 1 query
        process_batch_with_web_search(
            queries=['Single query'],
            api_key='test-key',
            output_file=str(output_file),
            delay=1.0,
            verbose=False
        )

        # Verify no delay after last query
        assert mock_sleep.call_count == 0

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    def test_csv_append_mode(
        self,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test CSV append mode.

        Validates that multiple batches append correctly.
        """
        output_file = tmp_path / "output.csv"

        mock_api.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # First batch
        process_batch_with_web_search(
            queries=['Query 1'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=False
        )

        # Second batch
        process_batch_with_web_search(
            queries=['Query 2'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=False
        )

        # Verify both queries in file
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

            assert len(rows) == 2
            assert rows[0]['prompt'] == 'Query 1'
            assert rows[1]['prompt'] == 'Query 2'

    @patch('core.batch_desktop_conversation.call_openai_responses_api')
    @patch('core.batch_desktop_conversation.time.sleep')
    @patch('builtins.print')
    def test_verbose_mode(
        self,
        mock_print,
        mock_sleep,
        mock_api,
        tmp_path
    ):
        """
        Test verbose mode output.

        Validates progress messages.
        """
        output_file = tmp_path / "output.csv"

        mock_api.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute with verbose=True
        process_batch_with_web_search(
            queries=['Test query'],
            api_key='test-key',
            output_file=str(output_file),
            verbose=True
        )

        # Verify print was called
        assert mock_print.call_count >= 2


class TestLoadAPIKey:
    """Test batch_desktop_conversation.load_api_key function."""

    @patch('core.batch_desktop_conversation.load_api_keys')
    def test_successful_key_load_from_file(self, mock_load_keys):
        """
        Test successful API key loading from file.

        Validates key retrieval.
        """
        # Mock successful load
        mock_load_keys.return_value = {'openai': 'test-openai-key'}

        # Execute
        api_key = load_api_key('api_keys.json')

        # Verify
        assert api_key == 'test-openai-key'
        mock_load_keys.assert_called_once_with('api_keys.json')

    @patch('core.batch_desktop_conversation.load_api_keys')
    def test_valueerror_on_missing_key(self, mock_load_keys):
        """
        Test ValueError raised when key not found.

        Validates error handling.
        """
        # Mock no key available
        mock_load_keys.return_value = {'openai': None}

        # Execute and verify exception
        with pytest.raises(ValueError) as exc_info:
            load_api_key('api_keys.json')

        assert 'OpenAI API key not found' in str(exc_info.value)

    @patch('core.batch_desktop_conversation.load_api_keys')
    def test_environment_variable_fallback(self, mock_load_keys):
        """
        Test environment variable fallback through load_api_keys.

        Validates integration with file_utils.
        """
        # Mock environment variable fallback
        mock_load_keys.return_value = {'openai': 'env-key-from-fallback'}

        # Execute
        api_key = load_api_key('nonexistent.json')

        # Verify key retrieved
        assert api_key == 'env-key-from-fallback'


class TestPrintSummary:
    """Test batch_desktop_conversation.print_summary function."""

    @patch('builtins.print')
    def test_print_summary_complete_stats(self, mock_print):
        """
        Test summary printing with complete statistics.

        Validates all stats displayed.
        """
        stats = {
            'total_queries': 10,
            'duration': 45.5,
            'successful': 9,
            'failed': 1,
            'queries_with_citations': 7,
            'total_citations': 21
        }

        # Execute
        print_summary(stats)

        # Verify print called
        assert mock_print.call_count > 0

        # Verify key information printed
        print_output = ' '.join([str(call[0][0]) for call in mock_print.call_args_list])
        assert '10' in print_output
        assert '9' in print_output
        assert '21' in print_output

    @patch('builtins.print')
    def test_print_summary_average_calculation(self, mock_print):
        """
        Test average citation calculation.

        Validates math in summary output.
        """
        stats = {
            'total_queries': 5,
            'duration': 20.0,
            'successful': 5,
            'failed': 0,
            'queries_with_citations': 4,  # 4 queries with citations
            'total_citations': 12  # 12 total citations
        }

        # Execute
        print_summary(stats)

        # Verify average printed (12/4 = 3.0)
        print_output = ' '.join([str(call[0][0]) for call in mock_print.call_args_list])
        assert '3.0' in print_output

    @patch('builtins.print')
    def test_print_summary_zero_citations(self, mock_print):
        """
        Test summary with zero citations (division by zero protection).

        Validates edge case handling.
        """
        stats = {
            'total_queries': 3,
            'duration': 10.0,
            'successful': 3,
            'failed': 0,
            'queries_with_citations': 0,
            'total_citations': 0
        }

        # Execute (should not crash)
        print_summary(stats)

        # Verify no error occurred
        assert mock_print.call_count > 0


class TestMain:
    """Test batch_desktop_conversation.main CLI function."""

    @patch('core.batch_desktop_conversation.process_batch_with_web_search')
    @patch('core.batch_desktop_conversation.load_queries_from_file')
    @patch('core.batch_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt'])
    def test_main_successful_execution(
        self,
        mock_load_key,
        mock_load_queries,
        mock_process
    ):
        """
        Test main function successful execution.

        Validates full CLI workflow.
        """
        # Setup mocks
        mock_load_key.return_value = 'test-key'
        mock_load_queries.return_value = ['Query 1', 'Query 2']
        mock_process.return_value = {
            'total_queries': 2,
            'duration': 10.0,
            'successful': 2,
            'failed': 0,
            'queries_with_citations': 2,
            'total_citations': 4
        }

        # Execute
        main()

        # Verify functions called
        mock_load_key.assert_called_once()
        mock_load_queries.assert_called_once_with('test.txt')
        mock_process.assert_called_once()

    @patch('core.batch_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt'])
    @patch('sys.exit')
    def test_main_missing_api_key_error(
        self,
        mock_exit,
        mock_load_key
    ):
        """
        Test main exits when API key not found.

        Validates error handling.
        """
        # Setup: ValueError on missing key
        mock_load_key.side_effect = ValueError('API key not found')

        # Execute
        main()

        # Verify exit called with error code
        mock_exit.assert_called_once_with(1)

    @patch('core.batch_desktop_conversation.load_queries_from_file')
    @patch('core.batch_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt'])
    @patch('sys.exit')
    def test_main_no_queries_error(
        self,
        mock_exit,
        mock_load_key,
        mock_load_queries
    ):
        """
        Test main exits when no queries found.

        Validates empty file handling.
        """
        # Setup
        mock_load_key.return_value = 'test-key'
        mock_load_queries.return_value = []  # No queries

        # Execute
        main()

        # Verify exit called
        mock_exit.assert_called_once_with(1)

    @patch('core.batch_desktop_conversation.process_batch_with_web_search')
    @patch('core.batch_desktop_conversation.load_queries_from_file')
    @patch('core.batch_desktop_conversation.load_api_key')
    @patch('sys.argv', [
        'script',
        '--queries-file', 'test.txt',
        '--output', 'custom.csv',
        '--model', 'gpt-5',
        '--delay', '2.5',
        '--config', 'custom_keys.json'
    ])
    def test_main_custom_arguments(
        self,
        mock_load_key,
        mock_load_queries,
        mock_process
    ):
        """
        Test main with custom CLI arguments.

        Validates argument parsing.
        """
        # Setup
        mock_load_key.return_value = 'test-key'
        mock_load_queries.return_value = ['Query']
        mock_process.return_value = {
            'total_queries': 1,
            'duration': 5.0,
            'successful': 1,
            'failed': 0,
            'queries_with_citations': 1,
            'total_citations': 1
        }

        # Execute
        main()

        # Verify custom args passed
        mock_load_key.assert_called_once_with('custom_keys.json')
        call_kwargs = mock_process.call_args.kwargs
        assert call_kwargs['output_file'] == 'custom.csv'
        assert call_kwargs['model'] == 'gpt-5'
        assert call_kwargs['delay'] == 2.5

    @patch('core.batch_desktop_conversation.process_batch_with_web_search')
    @patch('core.batch_desktop_conversation.load_queries_from_file')
    @patch('core.batch_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt', '--quiet'])
    def test_main_quiet_mode(
        self,
        mock_load_key,
        mock_load_queries,
        mock_process
    ):
        """
        Test main with quiet mode.

        Validates verbose suppression.
        """
        # Setup
        mock_load_key.return_value = 'test-key'
        mock_load_queries.return_value = ['Query']
        mock_process.return_value = {
            'total_queries': 1,
            'duration': 5.0,
            'successful': 1,
            'failed': 0,
            'queries_with_citations': 1,
            'total_citations': 1
        }

        # Execute
        main()

        # Verify verbose=False
        call_kwargs = mock_process.call_args.kwargs
        assert call_kwargs['verbose'] is False
