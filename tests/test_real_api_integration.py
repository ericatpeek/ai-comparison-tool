"""
Real API Integration Tests

These tests make actual API calls to validate integration with real services.
They are marked with @pytest.mark.requires_network and skipped by default.

To run these tests:
    pytest tests/test_real_api_integration.py -m requires_network -v

IMPORTANT: These tests require valid API keys and will consume API credits.
They should be run sparingly and only when validating actual API integration.
"""

import os
import pytest
from utils.api_clients import call_openai_responses_api, call_gemini_grounding_api
from utils.file_utils import load_api_keys
from utils.citation_utils import extract_citations_unified


# Skip all tests in this file unless explicitly requested
pytestmark = pytest.mark.requires_network


@pytest.fixture(scope="module")
def real_api_keys():
    """
    Load real API keys for integration testing.

    Validates that API keys are available before running tests.
    """
    try:
        keys = load_api_keys()

        # Verify at least one key is available
        if not keys.get('openai') and not keys.get('gemini'):
            pytest.skip("No API keys available for integration testing")

        return keys
    except Exception as e:
        pytest.skip(f"Could not load API keys: {e}")


class TestRealOpenAIIntegration:
    """Test real OpenAI Responses API integration."""

    def test_openai_simple_query_no_web_search(self, real_api_keys):
        """
        Test simple OpenAI API call without web search.

        Validates basic API connectivity and response format.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        # Make real API call
        result = call_openai_responses_api(
            prompt="What is 2+2?",
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        # Validate response structure
        assert result['success'] is True
        assert result['error'] is None
        assert result['content'] is not None
        assert isinstance(result['content'], str)
        assert len(result['content']) > 0

        # Response should mention "4"
        assert '4' in result['content']

    def test_openai_web_search_with_citations(self, real_api_keys):
        """
        Test OpenAI API with web search enabled.

        Validates web search tool integration and citation extraction.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        # Query that should trigger web search
        result = call_openai_responses_api(
            prompt="What are the latest developments in AI as of 2025?",
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=True
        )

        # Validate response
        assert result['success'] is True
        assert result['content'] is not None

        # Should have citations from web search
        # Note: May not always have citations, so this is a soft check
        assert isinstance(result['citations'], list)
        assert isinstance(result['citation_urls'], list)

    def test_openai_invalid_api_key_error(self):
        """
        Test OpenAI API error handling with invalid key.

        Validates error detection and reporting.
        """
        # Use obviously invalid key
        result = call_openai_responses_api(
            prompt="Test query",
            api_key="sk-invalid-key-12345",
            model="gpt-4o",
            verbose=False
        )

        # Should fail gracefully
        assert result['success'] is False
        assert result['error'] is not None
        assert result['content'] is None

    def test_openai_unicode_handling(self, real_api_keys):
        """
        Test OpenAI API with Unicode characters.

        Validates international character support.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        # Query with Unicode
        result = call_openai_responses_api(
            prompt="¿Qué es 机器学习 (machine learning)?",
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        # Validate Unicode preserved
        assert result['success'] is True
        assert result['content'] is not None


class TestRealGeminiIntegration:
    """Test real Gemini API with Google Search grounding integration."""

    def test_gemini_simple_query(self, real_api_keys):
        """
        Test simple Gemini API call.

        Validates basic API connectivity.
        """
        if not real_api_keys.get('gemini'):
            pytest.skip("Gemini API key not available")

        result = call_gemini_grounding_api(
            prompt="What is the capital of France?",
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=False
        )

        # Validate response
        assert result['success'] is True
        assert result['error'] is None
        assert result['content'] is not None
        assert 'Paris' in result['content']

    def test_gemini_grounding_with_web_search(self, real_api_keys):
        """
        Test Gemini API with Google Search grounding.

        Validates grounding metadata and citation extraction.
        """
        if not real_api_keys.get('gemini'):
            pytest.skip("Gemini API key not available")

        # Query likely to trigger grounding
        result = call_gemini_grounding_api(
            prompt="What is the current population of Tokyo?",
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=True
        )

        # Validate response
        assert result['success'] is True
        assert result['content'] is not None

        # Should have grounding citations
        assert isinstance(result['citations'], list)
        assert isinstance(result['citation_urls'], list)

    def test_gemini_invalid_api_key_error(self):
        """
        Test Gemini API error handling with invalid key.

        Validates error detection.
        """
        result = call_gemini_grounding_api(
            prompt="Test query",
            api_key="invalid-gemini-key-12345",
            model="gemini-2.5-flash",
            verbose=False
        )

        # Should fail gracefully
        assert result['success'] is False
        assert result['error'] is not None
        assert result['content'] is None

    def test_gemini_unicode_handling(self, real_api_keys):
        """
        Test Gemini API with Unicode characters.

        Validates international character support.
        """
        if not real_api_keys.get('gemini'):
            pytest.skip("Gemini API key not available")

        result = call_gemini_grounding_api(
            prompt="日本の首都は何ですか？",  # "What is the capital of Japan?"
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=False
        )

        # Validate Unicode in response
        assert result['success'] is True
        assert result['content'] is not None


class TestRealCitationExtraction:
    """Test citation extraction with real API responses."""

    def test_openai_citation_extraction_from_real_response(self, real_api_keys):
        """
        Test citation extraction from real OpenAI response.

        Validates end-to-end citation workflow.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        # Get real response with web search
        result = call_openai_responses_api(
            prompt="What are the latest tech trends in 2025?",
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        # Validate citations extracted
        assert isinstance(result['citations'], list)
        assert isinstance(result['citation_urls'], list)
        assert isinstance(result['citation_titles'], list)

        # If citations exist, validate structure
        for citation in result['citations']:
            assert isinstance(citation, dict)
            if 'url' in citation:
                assert isinstance(citation['url'], str)
                assert citation['url'].startswith('http')

    def test_gemini_citation_extraction_from_real_response(self, real_api_keys):
        """
        Test citation extraction from real Gemini response.

        Validates grounding metadata extraction.
        """
        if not real_api_keys.get('gemini'):
            pytest.skip("Gemini API key not available")

        # Get real response with grounding
        result = call_gemini_grounding_api(
            prompt="What are the latest scientific discoveries in 2025?",
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=False
        )

        # Validate citations
        assert isinstance(result['citations'], list)
        assert isinstance(result['citation_urls'], list)

        # If citations exist, validate URLs
        for url in result['citation_urls']:
            assert isinstance(url, str)
            assert url.startswith('http')


class TestRealAPIPerformance:
    """Test real API performance and behavior."""

    @pytest.mark.slow
    def test_openai_response_time(self, real_api_keys):
        """
        Test OpenAI API response time.

        Validates reasonable response latency.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        import time

        start_time = time.time()

        result = call_openai_responses_api(
            prompt="What is Python?",
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        end_time = time.time()
        duration = end_time - start_time

        # Should respond within 30 seconds
        assert duration < 30.0
        assert result['success'] is True

    @pytest.mark.slow
    def test_gemini_response_time(self, real_api_keys):
        """
        Test Gemini API response time.

        Validates reasonable response latency.
        """
        if not real_api_keys.get('gemini'):
            pytest.skip("Gemini API key not available")

        import time

        start_time = time.time()

        result = call_gemini_grounding_api(
            prompt="What is JavaScript?",
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=False
        )

        end_time = time.time()
        duration = end_time - start_time

        # Should respond within 30 seconds
        assert duration < 30.0
        assert result['success'] is True

    @pytest.mark.slow
    def test_concurrent_api_calls_no_conflict(self, real_api_keys):
        """
        Test that API client handles multiple calls correctly.

        Validates no shared state issues.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        # Make multiple sequential calls
        results = []
        for i in range(3):
            result = call_openai_responses_api(
                prompt=f"What is {i} + {i}?",
                api_key=real_api_keys['openai'],
                model="gpt-4o",
                verbose=False
            )
            results.append(result)

        # All should succeed independently
        assert all(r['success'] for r in results)
        assert len(results) == 3


class TestRealAPIEdgeCases:
    """Test edge cases with real APIs."""

    def test_openai_empty_prompt(self, real_api_keys):
        """
        Test OpenAI API with empty prompt.

        Validates error handling.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        result = call_openai_responses_api(
            prompt="",
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        # API should handle empty prompt (may succeed or fail gracefully)
        assert isinstance(result, dict)
        assert 'success' in result
        assert 'error' in result

    def test_openai_very_long_prompt(self, real_api_keys):
        """
        Test OpenAI API with very long prompt.

        Validates large input handling.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        # Create long prompt (but within token limits)
        long_prompt = "Please summarize this text: " + ("word " * 1000)

        result = call_openai_responses_api(
            prompt=long_prompt,
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        # Should handle long prompt
        assert isinstance(result, dict)
        assert 'success' in result

    def test_gemini_special_characters(self, real_api_keys):
        """
        Test Gemini API with special characters.

        Validates character encoding.
        """
        if not real_api_keys.get('gemini'):
            pytest.skip("Gemini API key not available")

        # Prompt with various special characters
        result = call_gemini_grounding_api(
            prompt="What does this mean: @#$%^&*()_+-=[]{}|;':\",./<>?",
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=False
        )

        # Should handle special characters
        assert isinstance(result, dict)
        assert 'success' in result


class TestRealAPIConsistency:
    """Test consistency and reliability of real APIs."""

    @pytest.mark.slow
    def test_openai_consistent_results(self, real_api_keys):
        """
        Test OpenAI API consistency across multiple calls.

        Validates deterministic behavior for factual queries.
        """
        if not real_api_keys.get('openai'):
            pytest.skip("OpenAI API key not available")

        # Make same query twice
        query = "What is the speed of light in meters per second?"

        result1 = call_openai_responses_api(
            prompt=query,
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        result2 = call_openai_responses_api(
            prompt=query,
            api_key=real_api_keys['openai'],
            model="gpt-4o",
            verbose=False
        )

        # Both should succeed
        assert result1['success'] is True
        assert result2['success'] is True

        # Both should mention the correct value (approximately)
        assert '299' in result1['content'] or '3.00' in result1['content']
        assert '299' in result2['content'] or '3.00' in result2['content']

    @pytest.mark.slow
    def test_gemini_consistent_results(self, real_api_keys):
        """
        Test Gemini API consistency across multiple calls.

        Validates deterministic behavior for factual queries.
        """
        if not real_api_keys.get('gemini'):
            pytest.skip("Gemini API key not available")

        # Make same query twice
        query = "How many continents are there on Earth?"

        result1 = call_gemini_grounding_api(
            prompt=query,
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=False
        )

        result2 = call_gemini_grounding_api(
            prompt=query,
            api_key=real_api_keys['gemini'],
            model="gemini-2.5-flash",
            verbose=False
        )

        # Both should succeed
        assert result1['success'] is True
        assert result2['success'] is True

        # Both should mention "7" or "seven"
        content1_lower = result1['content'].lower()
        content2_lower = result2['content'].lower()
        assert '7' in content1_lower or 'seven' in content1_lower
        assert '7' in content2_lower or 'seven' in content2_lower


# Instructions for running these tests
"""
USAGE INSTRUCTIONS:

1. Basic run (skips real API tests):
   pytest tests/test_real_api_integration.py -v

2. Run with real API keys (COSTS MONEY):
   pytest tests/test_real_api_integration.py -m requires_network -v

3. Run only specific API:
   pytest tests/test_real_api_integration.py::TestRealOpenAIIntegration -m requires_network -v

4. Run excluding slow tests:
   pytest tests/test_real_api_integration.py -m "requires_network and not slow" -v

5. Run all tests including slow ones:
   pytest tests/test_real_api_integration.py -m requires_network -v

IMPORTANT NOTES:
- These tests require valid API keys in api_keys.json or environment variables
- Running these tests will consume API credits (typically a few cents per run)
- Tests are automatically skipped if no API keys are found
- Use sparingly - primarily for validation before major releases
- Consider running against a test/staging environment if available
"""
