"""
Unit tests for api_clients.py

Tests OpenAI and Gemini API client wrapper functions with various
success cases, failure modes, and edge conditions. All API calls are mocked.
"""

import pytest
from unittest.mock import patch, Mock, MagicMock
from utils.api_clients import call_openai_responses_api, call_gemini_grounding_api


class TestCallOpenAIResponsesAPI:
    """Test OpenAI Responses API client wrapper function."""

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_openai_success_with_citations(
        self,
        mock_extract_citations,
        mock_openai_class,
        mock_openai_response_with_citations
    ):
        """
        Test successful OpenAI API call with citations.

        Validates:
        - API client initialization
        - Response creation with web_search tool
        - Citation extraction
        - Return value structure
        """
        # Setup mock client and response
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.responses.create.return_value = mock_openai_response_with_citations

        # Setup mock citation extraction
        mock_extract_citations.return_value = {
            'citations': [{'url': 'https://example.com', 'title': 'Test'}],
            'citation_urls': ['https://example.com'],
            'citation_titles': ['Test']
        }

        result = call_openai_responses_api(
            prompt="What is AI?",
            api_key="sk-test-key",
            model="gpt-4o"
        )

        # Verify API calls
        mock_openai_class.assert_called_once_with(api_key="sk-test-key")
        mock_client.responses.create.assert_called_once_with(
            model="gpt-4o",
            tools=[{"type": "web_search"}],
            input="What is AI?"
        )

        # Verify citation extraction called
        mock_extract_citations.assert_called_once_with(
            mock_openai_response_with_citations,
            "openai"
        )

        # Verify return structure
        assert result['success'] is True
        assert result['error'] is None
        assert result['content'] == "Machine learning is a subset of artificial intelligence."
        assert len(result['citations']) == 1
        assert len(result['citation_urls']) == 1
        assert len(result['citation_titles']) == 1

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_openai_success_without_citations(
        self,
        mock_extract_citations,
        mock_openai_class
    ):
        """
        Test successful OpenAI API call without citations.

        Validates handling of responses with no citation annotations.
        """
        # Setup mock client and response
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.output_text = "Response without citations."
        mock_client.responses.create.return_value = mock_response

        # Setup mock citation extraction (empty results)
        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_openai_responses_api(
            prompt="Simple query",
            api_key="sk-test-key"
        )

        assert result['success'] is True
        assert result['content'] == "Response without citations."
        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    def test_call_openai_api_error(self, mock_openai_class):
        """
        Test OpenAI API call failure handling.

        Validates error handling when API raises exception.
        """
        # Setup mock to raise exception
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.responses.create.side_effect = Exception("API Error: Invalid key")

        result = call_openai_responses_api(
            prompt="Test query",
            api_key="invalid-key"
        )

        assert result['success'] is False
        assert result['content'] is None
        assert result['error'] == "API Error: Invalid key"
        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    @patch('utils.api_clients.OPENAI_AVAILABLE', False)
    def test_call_openai_package_not_available(self):
        """
        Test behavior when openai package is not installed.

        Validates graceful handling of missing dependency.
        """
        result = call_openai_responses_api(
            prompt="Test query",
            api_key="sk-test-key"
        )

        assert result['success'] is False
        assert result['content'] is None
        assert result['error'] == 'openai package not installed'
        assert result['citations'] == []

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_openai_with_different_model(
        self,
        mock_extract_citations,
        mock_openai_class
    ):
        """
        Test OpenAI API call with non-default model.

        Validates that model parameter is correctly passed to API.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.output_text = "Response from GPT-5"
        mock_client.responses.create.return_value = mock_response

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_openai_responses_api(
            prompt="Test query",
            api_key="sk-test-key",
            model="gpt-5"
        )

        mock_client.responses.create.assert_called_once_with(
            model="gpt-5",
            tools=[{"type": "web_search"}],
            input="Test query"
        )

        assert result['success'] is True

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    @patch('builtins.print')
    def test_call_openai_verbose_mode(
        self,
        mock_print,
        mock_extract_citations,
        mock_openai_class
    ):
        """
        Test OpenAI API call with verbose output enabled.

        Validates that progress messages are printed in verbose mode.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.output_text = "Verbose response"
        mock_client.responses.create.return_value = mock_response

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': ['https://example.com'],
            'citation_titles': ['Example']
        }

        result = call_openai_responses_api(
            prompt="Test query",
            api_key="sk-test-key",
            verbose=True
        )

        # Verify print was called for progress messages
        assert mock_print.call_count >= 1
        assert result['success'] is True

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('builtins.print')
    def test_call_openai_verbose_mode_error(
        self,
        mock_print,
        mock_openai_class
    ):
        """
        Test OpenAI API call error with verbose mode.

        Validates that error messages are printed in verbose mode.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.responses.create.side_effect = Exception("Connection timeout")

        result = call_openai_responses_api(
            prompt="Test query",
            api_key="sk-test-key",
            verbose=True
        )

        # Verify error message printed
        assert mock_print.called
        assert result['success'] is False
        assert "Connection timeout" in result['error']

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_openai_response_without_output_text(
        self,
        mock_extract_citations,
        mock_openai_class
    ):
        """
        Test handling of OpenAI response without output_text attribute.

        Validates fallback to str(response) when output_text is missing.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        # Create response without output_text attribute
        mock_response = Mock(spec=[])  # No attributes
        # Set __str__ as a return value, not a Mock
        type(mock_response).__str__ = lambda self: "String representation"
        mock_client.responses.create.return_value = mock_response

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_openai_responses_api(
            prompt="Test query",
            api_key="sk-test-key"
        )

        assert result['success'] is True
        assert result['content'] == "String representation"

    @pytest.mark.parametrize("model_name", [
        "gpt-4o",
        "gpt-5",
        "gpt-5-mini",
        "gpt-5-nano",
        "o3",
        "o3-mini"
    ])
    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_openai_with_various_models(
        self,
        mock_extract_citations,
        mock_openai_class,
        model_name
    ):
        """
        Test OpenAI API calls with various model names.

        Validates that different model names are correctly passed to API.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.output_text = f"Response from {model_name}"
        mock_client.responses.create.return_value = mock_response

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_openai_responses_api(
            prompt="Test",
            api_key="sk-test",
            model=model_name
        )

        mock_client.responses.create.assert_called_once()
        call_args = mock_client.responses.create.call_args
        assert call_args.kwargs['model'] == model_name
        assert result['success'] is True


class TestCallGeminiGroundingAPI:
    """Test Gemini API with Google Search grounding client wrapper."""

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_gemini_success_with_grounding(
        self,
        mock_extract_citations,
        mock_types,
        mock_client_class,
        mock_gemini_response_with_grounding
    ):
        """
        Test successful Gemini API call with grounding.

        Validates:
        - Client initialization
        - Grounding tool configuration
        - Response generation
        - Citation extraction
        """
        # Setup mock client
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.return_value = mock_gemini_response_with_grounding

        # Setup mock types
        mock_google_search = Mock()
        mock_types.GoogleSearch.return_value = mock_google_search
        mock_tool = Mock()
        mock_types.Tool.return_value = mock_tool
        mock_config = Mock()
        mock_types.GenerateContentConfig.return_value = mock_config

        # Setup mock citation extraction
        mock_extract_citations.return_value = {
            'citations': [{'url': 'https://example.com', 'title': 'Test'}],
            'citation_urls': ['https://example.com'],
            'citation_titles': ['Test']
        }

        result = call_gemini_grounding_api(
            prompt="What is quantum computing?",
            api_key="test-gemini-key",
            model="gemini-2.5-flash"
        )

        # Verify client initialization
        mock_client_class.assert_called_once_with(api_key="test-gemini-key")

        # Verify grounding tool creation
        mock_types.GoogleSearch.assert_called_once()
        mock_types.Tool.assert_called_once_with(google_search=mock_google_search)
        mock_types.GenerateContentConfig.assert_called_once_with(tools=[mock_tool])

        # Verify API call
        mock_client.models.generate_content.assert_called_once_with(
            model="gemini-2.5-flash",
            contents="What is quantum computing?",
            config=mock_config
        )

        # Verify citation extraction
        mock_extract_citations.assert_called_once_with(
            mock_gemini_response_with_grounding,
            "gemini"
        )

        # Verify return structure
        assert result['success'] is True
        assert result['error'] is None
        assert result['content'] == "Quantum computing uses quantum mechanics principles."
        assert len(result['citations']) == 1

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_gemini_success_without_grounding(
        self,
        mock_extract_citations,
        mock_types,
        mock_client_class
    ):
        """
        Test successful Gemini API call without grounding results.

        Validates handling of responses with no grounding chunks.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.text = "Response without grounding."
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_gemini_grounding_api(
            prompt="Simple query",
            api_key="test-key"
        )

        assert result['success'] is True
        assert result['content'] == "Response without grounding."
        assert result['citations'] == []

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    def test_call_gemini_api_error(self, mock_client_class):
        """
        Test Gemini API call failure handling.

        Validates error handling when API raises exception.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.side_effect = Exception("API Error: Invalid key")

        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="invalid-key"
        )

        assert result['success'] is False
        assert result['content'] is None
        assert result['error'] == "API Error: Invalid key"
        assert result['citations'] == []

    @patch('utils.api_clients.GEMINI_AVAILABLE', False)
    def test_call_gemini_package_not_available(self):
        """
        Test behavior when google-genai package is not installed.

        Validates graceful handling of missing dependency.
        """
        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="test-key"
        )

        assert result['success'] is False
        assert result['content'] is None
        assert result['error'] == 'google-genai package not installed'
        assert result['citations'] == []

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_gemini_with_different_model(
        self,
        mock_extract_citations,
        mock_types,
        mock_client_class
    ):
        """
        Test Gemini API call with non-default model.

        Validates that model parameter is correctly passed to API.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.text = "Response from custom model"
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="test-key",
            model="gemini-1.5-pro"
        )

        mock_client.models.generate_content.assert_called_once()
        call_args = mock_client.models.generate_content.call_args
        assert call_args.kwargs['model'] == "gemini-1.5-pro"
        assert result['success'] is True

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    @patch('builtins.print')
    def test_call_gemini_verbose_mode(
        self,
        mock_print,
        mock_extract_citations,
        mock_types,
        mock_client_class
    ):
        """
        Test Gemini API call with verbose output enabled.

        Validates that progress messages are printed in verbose mode.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.text = "Verbose response"
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': ['https://example.com'],
            'citation_titles': ['Example']
        }

        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="test-key",
            verbose=True
        )

        # Verify print was called
        assert mock_print.call_count >= 1
        assert result['success'] is True

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('builtins.print')
    def test_call_gemini_verbose_mode_error(
        self,
        mock_print,
        mock_client_class
    ):
        """
        Test Gemini API call error with verbose mode.

        Validates that error messages are printed in verbose mode.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.side_effect = Exception("Network error")

        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="test-key",
            verbose=True
        )

        # Verify error message printed
        assert mock_print.called
        assert result['success'] is False
        assert "Network error" in result['error']

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_gemini_response_without_text_attribute(
        self,
        mock_extract_citations,
        mock_types,
        mock_client_class
    ):
        """
        Test handling of Gemini response without text attribute.

        Validates fallback to str(response) when text is missing.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        mock_response = Mock(spec=[])  # No text attribute
        # Set __str__ as a return value, not a Mock
        type(mock_response).__str__ = lambda self: "String representation"
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="test-key"
        )

        assert result['success'] is True
        assert result['content'] == "String representation"

    @pytest.mark.parametrize("model_name", [
        "gemini-2.5-flash",
        "gemini-1.5-pro",
        "gemini-1.5-pro-latest",
        "gemini-pro"
    ])
    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_gemini_with_various_models(
        self,
        mock_extract_citations,
        mock_types,
        mock_client_class,
        model_name
    ):
        """
        Test Gemini API calls with various model names.

        Validates that different model names are correctly passed to API.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.text = f"Response from {model_name}"
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_gemini_grounding_api(
            prompt="Test",
            api_key="test",
            model=model_name
        )

        call_args = mock_client.models.generate_content.call_args
        assert call_args.kwargs['model'] == model_name
        assert result['success'] is True

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_call_gemini_empty_prompt(
        self,
        mock_extract_citations,
        mock_types,
        mock_client_class
    ):
        """
        Test Gemini API call with empty prompt string.

        Validates handling of empty input.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.text = "Response to empty prompt"
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract_citations.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_gemini_grounding_api(
            prompt="",
            api_key="test-key"
        )

        # Should still call API with empty string
        mock_client.models.generate_content.assert_called_once()
        call_args = mock_client.models.generate_content.call_args
        assert call_args.kwargs['contents'] == ""
        assert result['success'] is True


class TestAPIClientsIntegration:
    """Test integration scenarios between API clients."""

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    def test_openai_empty_prompt(self, mock_openai_class):
        """
        Test OpenAI API call with empty prompt string.

        Validates handling of empty input.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.output_text = "Response to empty prompt"
        mock_response.annotations = []
        mock_client.responses.create.return_value = mock_response

        result = call_openai_responses_api(
            prompt="",
            api_key="test-key"
        )

        # Should still call API with empty string
        mock_client.responses.create.assert_called_once()
        call_args = mock_client.responses.create.call_args
        assert call_args.kwargs['input'] == ""
        assert result['success'] is True

    @pytest.mark.parametrize("api_function,package_flag", [
        (call_openai_responses_api, 'OPENAI_AVAILABLE'),
        (call_gemini_grounding_api, 'GEMINI_AVAILABLE')
    ])
    def test_api_package_unavailable_consistent_response(self, api_function, package_flag):
        """
        Test that both APIs return consistent error structure when unavailable.

        Validates consistent error handling across different API clients.
        """
        with patch(f'utils.api_clients.{package_flag}', False):
            result = api_function(
                prompt="Test",
                api_key="test-key"
            )

            # All should have same error structure
            assert result['success'] is False
            assert result['content'] is None
            assert isinstance(result['error'], str)
            assert 'not installed' in result['error']
            assert result['citations'] == []
            assert result['citation_urls'] == []
            assert result['citation_titles'] == []


