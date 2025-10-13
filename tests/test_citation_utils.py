"""
Unit tests for citation_utils.py

Tests the extract_citations_unified function with various provider
response formats, edge cases, and error conditions.
"""

import pytest
from unittest.mock import Mock
from utils.citation_utils import extract_citations_unified


class TestExtractCitationsOpenAI:
    """Test citation extraction for OpenAI Responses API."""

    def test_extract_citations_with_annotations(self, mock_openai_response_with_citations):
        """
        Test successful extraction of URL citations from OpenAI response.

        Validates that annotations with url_citation type are correctly
        extracted with all fields (url, title, location).
        """
        result = extract_citations_unified(mock_openai_response_with_citations, "openai")

        assert len(result['citations']) == 2
        assert len(result['citation_urls']) == 2
        assert len(result['citation_titles']) == 2

        # Verify first citation
        assert result['citations'][0]['url'] == "https://example.com/ml-guide"
        assert result['citations'][0]['title'] == "Machine Learning Guide"
        assert result['citations'][0]['location'] == {"start": 0, "end": 20}

        # Verify second citation
        assert result['citations'][1]['url'] == "https://example.com/ai-basics"
        assert result['citations'][1]['title'] == "AI Basics"

        # Verify URL list
        assert "https://example.com/ml-guide" in result['citation_urls']
        assert "https://example.com/ai-basics" in result['citation_urls']

        # Verify title list
        assert "Machine Learning Guide" in result['citation_titles']
        assert "AI Basics" in result['citation_titles']

    def test_extract_citations_empty_annotations(self, mock_openai_response_without_citations):
        """
        Test OpenAI response with empty annotations list.

        Validates graceful handling when no citations are present.
        """
        result = extract_citations_unified(mock_openai_response_without_citations, "openai")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_missing_attributes(self, mock_openai_response_missing_attributes):
        """
        Test OpenAI response with missing url or title attributes.

        Validates that partial citations are handled correctly:
        - Missing url: citation added but not in citation_urls
        - Missing title: citation added but not in citation_titles
        - Wrong annotation type: ignored completely
        """
        result = extract_citations_unified(mock_openai_response_missing_attributes, "openai")

        # Should have 2 citations (title-only and url-only, but not other_type)
        assert len(result['citations']) == 2

        # Only one URL (from second annotation)
        assert len(result['citation_urls']) == 1
        assert result['citation_urls'][0] == "https://example.com/url-only"

        # Only one title (from first annotation)
        assert len(result['citation_titles']) == 1
        assert result['citation_titles'][0] == "Title Only"

    def test_extract_citations_no_annotations_attribute(self):
        """
        Test OpenAI response object without annotations attribute.

        Validates handling when response structure is incomplete.
        """
        mock_response = Mock(spec=[])  # No annotations attribute
        mock_response.output_text = "Response without annotations attribute"

        result = extract_citations_unified(mock_response, "openai")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_non_citation_annotations_only(self):
        """
        Test OpenAI response with only non-url_citation annotations.

        Validates that non-citation annotation types are properly ignored.
        """
        mock_response = Mock()
        mock_response.output_text = "Response with other annotation types"

        mock_annotation = Mock()
        mock_annotation.type = "other_type"
        mock_annotation.url = "https://example.com/should-be-ignored"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    @pytest.mark.parametrize("annotation_type", [
        "code_citation",
        "file_citation",
        "unknown_type",
        None
    ])
    def test_extract_citations_various_non_url_types(self, annotation_type):
        """
        Test OpenAI response with various non-url_citation annotation types.

        Validates that only url_citation type is processed.
        """
        mock_response = Mock()
        mock_response.output_text = "Response"

        mock_annotation = Mock()
        mock_annotation.type = annotation_type
        mock_annotation.url = "https://example.com/ignored"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        assert result['citations'] == []
        assert result['citation_urls'] == []


