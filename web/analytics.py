"""Analytics functions for AI Comparison Tool web interface.

This module provides pure functions for processing CSV comparison data and
generating analytics reports. All functions follow functional programming
patterns with no side effects.
"""

import re
from typing import List, Dict, Any, Optional
from collections import Counter, defaultdict
from urllib.parse import urlparse
from utils import extract_citations, extract_domain


def count_citations(citation_string: Optional[str]) -> int:
    """
    Count citations in pipe-separated string.

    Args:
        citation_string: Pipe-separated URLs (e.g., "url1|url2|url3")

    Returns:
        Number of citations, 0 if None or empty
    """
    if not citation_string or citation_string.strip() == '':
        return 0

    urls = extract_citations(citation_string)
    return len(urls)


def truncate_text(text: Optional[str], max_length: int = 50) -> str:
    """
    Truncate text with ellipsis.

    Args:
        text: Text to truncate
        max_length: Maximum length before truncation

    Returns:
        Truncated text with '...' if longer than max_length, 'N/A' if None
    """
    if not text:
        return 'N/A'

    text = text.strip()

    if len(text) <= max_length:
        return text

    return text[:max_length] + '...'


def get_summary_stats(csv_data: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Calculate summary statistics for CSV comparison data.

    Args:
        csv_data: List of CSV row dictionaries

    Returns:
        Dictionary with summary statistics:
        - total_queries: Total number of queries
        - openai_success_count: OpenAI successes
        - openai_failure_count: OpenAI failures
        - gemini_success_count: Gemini successes
        - gemini_failure_count: Gemini failures
        - avg_openai_citations: Average OpenAI citations per query
        - avg_gemini_citations: Average Gemini citations per query
        - total_unique_domains: Total unique domains across both providers
    """
    if not csv_data:
        return {
            'total_queries': 0,
            'openai_success_count': 0,
            'openai_failure_count': 0,
            'gemini_success_count': 0,
            'gemini_failure_count': 0,
            'avg_openai_citations': 0.0,
            'avg_gemini_citations': 0.0,
            'total_unique_domains': 0
        }

    total_queries = len(csv_data)

    # Count successes and failures
    openai_success_count = sum(
        1 for row in csv_data
        if row.get('openai_success', '').lower() == 'true'
    )
    openai_failure_count = total_queries - openai_success_count

    gemini_success_count = sum(
        1 for row in csv_data
        if row.get('gemini_success', '').lower() == 'true'
    )
    gemini_failure_count = total_queries - gemini_success_count

    # Calculate average citations
    openai_citation_counts = [
        count_citations(row.get('openai_citation_urls', ''))
        for row in csv_data
    ]
    avg_openai_citations = (
        sum(openai_citation_counts) / total_queries
        if total_queries > 0 else 0.0
    )

    gemini_citation_counts = [
        count_citations(row.get('gemini_citation_urls', ''))
        for row in csv_data
    ]
    avg_gemini_citations = (
        sum(gemini_citation_counts) / total_queries
        if total_queries > 0 else 0.0
    )

    # Count unique domains across both providers
    all_domains = set()

    for row in csv_data:
        # OpenAI domains
        openai_urls = extract_citations(row.get('openai_citation_urls', ''))
        for url in openai_urls:
            domain = extract_domain(url)
            if domain:
                all_domains.add(domain)

        # Gemini domains
        gemini_urls = extract_citations(row.get('gemini_citation_urls', ''))
        for url in gemini_urls:
            domain = extract_domain(url)
            if domain:
                all_domains.add(domain)

    return {
        'total_queries': total_queries,
        'openai_success_count': openai_success_count,
        'openai_failure_count': openai_failure_count,
        'gemini_success_count': gemini_success_count,
        'gemini_failure_count': gemini_failure_count,
        'avg_openai_citations': round(avg_openai_citations, 1),
        'avg_gemini_citations': round(avg_gemini_citations, 1),
        'total_unique_domains': len(all_domains)
    }


def get_top_cited_domains(
    csv_data: List[Dict[str, str]],
    provider: str,
    limit: int = 20
) -> List[Dict[str, Any]]:
    """
    Get top cited domains for a specific provider.

    Args:
        csv_data: List of CSV row dictionaries
        provider: 'openai' or 'gemini'
        limit: Number of top domains to return

    Returns:
        List of domain statistics dictionaries with:
        - rank: Domain rank (1-indexed)
        - domain: Domain name
        - count: Number of citations
        - percentage: Percentage of total citations
    """
    if not csv_data:
        return []

    provider_lower = provider.lower()
    citation_column = f'{provider_lower}_citation_urls'

    # Collect all domains for this provider
    domain_list = []

    for row in csv_data:
        urls = extract_citations(row.get(citation_column, ''))
        for url in urls:
            domain = extract_domain(url)
            if domain:
                domain_list.append(domain)

    if not domain_list:
        return []

    # Count domain occurrences
    domain_counts = Counter(domain_list)
    total_citations = len(domain_list)

    # Get top N domains
    top_domains = domain_counts.most_common(limit)

    # Build result list with statistics
    result = []
    for rank, (domain, count) in enumerate(top_domains, start=1):
        percentage = (count / total_citations * 100) if total_citations > 0 else 0.0

        result.append({
            'rank': rank,
            'domain': domain,
            'count': count,
            'percentage': round(percentage, 1)
        })

    return result


def get_response_length_comparison(
    csv_data: List[Dict[str, str]]
) -> List[Dict[str, Any]]:
    """
    Compare response lengths between OpenAI and Gemini.

    Args:
        csv_data: List of CSV row dictionaries

    Returns:
        List of comparison dictionaries with:
        - query_number: Query number from CSV
        - prompt_preview: First 50 chars of prompt
        - openai_length: OpenAI response character count
        - gemini_length: Gemini response character count
        - difference: Absolute difference
        - longer_provider: Which provider had longer response
    """
    if not csv_data:
        return []

    result = []

    for row in csv_data:
        query_number = row.get('query_number', 'N/A')
        prompt = row.get('prompt', '')
        prompt_preview = truncate_text(prompt, max_length=50)

        openai_response = row.get('openai_response', '')
        gemini_response = row.get('gemini_response', '')

        openai_length = len(openai_response) if openai_response else 0
        gemini_length = len(gemini_response) if gemini_response else 0

        difference = abs(openai_length - gemini_length)

        if openai_length > gemini_length:
            longer_provider = 'OpenAI'
        elif gemini_length > openai_length:
            longer_provider = 'Gemini'
        else:
            longer_provider = 'Equal'

        result.append({
            'query_number': query_number,
            'prompt_preview': prompt_preview,
            'openai_length': openai_length,
            'gemini_length': gemini_length,
            'difference': difference,
            'longer_provider': longer_provider
        })

    return result


def get_citation_comparison(
    csv_data: List[Dict[str, str]]
) -> List[Dict[str, Any]]:
    """
    Compare citation counts between OpenAI and Gemini.

    Args:
        csv_data: List of CSV row dictionaries

    Returns:
        List of comparison dictionaries with:
        - query_number: Query number from CSV
        - prompt_preview: First 50 chars of prompt
        - openai_citations: Number of OpenAI citations
        - gemini_citations: Number of Gemini citations
        - difference: Absolute difference
        - more_citations: Which provider had more citations
    """
    if not csv_data:
        return []

    result = []

    for row in csv_data:
        query_number = row.get('query_number', 'N/A')
        prompt = row.get('prompt', '')
        prompt_preview = truncate_text(prompt, max_length=50)

        openai_citations = count_citations(row.get('openai_citation_urls', ''))
        gemini_citations = count_citations(row.get('gemini_citation_urls', ''))

        difference = abs(openai_citations - gemini_citations)

        if openai_citations > gemini_citations:
            more_citations = 'OpenAI'
        elif gemini_citations > openai_citations:
            more_citations = 'Gemini'
        else:
            more_citations = 'Equal'

        result.append({
            'query_number': query_number,
            'prompt_preview': prompt_preview,
            'openai_citations': openai_citations,
            'gemini_citations': gemini_citations,
            'difference': difference,
            'more_citations': more_citations
        })

    return result


def get_common_vs_unique_domains(
    csv_data: List[Dict[str, str]]
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze domains cited by both providers vs unique to each.

    Args:
        csv_data: List of CSV row dictionaries

    Returns:
        Dictionary with three keys:
        - common_domains: Domains cited by both (with counts for each)
        - openai_only: Domains cited only by OpenAI
        - gemini_only: Domains cited only by Gemini
    """
    if not csv_data:
        return {
            'common_domains': [],
            'openai_only': [],
            'gemini_only': []
        }

    # Collect domains for each provider
    openai_domains = []
    gemini_domains = []

    for row in csv_data:
        # OpenAI domains
        openai_urls = extract_citations(row.get('openai_citation_urls', ''))
        for url in openai_urls:
            domain = extract_domain(url)
            if domain:
                openai_domains.append(domain)

        # Gemini domains
        gemini_urls = extract_citations(row.get('gemini_citation_urls', ''))
        for url in gemini_urls:
            domain = extract_domain(url)
            if domain:
                gemini_domains.append(domain)

    # Count occurrences
    openai_counts = Counter(openai_domains)
    gemini_counts = Counter(gemini_domains)

    # Get unique domain sets
    openai_set = set(openai_counts.keys())
    gemini_set = set(gemini_counts.keys())

    # Find common, OpenAI-only, and Gemini-only domains
    common_domain_set = openai_set & gemini_set
    openai_only_set = openai_set - gemini_set
    gemini_only_set = gemini_set - openai_set

    # Build common domains list with counts from both providers
    common_domains = [
        {
            'domain': domain,
            'openai_count': openai_counts[domain],
            'gemini_count': gemini_counts[domain]
        }
        for domain in sorted(common_domain_set)
    ]

    # Build OpenAI-only list
    openai_only = [
        {
            'domain': domain,
            'count': openai_counts[domain]
        }
        for domain in sorted(openai_only_set)
    ]

    # Build Gemini-only list
    gemini_only = [
        {
            'domain': domain,
            'count': gemini_counts[domain]
        }
        for domain in sorted(gemini_only_set)
    ]

    return {
        'common_domains': common_domains,
        'openai_only': openai_only,
        'gemini_only': gemini_only
    }


def get_success_failure_breakdown(
    csv_data: List[Dict[str, str]]
) -> List[Dict[str, Any]]:
    """
    Show success/failure status for each query.

    Args:
        csv_data: List of CSV row dictionaries

    Returns:
        List of status dictionaries with:
        - query_number: Query number
        - prompt_preview: First 50 chars of prompt
        - openai_success: Boolean success status
        - gemini_success: Boolean success status
        - openai_error: Error message if failed
        - gemini_error: Error message if failed
    """
    if not csv_data:
        return []

    result = []

    for row in csv_data:
        query_number = row.get('query_number', 'N/A')
        prompt = row.get('prompt', '')
        prompt_preview = truncate_text(prompt, max_length=50)

        # Convert string "True"/"False" to boolean
        openai_success_str = row.get('openai_success', '').lower()
        openai_success = openai_success_str == 'true'

        gemini_success_str = row.get('gemini_success', '').lower()
        gemini_success = gemini_success_str == 'true'

        # Get error messages
        openai_error = row.get('openai_error', '') or None
        gemini_error = row.get('gemini_error', '') or None

        # Convert empty strings to None for cleaner display
        if openai_error == '':
            openai_error = None
        if gemini_error == '':
            gemini_error = None

        result.append({
            'query_number': query_number,
            'prompt_preview': prompt_preview,
            'openai_success': openai_success,
            'gemini_success': gemini_success,
            'openai_error': openai_error,
            'gemini_error': gemini_error
        })

    return result


def extract_urls_from_response_text(text: str) -> List[str]:
    """Extract URLs from response text including markdown links."""
    if not text:
        return []

    urls = []
    # Extract markdown links: [text](url)
    markdown_pattern = r'\[([^\]]+)\]\((https?://[^\)]+)\)'
    markdown_matches = re.findall(markdown_pattern, text)
    for _, url in markdown_matches:
        urls.append(url)

    # Extract plain URLs
    url_pattern = r'https?://[^\s\)\]<>"{}|\\^`\[\]]+'
    plain_urls = re.findall(url_pattern, text)
    urls.extend(plain_urls)

    # Clean URLs (remove utm parameters)
    cleaned_urls = []
    for url in urls:
        clean_url = re.sub(r'\?utm_source=.*$', '', url)
        clean_url = re.sub(r'&utm_.*?(&|$)', '', clean_url)
        cleaned_urls.append(clean_url)

    # Remove duplicates
    seen = set()
    unique_urls = []
    for url in cleaned_urls:
        if url not in seen:
            seen.add(url)
            unique_urls.append(url)

    return unique_urls


def extract_apartment_names_from_text(text: str) -> List[str]:
    """Extract apartment community names from text."""
    if not text:
        return []

    apartments = []
    patterns = [
        r'[•\-\*]\s*([A-Z][A-Za-z\s&\'-]+(?:Apartments?|Community|Communities|Homes?|Residences?|Living))',
        r'[•\-\*]\s*([A-Z][A-Za-z\s&\'-]+(?:Park|Place|Tower|Village|Square|Woods|Highland|Oaks|Glen|Hills|Pointe?))',
        r'\b([A-Z][A-Z][A-Za-z\s&\'-]{3,30})\s+(?:Apartments?|Community)',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, text)
        apartments.extend([m.strip() for m in matches])

    # Remove duplicates and filter
    exclude_words = {'Grant Park', 'Piedmont Park', 'Olympic Park', 'Centennial Park'}
    unique_apartments = []
    seen = set()

    for apt in apartments:
        apt_clean = apt.strip()
        if apt_clean and apt_clean not in seen and apt_clean not in exclude_words:
            if len(apt_clean) > 3:
                seen.add(apt_clean)
                unique_apartments.append(apt_clean)

    return unique_apartments


def get_apartment_community_analysis(csv_data: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Extract and analyze apartment community mentions."""
    if not csv_data:
        return []

    apartment_counts = Counter()
    apartment_queries = defaultdict(list)

    for row in csv_data:
        query_num = row.get('query_number', 'N/A')
        prompt = row.get('prompt', '')[:80]

        openai_response = row.get('openai_response', '')
        gemini_response = row.get('gemini_response', '')

        apartments_openai = extract_apartment_names_from_text(openai_response)
        apartments_gemini = extract_apartment_names_from_text(gemini_response)

        all_apartments = set(apartments_openai + apartments_gemini)

        for apt in all_apartments:
            apartment_counts[apt] += 1
            apartment_queries[apt].append({
                'query_number': query_num,
                'prompt': prompt
            })

    result = []
    for rank, (apt_name, count) in enumerate(apartment_counts.most_common(50), start=1):
        result.append({
            'rank': rank,
            'name': apt_name,
            'count': count,
            'queries': apartment_queries[apt_name]
        })

    return result


def get_url_source_analysis(csv_data: List[Dict[str, str]]) -> Dict[str, Any]:
    """Extract and analyze URL sources."""
    if not csv_data:
        return {'top_domains': [], 'total_urls': 0, 'total_domains': 0}

    url_counts = Counter()
    domain_counts = Counter()
    urls_by_domain = defaultdict(set)

    for row in csv_data:
        openai_response = row.get('openai_response', '')
        gemini_response = row.get('gemini_response', '')

        urls_openai = extract_urls_from_response_text(openai_response)
        urls_gemini = extract_urls_from_response_text(gemini_response)

        all_urls = urls_openai + urls_gemini

        for url in all_urls:
            url_counts[url] += 1
            parsed = urlparse(url)
            domain = parsed.netloc
            if domain:
                domain_counts[domain] += 1
                urls_by_domain[domain].add(url)

    top_domains = []
    total_citations = sum(domain_counts.values())

    for rank, (domain, count) in enumerate(domain_counts.most_common(20), start=1):
        percentage = (count / total_citations * 100) if total_citations > 0 else 0
        top_domains.append({
            'rank': rank,
            'domain': domain,
            'count': count,
            'percentage': round(percentage, 1),
            'urls': sorted(list(urls_by_domain[domain]))[:10]
        })

    return {
        'top_domains': top_domains,
        'total_urls': len(url_counts),
        'total_domains': len(domain_counts)
    }


def get_executive_summary(csv_data: List[Dict[str, str]]) -> Dict[str, Any]:
    """Generate executive summary of analysis results."""
    if not csv_data:
        return {}

    # Get all sub-analyses
    summary_stats = get_summary_stats(csv_data)
    apartment_analysis = get_apartment_community_analysis(csv_data)
    url_analysis = get_url_source_analysis(csv_data)

    # Calculate additional metrics
    total_queries = len(csv_data)
    queries_with_urls = sum(1 for row in csv_data 
                            if extract_urls_from_response_text(row.get('openai_response', '')))
    
    url_coverage_pct = (queries_with_urls / total_queries * 100) if total_queries > 0 else 0

    # Top apartments
    top_apartments = apartment_analysis[:5] if apartment_analysis else []
    
    # Top domains
    top_domains = url_analysis.get('top_domains', [])[:5]

    return {
        'total_queries': total_queries,
        'openai_success_rate': (summary_stats['openai_success_count'] / total_queries * 100) if total_queries > 0 else 0,
        'gemini_success_rate': (summary_stats['gemini_success_count'] / total_queries * 100) if total_queries > 0 else 0,
        'url_coverage_pct': round(url_coverage_pct, 1),
        'total_apartments': len(apartment_analysis),
        'total_urls': url_analysis.get('total_urls', 0),
        'total_domains': url_analysis.get('total_domains', 0),
        'top_apartments': top_apartments,
        'top_domains': top_domains,
        'most_cited_domain': top_domains[0] if top_domains else None,
        'most_mentioned_apartment': top_apartments[0] if top_apartments else None
    }