class TestAPIClientsEdgeCases:
    """Test edge cases and error scenarios for API clients."""

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    def test_openai_network_timeout(self, mock_openai_class):
        """
        Test OpenAI API call with network timeout.

        Validates timeout error handling.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.responses.create.side_effect = Exception("Connection timeout")

        result = call_openai_responses_api(
            prompt="Test query",
            api_key="test-key"
        )

        assert result['success'] is False
        assert result['content'] is None
        assert "timeout" in result['error'].lower()

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    def test_openai_api_quota_exceeded(self, mock_openai_class):
        """
        Test OpenAI API with quota/rate limit error.

        Validates 429 error handling.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.responses.create.side_effect = Exception("Rate limit exceeded (429)")

        result = call_openai_responses_api(
            prompt="Test query",
            api_key="test-key"
        )

        assert result['success'] is False
        assert "429" in result['error'] or "Rate limit" in result['error']

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_openai_extremely_large_response(
        self,
        mock_extract,
        mock_openai_class
    ):
        """
        Test OpenAI with extremely large response.

        Validates memory handling.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        # Create very large response (10MB of text)
        large_text = "x" * (10 * 1024 * 1024)
        mock_response = Mock()
        mock_response.output_text = large_text

        mock_client.responses.create.return_value = mock_response
        mock_extract.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_openai_responses_api(
            prompt="Test",
            api_key="test-key"
        )

        assert result['success'] is True
        assert len(result['content']) > 10_000_000

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_openai_unicode_in_prompt(
        self,
        mock_extract,
        mock_openai_class
    ):
        """
        Test OpenAI with Unicode characters in prompt.

        Validates international character support.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.output_text = "Response with unicode: 你好 🌍"
        mock_client.responses.create.return_value = mock_response

        mock_extract.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        # Unicode prompt
        result = call_openai_responses_api(
            prompt="¿Qué es AI? 机器学习 🤖",
            api_key="test-key"
        )

        assert result['success'] is True
        assert "你好" in result['content']

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    def test_openai_empty_api_key(self, mock_openai_class):
        """
        Test OpenAI with empty string API key.

        Validates key validation.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.responses.create.side_effect = Exception("Invalid API key")

        result = call_openai_responses_api(
            prompt="Test",
            api_key=""
        )

        assert result['success'] is False
        assert result['error'] is not None

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    def test_openai_none_api_key(self, mock_openai_class):
        """
        Test OpenAI with None as API key.

        Validates None handling.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.responses.create.side_effect = Exception("API key required")

        result = call_openai_responses_api(
            prompt="Test",
            api_key=None
        )

        assert result['success'] is False

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    def test_gemini_network_timeout(self, mock_client_class):
        """
        Test Gemini API with network timeout.

        Validates timeout error handling.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.side_effect = Exception("Connection timeout")

        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="test-key"
        )

        assert result['success'] is False
        assert "timeout" in result['error'].lower()

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    def test_gemini_api_quota_exceeded(self, mock_client_class):
        """
        Test Gemini API with quota exceeded error.

        Validates quota error handling.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.side_effect = Exception("Quota exceeded")

        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="test-key"
        )

        assert result['success'] is False
        assert "Quota" in result['error'] or "quota" in result['error']

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_gemini_extremely_large_response(
        self,
        mock_extract,
        mock_types,
        mock_client_class
    ):
        """
        Test Gemini with extremely large response.

        Validates memory handling.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        # Create very large response
        large_text = "y" * (10 * 1024 * 1024)
        mock_response = Mock()
        mock_response.text = large_text
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_gemini_grounding_api(
            prompt="Test",
            api_key="test-key"
        )

        assert result['success'] is True
        assert len(result['content']) > 10_000_000

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    @patch('utils.api_clients.types')
    @patch('utils.api_clients.extract_citations_unified')
    def test_gemini_unicode_in_prompt(
        self,
        mock_extract,
        mock_types,
        mock_client_class
    ):
        """
        Test Gemini with Unicode characters in prompt.

        Validates international character support.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.text = "Réponse avec unicode: 日本語"
        mock_client.models.generate_content.return_value = mock_response

        mock_types.GoogleSearch.return_value = Mock()
        mock_types.Tool.return_value = Mock()
        mock_types.GenerateContentConfig.return_value = Mock()

        mock_extract.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        # Unicode prompt
        result = call_gemini_grounding_api(
            prompt="Was ist KI? 人工智能 🚀",
            api_key="test-key"
        )

        assert result['success'] is True
        assert "日本語" in result['content']

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    def test_gemini_empty_api_key(self, mock_client_class):
        """
        Test Gemini with empty string API key.

        Validates key validation.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.side_effect = Exception("Invalid API key")

        result = call_gemini_grounding_api(
            prompt="Test",
            api_key=""
        )

        assert result['success'] is False

    @patch('utils.api_clients.GEMINI_AVAILABLE', True)
    @patch('utils.api_clients.genai.Client')
    def test_gemini_none_api_key(self, mock_client_class):
        """
        Test Gemini with None as API key.

        Validates None handling.
        """
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.models.generate_content.side_effect = Exception("API key required")

        result = call_gemini_grounding_api(
            prompt="Test",
            api_key=None
        )

        assert result['success'] is False

    @patch('utils.api_clients.OPENAI_AVAILABLE', True)
    @patch('utils.api_clients.OpenAI')
    @patch('utils.api_clients.extract_citations_unified')
    def test_openai_malformed_response_structure(
        self,
        mock_extract,
        mock_openai_class
    ):
        """
        Test OpenAI with malformed response structure.

        Validates resilience to unexpected response formats.
        """
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        # Response with unexpected structure
        mock_response = Mock(spec=[])  # No expected attributes
        type(mock_response).__str__ = lambda self: "Malformed response"

        mock_client.responses.create.return_value = mock_response
        mock_extract.return_value = {
            'citations': [],
            'citation_urls': [],
            'citation_titles': []
        }

        result = call_openai_responses_api(
            prompt="Test",
            api_key="test-key"
        )

        # Should fall back to str(response)
        assert result['success'] is True
        assert result['content'] == "Malformed response"