class TestExtractCitationsGemini:
    """Test citation extraction for Gemini API with Google Search grounding."""

    def test_extract_citations_with_grounding(self, mock_gemini_response_with_grounding):
        """
        Test successful extraction of grounding chunks from Gemini response.

        Validates that grounding_chunks with web URIs are correctly extracted.
        """
        result = extract_citations_unified(mock_gemini_response_with_grounding, "gemini")

        assert len(result['citations']) == 2
        assert len(result['citation_urls']) == 2
        assert len(result['citation_titles']) == 2

        # Verify first citation
        assert result['citations'][0]['url'] == "https://example.com/quantum-computing"
        assert result['citations'][0]['title'] == "Quantum Computing Explained"

        # Verify second citation
        assert result['citations'][1]['url'] == "https://example.com/quantum-mechanics"
        assert result['citations'][1]['title'] == "Quantum Mechanics Basics"

        # Verify URL list
        assert "https://example.com/quantum-computing" in result['citation_urls']
        assert "https://example.com/quantum-mechanics" in result['citation_urls']

        # Verify title list
        assert "Quantum Computing Explained" in result['citation_titles']
        assert "Quantum Mechanics Basics" in result['citation_titles']

    def test_extract_citations_empty_candidates(self, mock_gemini_response_without_grounding):
        """
        Test Gemini response with empty candidates list.

        Validates graceful handling when no grounding metadata is present.
        """
        result = extract_citations_unified(mock_gemini_response_without_grounding, "gemini")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_missing_grounding_attributes(self, mock_gemini_response_missing_attributes):
        """
        Test Gemini response with missing uri or title in grounding chunks.

        Validates that partial grounding data is handled correctly:
        - Missing uri: citation added but not in citation_urls
        - Missing title: citation added but not in citation_titles
        """
        result = extract_citations_unified(mock_gemini_response_missing_attributes, "gemini")

        # Should have 2 citations
        assert len(result['citations']) == 2

        # Only one URI (from first chunk)
        assert len(result['citation_urls']) == 1
        assert result['citation_urls'][0] == "https://example.com/uri-only"

        # Only one title (from second chunk)
        assert len(result['citation_titles']) == 1
        assert result['citation_titles'][0] == "Title Only"

    def test_extract_citations_no_candidates_attribute(self):
        """
        Test Gemini response object without candidates attribute.

        Validates handling when response structure is incomplete.
        """
        mock_response = Mock(spec=['text'])
        mock_response.text = "Response without candidates"

        result = extract_citations_unified(mock_response, "gemini")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_no_grounding_metadata(self):
        """
        Test Gemini response with candidate but no grounding_metadata.

        Validates handling when grounding metadata is missing.
        """
        mock_response = Mock()
        mock_response.text = "Response with candidate but no grounding"

        mock_candidate = Mock(spec=['some_other_attribute'])
        mock_response.candidates = [mock_candidate]

        result = extract_citations_unified(mock_response, "gemini")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_empty_grounding_chunks(self):
        """
        Test Gemini response with empty grounding_chunks list.

        Validates handling when grounding_metadata exists but has no chunks.
        """
        mock_response = Mock()
        mock_response.text = "Response"

        mock_grounding_metadata = Mock()
        mock_grounding_metadata.grounding_chunks = []

        mock_candidate = Mock()
        mock_candidate.grounding_metadata = mock_grounding_metadata

        mock_response.candidates = [mock_candidate]

        result = extract_citations_unified(mock_response, "gemini")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_grounding_chunk_without_web(self):
        """
        Test Gemini grounding chunk without web attribute.

        Validates that chunks without web data are skipped.
        """
        mock_response = Mock()
        mock_response.text = "Response"

        mock_chunk = Mock(spec=['some_other_attribute'])  # No web attribute

        mock_grounding_metadata = Mock()
        mock_grounding_metadata.grounding_chunks = [mock_chunk]

        mock_candidate = Mock()
        mock_candidate.grounding_metadata = mock_grounding_metadata

        mock_response.candidates = [mock_candidate]

        result = extract_citations_unified(mock_response, "gemini")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []


class TestExtractCitationsUnknownProvider:
    """Test citation extraction with unknown or invalid providers."""

    def test_extract_citations_unknown_provider(self):
        """
        Test extraction with unknown provider name.

        Validates that unknown providers return empty results without errors.
        """
        mock_response = Mock()
        mock_response.output_text = "Some response"

        result = extract_citations_unified(mock_response, "unknown_provider")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    @pytest.mark.parametrize("provider", [
        "anthropic",
        "perplexity",
        "cohere",
        "",
        None,
        123,
        {"invalid": "type"}
    ])
    def test_extract_citations_various_invalid_providers(self, provider):
        """
        Test extraction with various invalid provider values.

        Validates that all non-supported providers are handled gracefully.
        """
        mock_response = Mock()

        result = extract_citations_unified(mock_response, provider)

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []


