"""Citation extraction utilities for AI API responses."""

from typing import Any, Dict, List


def extract_citations_unified(response: Any, provider: str) -> Dict[str, Any]:
    """
    Extract citations from either OpenAI or Gemini responses.

    Provides a unified interface for extracting citations from different
    API providers, handling provider-specific response structures.

    Args:
        response: API response object (provider-specific)
        provider: Provider name ("openai" or "gemini")

    Returns:
        Dictionary containing:
        - citations: List of citation dictionaries with url, title, location
        - citation_urls: List of extracted URLs
        - citation_titles: List of extracted titles

    Example:
        >>> citation_data = extract_citations_unified(response, "openai")
        >>> print(f"Found {len(citation_data['citation_urls'])} citations")
    """
    if provider == "openai":
        citations = []
        citation_urls = []
        citation_titles = []

        # Navigate through output array to find message content
        if hasattr(response, 'output') and response.output:
            for output_item in response.output:
                # Look for ResponseOutputMessage items (skip web_search_call items)
                if hasattr(output_item, 'content') and output_item.content:
                    for content_item in output_item.content:
                        # Check for annotations in each content item
                        if hasattr(content_item, 'annotations') and content_item.annotations:
                            for annotation in content_item.annotations:
                                if hasattr(annotation, 'type') and annotation.type == 'url_citation':
                                    url = getattr(annotation, 'url', None)
                                    title = getattr(annotation, 'title', None)
                                    citations.append({
                                        'url': url,
                                        'title': title,
                                        'start_index': getattr(annotation, 'start_index', None),
                                        'end_index': getattr(annotation, 'end_index', None)
                                    })
                                    if url:
                                        citation_urls.append(url)
                                    if title:
                                        citation_titles.append(title)

        return {
            'citations': citations,
            'citation_urls': citation_urls,
            'citation_titles': citation_titles
        }

    elif provider == "gemini":
        citations = []
        citation_urls = []
        citation_titles = []

        if (hasattr(response, 'candidates') and
            len(response.candidates) > 0 and
            hasattr(response.candidates[0], 'grounding_metadata')):

            grounding_metadata = response.candidates[0].grounding_metadata

            if hasattr(grounding_metadata, 'grounding_chunks'):
                for chunk in grounding_metadata.grounding_chunks:
                    if hasattr(chunk, 'web'):
                        url = getattr(chunk.web, 'uri', None)
                        title = getattr(chunk.web, 'title', None)
                        citations.append({
                            'url': url,
                            'title': title
                        })
                        if url:
                            citation_urls.append(url)
                        if title:
                            citation_titles.append(title)

        return {
            'citations': citations,
            'citation_urls': citation_urls,
            'citation_titles': citation_titles
        }

    # Unknown provider - return empty results
    return {
        'citations': [],
        'citation_urls': [],
        'citation_titles': []
    }
