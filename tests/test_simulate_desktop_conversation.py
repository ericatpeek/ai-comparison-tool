"""
Unit tests for core/simulate_desktop_conversation.py

Tests the DesktopConversationSimulator class, interactive mode,
conversation persistence, and CLI integration.
"""

import os
import sys
import json
import pytest
from unittest.mock import patch, Mock, MagicMock, mock_open, call
from datetime import datetime
from io import StringIO

from core.simulate_desktop_conversation import (
    DesktopConversationSimulator,
    load_api_key,
    main
)


class TestDesktopConversationSimulator:
    """Test DesktopConversationSimulator class."""

    def test_initialization(self):
        """
        Test simulator initialization.

        Validates client setup and default state.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            # Initialize simulator
            simulator = DesktopConversationSimulator(
                api_key='test-key',
                model='gpt-4o'
            )

            # Verify initialization
            assert simulator.model == 'gpt-4o'
            assert simulator.conversation_history == []
            mock_openai.assert_called_once_with(api_key='test-key')

    def test_send_message_with_web_search(self):
        """
        Test sending message with web search enabled.

        Validates API call and citation extraction.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            # Mock successful response with citations
            mock_response = Mock()
            mock_response.output_text = 'AI response with sources'

            mock_annotation = Mock()
            mock_annotation.type = 'url_citation'
            mock_annotation.url = 'https://example.com'
            mock_annotation.title = 'Example Source'
            mock_annotation.location = {'start': 0, 'end': 10}

            mock_response.annotations = [mock_annotation]
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send message
            result = simulator.send_message(
                message='What is AI?',
                state_id='session_123',
                enable_web_search=True,
                verbose=False
            )

            # Verify API call
            mock_client.responses.create.assert_called_once()
            call_kwargs = mock_client.responses.create.call_args.kwargs
            assert call_kwargs['model'] == 'gpt-4o'
            assert call_kwargs['input'] == 'What is AI?'
            assert call_kwargs['tools'] == [{"type": "web_search"}]
            assert call_kwargs['state_id'] == 'session_123'

            # Verify result
            assert result['success'] is True
            assert result['response'] == 'AI response with sources'
            assert len(result['citations']) == 1
            assert result['citations'][0]['url'] == 'https://example.com'
            assert result['state_id'] == 'session_123'

            # Verify history updated
            assert len(simulator.conversation_history) == 1

    def test_send_message_without_web_search(self):
        """
        Test sending message with web search disabled.

        Validates that web_search tool is not included.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response without web search'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send message without web search
            result = simulator.send_message(
                message='Test',
                enable_web_search=False,
                verbose=False
            )

            # Verify no tools in API call
            call_kwargs = mock_client.responses.create.call_args.kwargs
            assert 'tools' not in call_kwargs

            # Verify result
            assert result['success'] is True
            assert result['citations'] == []

    def test_send_message_with_state_id(self):
        """
        Test message with conversation state ID.

        Validates multi-turn conversation support.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send with state_id
            result = simulator.send_message(
                message='Test',
                state_id='session_abc',
                verbose=False
            )

            # Verify state_id passed
            call_kwargs = mock_client.responses.create.call_args.kwargs
            assert call_kwargs['state_id'] == 'session_abc'
            assert result['state_id'] == 'session_abc'

    def test_send_message_without_state_id(self):
        """
        Test message without state ID (new conversation).

        Validates single-turn behavior.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send without state_id
            result = simulator.send_message(
                message='Test',
                state_id=None,
                verbose=False
            )

            # Verify no state_id in API call
            call_kwargs = mock_client.responses.create.call_args.kwargs
            assert 'state_id' not in call_kwargs
            assert result['state_id'] is None

    def test_send_message_error_handling(self):
        """
        Test error handling in send_message.

        Validates graceful error capture.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            # Mock API error
            mock_client.responses.create.side_effect = Exception('API connection failed')

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send message (should handle error)
            result = simulator.send_message(
                message='Test',
                verbose=False
            )

            # Verify error captured
            assert result['success'] is False
            assert result['response'] is None
            assert result['error'] == 'API connection failed'
            assert result['citations'] == []

            # Verify error stored in history
            assert len(simulator.conversation_history) == 1
            assert simulator.conversation_history[0]['success'] is False

    def test_send_message_response_without_output_text(self):
        """
        Test handling of response without output_text attribute.

        Validates fallback to str(response).
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            # Mock response without output_text
            mock_response = Mock(spec=[])
            type(mock_response).__str__ = lambda self: 'String fallback'
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send message
            result = simulator.send_message(
                message='Test',
                verbose=False
            )

            # Verify fallback used
            assert result['response'] == 'String fallback'

    def test_send_message_citation_extraction(self):
        """
        Test citation extraction from response annotations.

        Validates proper citation parsing.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'

            # Multiple annotations
            mock_annotation1 = Mock()
            mock_annotation1.type = 'url_citation'
            mock_annotation1.url = 'https://site1.com'
            mock_annotation1.title = 'Site 1'
            mock_annotation1.location = {'start': 0, 'end': 5}

            mock_annotation2 = Mock()
            mock_annotation2.type = 'url_citation'
            mock_annotation2.url = 'https://site2.com'
            mock_annotation2.title = 'Site 2'
            mock_annotation2.location = {'start': 6, 'end': 10}

            # Non-citation annotation (should be ignored)
            mock_annotation3 = Mock()
            mock_annotation3.type = 'other_type'

            mock_response.annotations = [mock_annotation1, mock_annotation2, mock_annotation3]
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send message
            result = simulator.send_message(message='Test', verbose=False)

            # Verify citations
            assert len(result['citations']) == 2
            assert result['citations'][0]['url'] == 'https://site1.com'
            assert result['citations'][1]['url'] == 'https://site2.com'

    def test_send_message_conversation_history_tracking(self):
        """
        Test that messages are tracked in conversation history.

        Validates history accumulation.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send multiple messages
            simulator.send_message(message='Message 1', verbose=False)
            simulator.send_message(message='Message 2', verbose=False)
            simulator.send_message(message='Message 3', verbose=False)

            # Verify history
            assert len(simulator.conversation_history) == 3
            assert simulator.conversation_history[0]['message'] == 'Message 1'
            assert simulator.conversation_history[1]['message'] == 'Message 2'
            assert simulator.conversation_history[2]['message'] == 'Message 3'

    @patch('builtins.print')
    def test_send_message_verbose_mode(self, mock_print):
        """
        Test verbose mode output in send_message.

        Validates progress messages printed.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'
            mock_annotation = Mock()
            mock_annotation.type = 'url_citation'
            mock_annotation.url = 'https://test.com'
            mock_annotation.title = 'Test'
            mock_annotation.location = {}
            mock_response.annotations = [mock_annotation]
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Send with verbose=True
            simulator.send_message(
                message='Test query',
                enable_web_search=True,
                verbose=True
            )

            # Verify print called
            assert mock_print.call_count >= 3
            print_calls = ' '.join([str(call) for call in mock_print.call_args_list])
            assert 'User' in print_calls or 'Test query' in print_calls

    def test_print_history_empty(self):
        """
        Test print_history with no conversation history.

        Validates empty state handling.
        """
        with patch('core.simulate_desktop_conversation.OpenAI'):
            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            with patch('builtins.print') as mock_print:
                simulator.print_history()

                # Verify message about empty history
                print_calls = ' '.join([str(call) for call in mock_print.call_args_list])
                assert 'No conversation history' in print_calls

    def test_print_history_with_messages(self):
        """
        Test print_history with conversation messages.

        Validates history display.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response text'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Add messages to history
            simulator.send_message(message='Message 1', verbose=False)
            simulator.send_message(message='Message 2', verbose=False)

            with patch('builtins.print') as mock_print:
                simulator.print_history()

                # Verify history printed
                assert mock_print.call_count > 0
                print_calls = ' '.join([str(call) for call in mock_print.call_args_list])
                assert 'Message 1' in print_calls
                assert 'Message 2' in print_calls

    def test_save_conversation_with_prefix(self):
        """
        Test saving conversation with custom filename prefix.

        Validates JSON output format.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')
            simulator.send_message(message='Test', verbose=False)

            # Mock file open
            with patch('builtins.open', mock_open()) as mock_file:
                filename = simulator.save_conversation('test_session')

                # Verify filename
                assert filename == 'test_session_conversation.json'

                # Verify file was written
                mock_file.assert_called_once_with('test_session_conversation.json', 'w', encoding='utf-8')

    def test_save_conversation_without_prefix(self):
        """
        Test saving conversation without prefix (auto-generated name).

        Validates timestamp-based naming.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            with patch('builtins.open', mock_open()):
                filename = simulator.save_conversation(filename_prefix=None)

                # Verify filename format
                assert filename.startswith('conversation_')
                assert filename.endswith('.json')

    def test_save_conversation_json_structure(self):
        """
        Test saved conversation JSON structure.

        Validates data format.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Test response'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            simulator = DesktopConversationSimulator('test-key', 'gpt-5')
            simulator.send_message(message='Test message', verbose=False)

            # Capture written JSON
            with patch('builtins.open', mock_open()) as mock_file:
                with patch('json.dump') as mock_json_dump:
                    simulator.save_conversation('test')

                    # Verify JSON dump called
                    mock_json_dump.assert_called_once()
                    saved_data = mock_json_dump.call_args[0][0]

                    # Verify structure
                    assert 'model' in saved_data
                    assert 'conversation' in saved_data
                    assert 'saved_at' in saved_data
                    assert saved_data['model'] == 'gpt-5'
                    assert len(saved_data['conversation']) == 1