class TestExtractCitationsEdgeCases:
    """Test edge cases and error conditions for citation extraction."""

    def test_extract_citations_none_response(self):
        """
        Test extraction with None as response object.

        Validates handling when no response is provided.
        """
        result = extract_citations_unified(None, "openai")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_empty_string_provider(self):
        """
        Test extraction with empty string as provider.

        Validates handling of invalid provider specification.
        """
        mock_response = Mock()
        result = extract_citations_unified(mock_response, "")

        assert result['citations'] == []
        assert result['citation_urls'] == []
        assert result['citation_titles'] == []

    def test_extract_citations_case_sensitive_provider(self):
        """
        Test that provider names are case-sensitive.

        Validates that 'OpenAI' and 'GEMINI' don't match expected provider names.
        """
        mock_response = Mock()

        # Test uppercase variations
        result_openai_upper = extract_citations_unified(mock_response, "OPENAI")
        result_gemini_upper = extract_citations_unified(mock_response, "GEMINI")

        assert result_openai_upper['citations'] == []
        assert result_gemini_upper['citations'] == []

    def test_extract_citations_mixed_valid_invalid_annotations(self):
        """
        Test OpenAI response with mix of valid and invalid annotations.

        Validates that valid citations are extracted even when some are invalid.
        """
        mock_response = Mock()

        # Valid citation
        mock_annotation_valid = Mock()
        mock_annotation_valid.type = "url_citation"
        mock_annotation_valid.url = "https://example.com/valid"
        mock_annotation_valid.title = "Valid Citation"

        # Invalid citation (wrong type)
        mock_annotation_invalid = Mock()
        mock_annotation_invalid.type = "other_type"
        mock_annotation_invalid.url = "https://example.com/invalid"

        # Another valid citation
        mock_annotation_valid2 = Mock()
        mock_annotation_valid2.type = "url_citation"
        mock_annotation_valid2.url = "https://example.com/valid2"
        mock_annotation_valid2.title = "Valid Citation 2"

        mock_response.annotations = [
            mock_annotation_valid,
            mock_annotation_invalid,
            mock_annotation_valid2
        ]

        result = extract_citations_unified(mock_response, "openai")

        assert len(result['citations']) == 2
        assert len(result['citation_urls']) == 2
        assert "https://example.com/valid" in result['citation_urls']
        assert "https://example.com/valid2" in result['citation_urls']
        assert "https://example.com/invalid" not in result['citation_urls']

    def test_extract_citations_duplicate_urls(self):
        """
        Test handling of duplicate URLs in citations.

        Validates that duplicate URLs are all included (not deduplicated).
        """
        mock_response = Mock()

        # Two annotations with same URL
        mock_annotation_1 = Mock()
        mock_annotation_1.type = "url_citation"
        mock_annotation_1.url = "https://example.com/duplicate"
        mock_annotation_1.title = "First Occurrence"

        mock_annotation_2 = Mock()
        mock_annotation_2.type = "url_citation"
        mock_annotation_2.url = "https://example.com/duplicate"
        mock_annotation_2.title = "Second Occurrence"

        mock_response.annotations = [mock_annotation_1, mock_annotation_2]

        result = extract_citations_unified(mock_response, "openai")

        # Both citations should be present
        assert len(result['citations']) == 2
        assert len(result['citation_urls']) == 2
        assert result['citation_urls'] == [
            "https://example.com/duplicate",
            "https://example.com/duplicate"
        ]


