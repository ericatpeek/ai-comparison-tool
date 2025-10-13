"""
Unit tests for core/batch_dual_provider_websearch.py

Tests CLI arguments, batch processing logic, CSV output, and statistics
calculation for the dual-provider batch web search processor.
"""

import os
import sys
import csv
import pytest
from unittest.mock import patch, Mock, MagicMock, call
from datetime import datetime
from io import StringIO

from core.batch_dual_provider_websearch import (
    process_batch_dual_provider,
    print_summary,
    main
)


class TestProcessBatchDualProvider:
    """Test batch_dual_provider_websearch.process_batch_dual_provider function."""

    @patch('core.batch_dual_provider_websearch.call_gemini_grounding_api')
    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_successful_dual_provider_processing(
        self,
        mock_sleep,
        mock_openai,
        mock_gemini,
        tmp_path
    ):
        """
        Test successful processing with both providers.

        Validates that both APIs are called and results are written to CSV.
        """
        output_file = tmp_path / "output.csv"

        # Mock successful responses
        mock_openai.return_value = {
            'content': 'OpenAI response',
            'citations': [],
            'citation_urls': ['https://openai-source.com'],
            'citation_titles': ['OpenAI Source'],
            'success': True,
            'error': None
        }

        mock_gemini.return_value = {
            'content': 'Gemini response',
            'citations': [],
            'citation_urls': ['https://gemini-source.com'],
            'citation_titles': ['Gemini Source'],
            'success': True,
            'error': None
        }

        # Execute
        queries = ['Test query']
        api_keys = {'openai': 'openai-key', 'gemini': 'gemini-key'}

        stats = process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            openai_model='gpt-4o',
            gemini_model='gemini-2.5-flash',
            openai_delay=0.5,
            gemini_delay=0.5,
            verbose=False
        )

        # Verify API calls
        mock_openai.assert_called_once_with(
            prompt='Test query',
            api_key='openai-key',
            model='gpt-4o',
            verbose=False
        )

        mock_gemini.assert_called_once_with(
            prompt='Test query',
            api_key='gemini-key',
            model='gemini-2.5-flash',
            verbose=False
        )

        # Verify delays called
        assert mock_sleep.call_count == 2
        mock_sleep.assert_any_call(0.5)

        # Verify statistics
        assert stats['total_queries'] == 1
        assert stats['openai_successful'] == 1
        assert stats['openai_failed'] == 0
        assert stats['gemini_successful'] == 1
        assert stats['gemini_failed'] == 0
        assert stats['openai_with_citations'] == 1
        assert stats['gemini_with_citations'] == 1
        assert stats['openai_total_citations'] == 1
        assert stats['gemini_total_citations'] == 1
        assert 'duration' in stats

        # Verify CSV file created
        assert output_file.exists()

    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_openai_only_no_gemini_key(
        self,
        mock_sleep,
        mock_openai,
        tmp_path
    ):
        """
        Test processing with only OpenAI key (no Gemini).

        Validates that Gemini is skipped when no key provided.
        """
        output_file = tmp_path / "output.csv"

        mock_openai.return_value = {
            'content': 'OpenAI response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute with only OpenAI key
        queries = ['Test query']
        api_keys = {'openai': 'openai-key', 'gemini': None}

        stats = process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify OpenAI called
        assert mock_openai.call_count == 1

        # Verify statistics
        assert stats['openai_successful'] == 1
        assert stats['gemini_successful'] == 0
        assert stats['gemini_failed'] == 1  # Counted as failed due to no key

    @patch('core.batch_dual_provider_websearch.call_gemini_grounding_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_gemini_only_no_openai_key(
        self,
        mock_sleep,
        mock_gemini,
        tmp_path
    ):
        """
        Test processing with only Gemini key (no OpenAI).

        Validates that OpenAI is skipped when no key provided.
        """
        output_file = tmp_path / "output.csv"

        mock_gemini.return_value = {
            'content': 'Gemini response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute with only Gemini key
        queries = ['Test query']
        api_keys = {'openai': None, 'gemini': 'gemini-key'}

        stats = process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify Gemini called
        assert mock_gemini.call_count == 1

        # Verify statistics
        assert stats['gemini_successful'] == 1
        assert stats['openai_successful'] == 0
        assert stats['openai_failed'] == 1  # Counted as failed due to no key

    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_no_api_keys_available(self, mock_sleep, tmp_path):
        """
        Test behavior when no API keys are available.

        Validates early return when no providers can be used.
        """
        output_file = tmp_path / "output.csv"

        # Execute with no keys
        queries = ['Test query']
        api_keys = {'openai': None, 'gemini': None}

        stats = process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify early return (no processing)
        assert stats['total_queries'] == 1
        assert stats['openai_successful'] == 0
        assert stats['gemini_successful'] == 0

        # CSV should not be created (early return)
        assert not output_file.exists()

    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_csv_output_format(self, mock_sleep, mock_openai, tmp_path):
        """
        Test CSV output format and field names.

        Validates all expected columns are present and correctly formatted.
        """
        output_file = tmp_path / "output.csv"

        mock_openai.return_value = {
            'content': 'Test response',
            'citations': [],
            'citation_urls': ['https://url1.com', 'https://url2.com'],
            'citation_titles': ['Title 1', 'Title 2'],
            'success': True,
            'error': None
        }

        # Execute
        queries = ['Test query']
        api_keys = {'openai': 'key', 'gemini': None}

        process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            openai_model='gpt-5',
            verbose=False
        )

        # Read and verify CSV
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames

            # Verify all expected fields present
            expected_fields = [
                'timestamp', 'query_number', 'prompt',
                'openai_response', 'openai_num_citations',
                'openai_citation_urls', 'openai_citation_titles',
                'openai_success', 'openai_error',
                'gemini_response', 'gemini_num_citations',
                'gemini_citation_urls', 'gemini_citation_titles',
                'gemini_success', 'gemini_error',
                'model_openai', 'model_gemini'
            ]

            for field in expected_fields:
                assert field in fieldnames

            # Verify row content
            row = next(reader)
            assert row['query_number'] == '1'
            assert row['prompt'] == 'Test query'
            assert row['openai_response'] == 'Test response'
            assert row['openai_num_citations'] == '2'
            assert 'url1.com|url2.com' in row['openai_citation_urls']
            assert row['model_openai'] == 'gpt-5'

    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_csv_append_mode(self, mock_sleep, mock_openai, tmp_path):
        """
        Test that CSV append mode works correctly.

        Validates that processing multiple batches appends to same file.
        """
        output_file = tmp_path / "output.csv"

        mock_openai.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        api_keys = {'openai': 'key', 'gemini': None}

        # First batch
        process_batch_dual_provider(
            queries=['Query 1'],
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Second batch (should append)
        process_batch_dual_provider(
            queries=['Query 2'],
            api_keys=api_keys,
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

    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_statistics_calculation_accuracy(
        self,
        mock_sleep,
        mock_openai,
        tmp_path
    ):
        """
        Test accurate statistics calculation.

        Validates that counts and averages are calculated correctly.
        """
        output_file = tmp_path / "output.csv"

        # Mock varying responses
        responses = [
            {  # Query 1: success with 3 citations
                'content': 'Response 1',
                'citations': [],
                'citation_urls': ['u1', 'u2', 'u3'],
                'citation_titles': ['t1', 't2', 't3'],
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

        mock_openai.side_effect = responses

        # Execute
        queries = ['Q1', 'Q2', 'Q3']
        api_keys = {'openai': 'key', 'gemini': None}

        stats = process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify statistics
        assert stats['total_queries'] == 3
        assert stats['openai_successful'] == 2  # Q1 and Q2
        assert stats['openai_failed'] == 1  # Q3
        assert stats['openai_with_citations'] == 1  # Only Q1
        assert stats['openai_total_citations'] == 3  # Only from Q1

    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_rate_limiting_delays(self, mock_sleep, mock_openai, tmp_path):
        """
        Test that rate limiting delays are applied correctly.

        Validates delay behavior after API calls.
        """
        output_file = tmp_path / "output.csv"

        mock_openai.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute with custom delays
        queries = ['Q1', 'Q2']
        api_keys = {'openai': 'key', 'gemini': None}

        process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            openai_delay=2.5,
            gemini_delay=1.5,
            verbose=False
        )

        # Verify delays called with correct values
        assert mock_sleep.call_count == 2  # Once per query
        mock_sleep.assert_called_with(2.5)

    @patch('core.batch_dual_provider_websearch.call_gemini_grounding_api')
    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    def test_mixed_success_failure_handling(
        self,
        mock_sleep,
        mock_openai,
        mock_gemini,
        tmp_path
    ):
        """
        Test handling of mixed success/failure from providers.

        Validates that failures don't stop processing.
        """
        output_file = tmp_path / "output.csv"

        # OpenAI fails, Gemini succeeds
        mock_openai.return_value = {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': 'Connection timeout'
        }

        mock_gemini.return_value = {
            'content': 'Gemini response',
            'citations': [],
            'citation_urls': ['https://gemini.com'],
            'citation_titles': ['Gemini'],
            'success': True,
            'error': None
        }

        # Execute
        queries = ['Test query']
        api_keys = {'openai': 'key', 'gemini': 'key'}

        stats = process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=False
        )

        # Verify both providers attempted
        assert stats['openai_failed'] == 1
        assert stats['gemini_successful'] == 1

        # Verify CSV contains results from both
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            row = next(reader)

            assert row['openai_success'] == 'False'
            assert row['openai_error'] == 'Connection timeout'
            assert row['gemini_success'] == 'True'

    @patch('core.batch_dual_provider_websearch.call_openai_responses_api')
    @patch('core.batch_dual_provider_websearch.time.sleep')
    @patch('builtins.print')
    def test_verbose_output(self, mock_print, mock_sleep, mock_openai, tmp_path):
        """
        Test verbose mode output.

        Validates that progress messages are printed in verbose mode.
        """
        output_file = tmp_path / "output.csv"

        mock_openai.return_value = {
            'content': 'Response',
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': True,
            'error': None
        }

        # Execute with verbose=True
        queries = ['Test query']
        api_keys = {'openai': 'key', 'gemini': None}

        process_batch_dual_provider(
            queries=queries,
            api_keys=api_keys,
            output_file=str(output_file),
            verbose=True
        )

        # Verify print was called for progress
        assert mock_print.call_count >= 2
        print_calls = [str(call) for call in mock_print.call_args_list]
        assert any('Processing' in str(call) for call in print_calls)


class TestPrintSummary:
    """Test batch_dual_provider_websearch.print_summary function."""

    @patch('builtins.print')
    def test_print_summary_complete_stats(self, mock_print):
        """
        Test summary printing with complete statistics.

        Validates all stats are displayed correctly.
        """
        stats = {
            'total_queries': 10,
            'duration': 45.5,
            'openai_successful': 9,
            'openai_failed': 1,
            'openai_with_citations': 7,
            'openai_total_citations': 21,
            'gemini_successful': 8,
            'gemini_failed': 2,
            'gemini_with_citations': 6,
            'gemini_total_citations': 18
        }

        # Execute
        print_summary(stats)

        # Verify print was called
        assert mock_print.call_count > 0

        # Verify key information printed
        print_output = ' '.join([str(call[0][0]) for call in mock_print.call_args_list])
        assert '10' in print_output  # total queries
        assert '45.5' in print_output or '45.50' in print_output  # duration

    @patch('builtins.print')
    def test_print_summary_division_by_zero_protection(self, mock_print):
        """
        Test summary with zero citations doesn't cause division by zero.

        Validates edge case handling.
        """
        stats = {
            'total_queries': 5,
            'duration': 10.0,
            'openai_successful': 5,
            'openai_failed': 0,
            'openai_with_citations': 0,  # Zero citations
            'openai_total_citations': 0,
            'gemini_successful': 5,
            'gemini_failed': 0,
            'gemini_with_citations': 0,
            'gemini_total_citations': 0
        }

        # Execute (should not crash)
        print_summary(stats)

        # Verify no error occurred
        assert mock_print.call_count > 0

    @patch('builtins.print')
    def test_print_summary_average_calculation(self, mock_print):
        """
        Test that average citations per query is calculated correctly.

        Validates math in summary output.
        """
        stats = {
            'total_queries': 4,
            'duration': 20.0,
            'openai_successful': 4,
            'openai_failed': 0,
            'openai_with_citations': 2,  # 2 queries with citations
            'openai_total_citations': 6,  # 6 total citations
            'gemini_successful': 4,
            'gemini_failed': 0,
            'gemini_with_citations': 3,
            'gemini_total_citations': 9
        }

        # Execute
        print_summary(stats)

        # Verify average printed (6/2 = 3.0 for OpenAI, 9/3 = 3.0 for Gemini)
        print_output = ' '.join([str(call[0][0]) for call in mock_print.call_args_list])
        assert '3.0' in print_output


class TestMain:
    """Test batch_dual_provider_websearch.main CLI function."""

    @patch('core.batch_dual_provider_websearch.process_batch_dual_provider')
    @patch('core.batch_dual_provider_websearch.load_queries_from_file')
    @patch('core.batch_dual_provider_websearch.load_api_keys')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt'])
    def test_main_required_arguments(
        self,
        mock_load_keys,
        mock_load_queries,
        mock_process
    ):
        """
        Test main function with required arguments.

        Validates argument parsing and function calls.
        """
        # Setup mocks
        mock_load_keys.return_value = {'openai': 'key', 'gemini': 'key'}
        mock_load_queries.return_value = ['Query 1', 'Query 2']
        mock_process.return_value = {
            'total_queries': 2,
            'duration': 10.0,
            'openai_successful': 2,
            'openai_failed': 0,
            'openai_with_citations': 2,
            'openai_total_citations': 4,
            'gemini_successful': 2,
            'gemini_failed': 0,
            'gemini_with_citations': 2,
            'gemini_total_citations': 4
        }

        # Execute
        main()

        # Verify functions called
        mock_load_keys.assert_called_once()
        mock_load_queries.assert_called_once_with('test.txt')
        mock_process.assert_called_once()

    @patch('core.batch_dual_provider_websearch.load_api_keys')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt'])
    @patch('sys.exit')
    def test_main_no_api_keys_error(
        self,
        mock_exit,
        mock_load_keys
    ):
        """
        Test main exits when no API keys available.

        Validates error handling for missing credentials.
        """
        # Setup: No API keys
        mock_load_keys.return_value = {'openai': None, 'gemini': None}

        # Execute
        main()

        # Verify exit called
        mock_exit.assert_called_once_with(1)

    @patch('core.batch_dual_provider_websearch.load_queries_from_file')
    @patch('core.batch_dual_provider_websearch.load_api_keys')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt'])
    @patch('sys.exit')
    def test_main_no_queries_error(
        self,
        mock_exit,
        mock_load_keys,
        mock_load_queries
    ):
        """
        Test main exits when no queries found.

        Validates error handling for empty query files.
        """
        # Setup
        mock_load_keys.return_value = {'openai': 'key'}
        mock_load_queries.return_value = []  # No queries

        # Execute
        main()

        # Verify exit called
        mock_exit.assert_called_once_with(1)

    @patch('core.batch_dual_provider_websearch.process_batch_dual_provider')
    @patch('core.batch_dual_provider_websearch.load_queries_from_file')
    @patch('core.batch_dual_provider_websearch.load_api_keys')
    @patch('sys.argv', [
        'script',
        '--queries-file', 'test.txt',
        '--output', 'custom.csv',
        '--openai-model', 'gpt-5',
        '--gemini-model', 'gemini-2.5-pro',
        '--openai-delay', '2.0',
        '--gemini-delay', '1.5'
    ])
    def test_main_custom_arguments(
        self,
        mock_load_keys,
        mock_load_queries,
        mock_process
    ):
        """
        Test main with custom CLI arguments.

        Validates that all arguments are parsed and passed correctly.
        """
        # Setup
        mock_load_keys.return_value = {'openai': 'key', 'gemini': 'key'}
        mock_load_queries.return_value = ['Query']
        mock_process.return_value = {
            'total_queries': 1,
            'duration': 5.0,
            'openai_successful': 1,
            'openai_failed': 0,
            'openai_with_citations': 1,
            'openai_total_citations': 1,
            'gemini_successful': 1,
            'gemini_failed': 0,
            'gemini_with_citations': 1,
            'gemini_total_citations': 1
        }

        # Execute
        main()

        # Verify process called with custom args
        call_kwargs = mock_process.call_args.kwargs
        assert call_kwargs['output_file'] == 'custom.csv'
        assert call_kwargs['openai_model'] == 'gpt-5'
        assert call_kwargs['gemini_model'] == 'gemini-2.5-pro'
        assert call_kwargs['openai_delay'] == 2.0
        assert call_kwargs['gemini_delay'] == 1.5

    @patch('core.batch_dual_provider_websearch.process_batch_dual_provider')
    @patch('core.batch_dual_provider_websearch.load_queries_from_file')
    @patch('core.batch_dual_provider_websearch.load_api_keys')
    @patch('sys.argv', ['script', '--queries-file', 'test.txt', '--quiet'])
    @patch('builtins.print')
    def test_main_quiet_mode(
        self,
        mock_print,
        mock_load_keys,
        mock_load_queries,
        mock_process
    ):
        """
        Test main with quiet mode enabled.

        Validates that verbose output is suppressed.
        """
        # Setup
        mock_load_keys.return_value = {'openai': 'key'}
        mock_load_queries.return_value = ['Query']
        mock_process.return_value = {
            'total_queries': 1,
            'duration': 5.0,
            'openai_successful': 1,
            'openai_failed': 0,
            'openai_with_citations': 1,
            'openai_total_citations': 1,
            'gemini_successful': 0,
            'gemini_failed': 1,
            'gemini_with_citations': 0,
            'gemini_total_citations': 0
        }

        # Execute
        main()

        # Verify process called with verbose=False
        call_kwargs = mock_process.call_args.kwargs
        assert call_kwargs['verbose'] is False