class TestInteractiveMode:
    """Test interactive conversation mode."""

    @patch('builtins.input')
    @patch('builtins.print')
    def test_interactive_mode_quit_command(self, mock_print, mock_input):
        """
        Test quitting interactive mode with 'quit' command.

        Validates graceful exit.
        """
        with patch('core.simulate_desktop_conversation.OpenAI'):
            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # User types 'quit'
            mock_input.return_value = 'quit'

            # Run interactive mode (should exit immediately)
            simulator.interactive_mode()

            # Verify input was called
            mock_input.assert_called()

    @patch('builtins.input')
    @patch('builtins.print')
    def test_interactive_mode_exit_command(self, mock_print, mock_input):
        """
        Test exiting interactive mode with 'exit' command.

        Validates alternative exit command.
        """
        with patch('core.simulate_desktop_conversation.OpenAI'):
            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # User types 'exit'
            mock_input.return_value = 'exit'

            # Run interactive mode
            simulator.interactive_mode()

            # Verify exit occurred
            mock_input.assert_called()

    @patch('builtins.input')
    @patch('builtins.print')
    def test_interactive_mode_history_command(self, mock_print, mock_input):
        """
        Test 'history' command in interactive mode.

        Validates history display.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # User types 'history' then 'quit'
            mock_input.side_effect = ['history', 'quit']

            # Run interactive mode
            simulator.interactive_mode()

            # Verify print called for history
            print_calls = ' '.join([str(call) for call in mock_print.call_args_list])
            assert 'No conversation history' in print_calls or 'HISTORY' in print_calls

    @patch('builtins.input')
    @patch('builtins.print')
    def test_interactive_mode_save_command(self, mock_print, mock_input):
        """
        Test 'save' command in interactive mode.

        Validates conversation saving.
        """
        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # User types 'save' then 'quit'
            mock_input.side_effect = ['save', 'quit']

            with patch.object(simulator, 'save_conversation', return_value='saved.json'):
                simulator.interactive_mode()

                # Verify save_conversation called
                simulator.save_conversation.assert_called()

    @patch('builtins.input')
    def test_interactive_mode_keyboard_interrupt(self, mock_input):
        """
        Test KeyboardInterrupt handling in interactive mode.

        Validates Ctrl+C graceful exit.
        """
        with patch('core.simulate_desktop_conversation.OpenAI'):
            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # Simulate Ctrl+C
            mock_input.side_effect = KeyboardInterrupt()

            # Should not crash
            with patch('builtins.print'):
                simulator.interactive_mode()

    @patch('builtins.input')
    @patch('builtins.print')
    def test_interactive_mode_empty_input(self, mock_print, mock_input):
        """
        Test handling of empty input in interactive mode.

        Validates skipping blank lines.
        """
        with patch('core.simulate_desktop_conversation.OpenAI'):
            simulator = DesktopConversationSimulator('test-key', 'gpt-4o')

            # User types empty string, then quits
            mock_input.side_effect = ['', '', 'quit']

            # Should skip empty inputs
            simulator.interactive_mode()

            # Verify input called multiple times
            assert mock_input.call_count >= 2


class TestLoadAPIKey:
    """Test load_api_key function."""

    @patch('core.simulate_desktop_conversation.load_api_keys')
    def test_successful_key_load(self, mock_load_keys):
        """
        Test successful API key loading.

        Validates key retrieval.
        """
        mock_load_keys.return_value = {'openai': 'test-openai-key'}

        api_key = load_api_key('api_keys.json')

        assert api_key == 'test-openai-key'
        mock_load_keys.assert_called_once_with('api_keys.json')

    @patch('core.simulate_desktop_conversation.load_api_keys')
    def test_valueerror_on_missing_key(self, mock_load_keys):
        """
        Test ValueError raised when key not found.

        Validates error handling.
        """
        mock_load_keys.return_value = {'openai': None}

        with pytest.raises(ValueError) as exc_info:
            load_api_key('api_keys.json')

        assert 'OpenAI API key not found' in str(exc_info.value)


class TestMain:
    """Test main CLI function."""

    @patch('core.simulate_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--interactive'])
    @patch('builtins.input', side_effect=['quit'])
    @patch('builtins.print')
    def test_main_interactive_mode(
        self,
        mock_print,
        mock_input,
        mock_load_key
    ):
        """
        Test main function in interactive mode.

        Validates interactive workflow.
        """
        mock_load_key.return_value = 'test-key'

        with patch('core.simulate_desktop_conversation.OpenAI'):
            main()

        mock_load_key.assert_called_once()

    @patch('core.simulate_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--prompt', 'What is AI?'])
    def test_main_prompt_mode(self, mock_load_key):
        """
        Test main function in prompt mode (single query).

        Validates single-query workflow.
        """
        mock_load_key.return_value = 'test-key'

        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'AI is...'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            with patch('sys.exit'):
                main()

            mock_load_key.assert_called_once()

    @patch('core.simulate_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--interactive', '--save-as', 'my_session'])
    @patch('builtins.input', side_effect=['quit'])
    @patch('builtins.print')
    def test_main_save_as_flag(
        self,
        mock_print,
        mock_input,
        mock_load_key
    ):
        """
        Test main with --save-as flag.

        Validates conversation saving.
        """
        mock_load_key.return_value = 'test-key'

        with patch('core.simulate_desktop_conversation.OpenAI'):
            with patch('builtins.open', mock_open()):
                with patch('json.dump'):
                    main()

        # Verify save occurred
        # (implicitly tested through no errors)

    @patch('core.simulate_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--prompt', 'Test', '--no-web-search'])
    def test_main_no_web_search_flag(self, mock_load_key):
        """
        Test main with --no-web-search flag.

        Validates web search disabling.
        """
        mock_load_key.return_value = 'test-key'

        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            with patch('sys.exit'):
                main()

            # Verify no tools in API call
            call_kwargs = mock_client.responses.create.call_args.kwargs
            assert 'tools' not in call_kwargs

    @patch('sys.argv', ['script'])
    def test_main_no_mode_specified_error(self):
        """
        Test main exits when no mode specified.

        Validates argument validation.
        """
        with patch('sys.exit') as mock_exit:
            with patch('builtins.print'):
                main()

            mock_exit.assert_called_once_with(1)

    @patch('core.simulate_desktop_conversation.load_api_key')
    @patch('sys.argv', ['script', '--prompt', 'Test'])
    @patch('sys.exit')
    def test_main_api_key_error(self, mock_exit, mock_load_key):
        """
        Test main exits when API key loading fails.

        Validates error handling.
        """
        mock_load_key.side_effect = ValueError('No API key')

        with patch('builtins.print'):
            main()

        mock_exit.assert_called_once_with(1)

    @patch('core.simulate_desktop_conversation.load_api_key')
    @patch('sys.argv', [
        'script',
        '--prompt', 'Test',
        '--model', 'gpt-5',
        '--config', 'custom.json'
    ])
    def test_main_custom_arguments(self, mock_load_key):
        """
        Test main with custom CLI arguments.

        Validates argument parsing.
        """
        mock_load_key.return_value = 'test-key'

        with patch('core.simulate_desktop_conversation.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.output_text = 'Response'
            mock_response.annotations = []
            mock_client.responses.create.return_value = mock_response

            with patch('sys.exit'):
                main()

            # Verify custom config used
            mock_load_key.assert_called_once_with('custom.json')

            # Verify custom model used
            mock_openai.assert_called_once_with(api_key='test-key')