class TestURLValidation:
    """Test URL validation and edge cases in citation extraction."""

    def test_malformed_urls_in_citations(self):
        """
        Test handling of malformed URLs in OpenAI citations.

        Validates resilience to invalid URL formats.
        """
        mock_response = Mock()

        # Malformed URLs (missing protocol, invalid format)
        mock_annotation1 = Mock()
        mock_annotation1.type = "url_citation"
        mock_annotation1.url = "not-a-valid-url"
        mock_annotation1.title = "Invalid URL"

        mock_annotation2 = Mock()
        mock_annotation2.type = "url_citation"
        mock_annotation2.url = "ftp://example.com"  # Non-http protocol
        mock_annotation2.title = "FTP URL"

        mock_response.annotations = [mock_annotation1, mock_annotation2]

        result = extract_citations_unified(mock_response, "openai")

        # Should still extract URLs (validation happens elsewhere if needed)
        assert len(result['citations']) == 2
        assert result['citation_urls'][0] == "not-a-valid-url"
        assert result['citation_urls'][1] == "ftp://example.com"

    def test_extremely_long_urls(self):
        """
        Test handling of extremely long URLs (>2000 chars).

        Validates no truncation or errors with long URLs.
        """
        mock_response = Mock()

        # Create extremely long URL
        long_url = "https://example.com/" + "a" * 3000
        mock_annotation = Mock()
        mock_annotation.type = "url_citation"
        mock_annotation.url = long_url
        mock_annotation.title = "Long URL"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        # Should handle long URLs without truncation
        assert len(result['citations']) == 1
        assert len(result['citation_urls'][0]) > 3000
        assert result['citation_urls'][0] == long_url

    def test_unicode_domains_in_citations(self):
        """
        Test handling of internationalized domain names (IDN).

        Validates Unicode domain support.
        """
        mock_response = Mock()

        # Unicode/IDN domains
        mock_annotation1 = Mock()
        mock_annotation1.type = "url_citation"
        mock_annotation1.url = "https://例え.jp/path"  # Japanese IDN
        mock_annotation1.title = "Japanese Site"

        mock_annotation2 = Mock()
        mock_annotation2.type = "url_citation"
        mock_annotation2.url = "https://münchen.de"  # German IDN
        mock_annotation2.title = "German Site"

        mock_response.annotations = [mock_annotation1, mock_annotation2]

        result = extract_citations_unified(mock_response, "openai")

        # Should preserve Unicode domains
        assert len(result['citations']) == 2
        assert "例え" in result['citation_urls'][0]
        assert "münchen" in result['citation_urls'][1]

    def test_urls_with_special_characters(self):
        """
        Test URLs with special characters and encoding.

        Validates proper handling of URL-encoded characters.
        """
        mock_response = Mock()

        # URLs with special characters
        mock_annotation1 = Mock()
        mock_annotation1.type = "url_citation"
        mock_annotation1.url = "https://example.com/search?q=hello%20world&lang=en"
        mock_annotation1.title = "URL with query params"

        mock_annotation2 = Mock()
        mock_annotation2.type = "url_citation"
        mock_annotation2.url = "https://example.com/path/to/文档"  # Unicode path
        mock_annotation2.title = "Unicode path"

        mock_response.annotations = [mock_annotation1, mock_annotation2]

        result = extract_citations_unified(mock_response, "openai")

        # Should preserve special characters
        assert len(result['citations']) == 2
        assert "%20" in result['citation_urls'][0]
        assert "文档" in result['citation_urls'][1]

    def test_urls_with_fragments(self):
        """
        Test URLs with fragment identifiers (#anchors).

        Validates anchor preservation.
        """
        mock_response = Mock()

        mock_annotation = Mock()
        mock_annotation.type = "url_citation"
        mock_annotation.url = "https://example.com/page#section-3"
        mock_annotation.title = "Page with anchor"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        # Should preserve fragments
        assert result['citation_urls'][0] == "https://example.com/page#section-3"

    def test_urls_with_query_params(self):
        """
        Test URLs with complex query parameters.

        Validates query string handling.
        """
        mock_response = Mock()

        mock_annotation = Mock()
        mock_annotation.type = "url_citation"
        mock_annotation.url = "https://example.com/search?q=AI+ML&sort=date&page=2"
        mock_annotation.title = "Search results"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        # Should preserve all query parameters
        assert "q=AI+ML" in result['citation_urls'][0]
        assert "sort=date" in result['citation_urls'][0]
        assert "page=2" in result['citation_urls'][0]

    def test_relative_vs_absolute_urls(self):
        """
        Test handling of relative URLs.

        Validates that relative URLs are preserved (not resolved).
        """
        mock_response = Mock()

        # Relative URL (should be extracted as-is)
        mock_annotation = Mock()
        mock_annotation.type = "url_citation"
        mock_annotation.url = "/path/to/resource"  # Relative URL
        mock_annotation.title = "Relative URL"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        # Should preserve relative URL (not attempt resolution)
        assert result['citation_urls'][0] == "/path/to/resource"

    def test_gemini_url_validation_edge_cases(self):
        """
        Test Gemini grounding with various URL edge cases.

        Validates URL handling in Gemini response structure.
        """
        mock_response = Mock()

        # Gemini grounding with edge case URLs
        mock_web1 = Mock()
        mock_web1.uri = "https://example.com/" + "x" * 500  # Long path
        mock_web1.title = "Long Path URL"

        mock_web2 = Mock()
        mock_web2.uri = "https://例示.com/パス"  # Full Unicode URL
        mock_web2.title = "Unicode URL"

        mock_chunk1 = Mock()
        mock_chunk1.web = mock_web1

        mock_chunk2 = Mock()
        mock_chunk2.web = mock_web2

        mock_grounding_metadata = Mock()
        mock_grounding_metadata.grounding_chunks = [mock_chunk1, mock_chunk2]

        mock_candidate = Mock()
        mock_candidate.grounding_metadata = mock_grounding_metadata

        mock_response.candidates = [mock_candidate]

        result = extract_citations_unified(mock_response, "gemini")

        # Should handle both edge cases
        assert len(result['citations']) == 2
        assert len(result['citation_urls'][0]) > 500
        assert "例示" in result['citation_urls'][1]


