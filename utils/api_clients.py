"""API client wrapper functions for AI providers."""

from typing import Dict, Any

# Import API libraries with availability checks
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from .citation_utils import extract_citations_unified


def call_openai_responses_api(
    prompt: str,
    api_key: str,
    model: str = "gpt-4o",
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Call OpenAI Responses API with web search enabled.

    Uses the OpenAI Responses API with built-in web search tool to generate
    responses with citations from web sources.

    Args:
        prompt: User query
        api_key: OpenAI API key
        model: Model to use (default: "gpt-4o")
        verbose: Print detailed progress

    Returns:
        Dictionary containing:
        - content: Response text (or None if failed)
        - citations: List of citation dictionaries
        - citation_urls: List of citation URLs
        - citation_titles: List of citation titles
        - success: Boolean indicating success/failure
        - error: Error message (or None if successful)

    Example:
        >>> result = call_openai_responses_api(
        ...     prompt="What is machine learning?",
        ...     api_key="sk-...",
        ...     model="gpt-4o"
        ... )
        >>> print(result['content'])
    """
    if not OPENAI_AVAILABLE:
        return {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': 'openai package not installed'
        }

    try:
        client = OpenAI(api_key=api_key)

        if verbose:
            print(f"  Calling OpenAI Responses API ({model})...")

        response = client.responses.create(
            model=model,
            tools=[{"type": "web_search"}],
            input=prompt
        )

        # Extract response text
        output_text = response.output_text if hasattr(response, 'output_text') else str(response)

        # Extract citations using unified function
        citation_data = extract_citations_unified(response, "openai")

        if verbose and citation_data['citation_urls']:
            print(f"  ✓ Success - {len(citation_data['citation_urls'])} citations")

        return {
            'content': output_text,
            'citations': citation_data['citations'],
            'citation_urls': citation_data['citation_urls'],
            'citation_titles': citation_data['citation_titles'],
            'success': True,
            'error': None
        }

    except Exception as e:
        if verbose:
            print(f"  ✗ OpenAI Error: {str(e)}")
        return {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': str(e)
        }


def call_gemini_grounding_api(
    prompt: str,
    api_key: str,
    model: str = "gemini-2.5-flash",
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Call Gemini API with Google Search grounding.

    Uses Google's Gemini API with Google Search grounding to generate
    responses with citations from web sources.

    Args:
        prompt: User query
        api_key: Gemini API key
        model: Model to use (default: "gemini-2.5-flash")
        verbose: Print detailed progress

    Returns:
        Dictionary containing:
        - content: Response text (or None if failed)
        - citations: List of citation dictionaries
        - citation_urls: List of citation URLs
        - citation_titles: List of citation titles
        - success: Boolean indicating success/failure
        - error: Error message (or None if successful)

    Example:
        >>> result = call_gemini_grounding_api(
        ...     prompt="What is machine learning?",
        ...     api_key="...",
        ...     model="gemini-2.5-flash"
        ... )
        >>> print(result['content'])
    """
    if not GEMINI_AVAILABLE:
        return {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': 'google-genai package not installed'
        }

    try:
        client = genai.Client(api_key=api_key)

        if verbose:
            print(f"  Calling Gemini API with grounding ({model})...")

        # Create Google Search grounding tool
        grounding_tool = types.Tool(google_search=types.GoogleSearch())
        config = types.GenerateContentConfig(tools=[grounding_tool])

        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=config
        )

        # Extract response text
        output_text = response.text if hasattr(response, 'text') else str(response)

        # Extract citations using unified function
        citation_data = extract_citations_unified(response, "gemini")

        if verbose and citation_data['citation_urls']:
            print(f"  ✓ Success - {len(citation_data['citation_urls'])} citations")

        return {
            'content': output_text,
            'citations': citation_data['citations'],
            'citation_urls': citation_data['citation_urls'],
            'citation_titles': citation_data['citation_titles'],
            'success': True,
            'error': None
        }

    except Exception as e:
        if verbose:
            print(f"  ✗ Gemini Error: {str(e)}")
        return {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'citation_titles': [],
            'success': False,
            'error': str(e)
        }