class TestCitationSecurityEdgeCases:
    """Test security-related edge cases in citation extraction."""

    def test_xss_in_citation_title_openai(self):
        """
        Test potential XSS in OpenAI citation title.

        Validates that malicious titles are preserved (sanitization happens elsewhere).
        """
        mock_response = Mock()

        # Title with potential XSS
        mock_annotation = Mock()
        mock_annotation.type = "url_citation"
        mock_annotation.url = "https://example.com"
        mock_annotation.title = "<script>alert('XSS')</script>"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        # Should extract as-is (sanitization not this function's responsibility)
        assert result['citation_titles'][0] == "<script>alert('XSS')</script>"

    def test_sql_injection_patterns_in_url(self):
        """
        Test URLs containing SQL injection patterns.

        Validates that suspicious URLs are still extracted.
        """
        mock_response = Mock()

        # URL with SQL injection pattern
        mock_annotation = Mock()
        mock_annotation.type = "url_citation"
        mock_annotation.url = "https://example.com/search?q=1' OR '1'='1"
        mock_annotation.title = "Suspicious URL"

        mock_response.annotations = [mock_annotation]

        result = extract_citations_unified(mock_response, "openai")

        # Should extract (validation/sanitization happens elsewhere)
        assert "1' OR '1'='1" in result['citation_urls'][0]

    def test_xss_in_citation_title_gemini(self):
        """
        Test potential XSS in Gemini citation title.

        Validates title handling without sanitization.
        """
        mock_response = Mock()

        mock_web = Mock()
        mock_web.uri = "https://example.com"
        mock_web.title = "<img src=x onerror=alert(1)>"

        mock_chunk = Mock()
        mock_chunk.web = mock_web

        mock_grounding_metadata = Mock()
        mock_grounding_metadata.grounding_chunks = [mock_chunk]

        mock_candidate = Mock()
        mock_candidate.grounding_metadata = mock_grounding_metadata

        mock_response.candidates = [mock_candidate]

        result = extract_citations_unified(mock_response, "gemini")

        # Should extract as-is
        assert "<img src=x onerror=alert(1)>" in result['citation_titles'][0]


class TestCitationOrderingPreservation:
    """Test that citation order is preserved from API responses."""

    def test_openai_citation_ordering_preserved(self):
        """
        Test that OpenAI citation order matches annotation order.

        Validates no reordering occurs.
        """
        mock_response = Mock()

        # Create 5 annotations in specific order
        annotations = []
        for i in range(5):
            mock_annotation = Mock()
            mock_annotation.type = "url_citation"
            mock_annotation.url = f"https://example{i}.com"
            mock_annotation.title = f"Title {i}"
            annotations.append(mock_annotation)

        mock_response.annotations = annotations

        result = extract_citations_unified(mock_response, "openai")

        # Verify order preserved
        assert len(result['citations']) == 5
        for i in range(5):
            assert result['citation_urls'][i] == f"https://example{i}.com"
            assert result['citation_titles'][i] == f"Title {i}"

    def test_gemini_grounding_ordering_preserved(self):
        """
        Test that Gemini grounding chunk order is preserved.

        Validates sequential processing.
        """
        mock_response = Mock()

        chunks = []
        for i in range(5):
            mock_web = Mock()
            mock_web.uri = f"https://gemini{i}.com"
            mock_web.title = f"Gemini Title {i}"

            mock_chunk = Mock()
            mock_chunk.web = mock_web
            chunks.append(mock_chunk)

        mock_grounding_metadata = Mock()
        mock_grounding_metadata.grounding_chunks = chunks

        mock_candidate = Mock()
        mock_candidate.grounding_metadata = mock_grounding_metadata

        mock_response.candidates = [mock_candidate]

        result = extract_citations_unified(mock_response, "gemini")

        # Verify order preserved
        assert len(result['citations']) == 5
        for i in range(5):
            assert result['citation_urls'][i] == f"https://gemini{i}.com"
            assert result['citation_titles'][i] == f"Gemini Title {i}"
