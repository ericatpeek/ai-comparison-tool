#!/usr/bin/env python3
"""Quick CSV analysis script to extract apartment communities and URLs from existing data."""

import csv
import re
from collections import Counter, defaultdict
from typing import List, Dict, Tuple
from urllib.parse import urlparse


def extract_urls_from_text(text: str) -> List[str]:
    """Extract URLs from text including markdown links."""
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
        # Remove utm_source and other tracking
        clean_url = re.sub(r'\?utm_source=.*$', '', url)
        clean_url = re.sub(r'&utm_.*?(&|$)', '', clean_url)
        cleaned_urls.append(clean_url)

    # Remove duplicates while preserving order
    seen = set()
    unique_urls = []
    for url in cleaned_urls:
        if url not in seen:
            seen.add(url)
            unique_urls.append(url)

    return unique_urls


def extract_apartment_names(text: str) -> List[str]:
    """Extract apartment community names from text."""
    if not text:
        return []

    apartments = []

    # Pattern for apartment names followed by common suffixes
    patterns = [
        r'[•\-\*]\s*([A-Z][A-Za-z\s&\'-]+(?:Apartments?|Community|Communities|Homes?|Residences?|Living))',
        r'[•\-\*]\s*([A-Z][A-Za-z\s&\'-]+(?:Park|Place|Tower|Village|Square|Woods|Highland|Oaks|Glen|Hills|Pointe?))',
        r'\b([A-Z][A-Z][A-Za-z\s&\'-]{3,30})\s+(?:Apartments?|Community)',
        r'(?:at|@)\s+([A-Z][A-Za-z\s&\'-]+(?:Park|Place|Tower|Village))',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, text)
        apartments.extend([m.strip() for m in matches])

    # Remove duplicates and filter out common non-apartment words
    exclude_words = {'Grant Park', 'Piedmont Park', 'Olympic Park', 'Centennial Park'}
    unique_apartments = []
    seen = set()

    for apt in apartments:
        apt_clean = apt.strip()
        if apt_clean and apt_clean not in seen and apt_clean not in exclude_words:
            if len(apt_clean) > 3:  # Avoid very short matches
                seen.add(apt_clean)
                unique_apartments.append(apt_clean)

    return unique_apartments


def analyze_csv(csv_file: str) -> Dict:
    """Analyze CSV and extract apartment communities and URLs."""

    # Data structures
    apartment_counts = Counter()
    apartment_queries = defaultdict(list)

    url_counts = Counter()
    domain_counts = Counter()

    queries_with_citations = 0
    total_citations = 0
    total_queries = 0

    # Read CSV
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            total_queries += 1
            query_num = row.get('query_number', 'N/A')
            prompt = row.get('prompt', '')[:80]

            # Extract from OpenAI response
            openai_response = row.get('openai_response', '')

            # Extract apartment names
            apartments = extract_apartment_names(openai_response)
            for apt in apartments:
                apartment_counts[apt] += 1
                apartment_queries[apt].append(f"Query {query_num}: {prompt}")

            # Extract URLs
            urls = extract_urls_from_text(openai_response)
            if urls:
                queries_with_citations += 1
                total_citations += len(urls)

            for url in urls:
                url_counts[url] += 1
                # Extract domain
                domain = urlparse(url).netloc
                if domain:
                    domain_counts[domain] += 1

    return {
        'total_queries': total_queries,
        'queries_with_citations': queries_with_citations,
        'total_citations': total_citations,
        'apartment_counts': apartment_counts,
        'apartment_queries': apartment_queries,
        'url_counts': url_counts,
        'domain_counts': domain_counts,
    }


def print_report(data: Dict):
    """Print formatted analysis report."""

    print("\n" + "="*70)
    print("APARTMENT COMMUNITIES ANALYSIS")
    print("="*70)

    apartment_counts = data['apartment_counts']
    apartment_queries = data['apartment_queries']

    if apartment_counts:
        print(f"\nTotal unique communities found: {len(apartment_counts)}\n")

        for rank, (apt, count) in enumerate(apartment_counts.most_common(30), 1):
            print(f"{rank}. {apt} (mentioned {count} times)")
            queries = apartment_queries[apt][:3]  # Show first 3 queries
            for q in queries:
                print(f"   - {q}...")
            if len(apartment_queries[apt]) > 3:
                print(f"   - ... and {len(apartment_queries[apt]) - 3} more")
            print()
    else:
        print("\nNo apartment communities found.")

    print("\n" + "="*70)
    print("SOURCE CITATIONS ANALYSIS")
    print("="*70)

    domain_counts = data['domain_counts']
    url_counts = data['url_counts']

    print(f"\nTotal unique domains: {len(domain_counts)}")
    print(f"Total unique URLs: {len(url_counts)}\n")

    print("TOP 20 CITED DOMAINS:")
    for rank, (domain, count) in enumerate(domain_counts.most_common(20), 1):
        percentage = (count / data['total_citations'] * 100) if data['total_citations'] > 0 else 0
        print(f"{rank:2d}. {domain:40s} - {count:3d} citations ({percentage:.1f}%)")

    print("\n" + "="*70)
    print("SUMMARY STATISTICS")
    print("="*70)

    print(f"\nTotal queries processed: {data['total_queries']}")
    print(f"Queries with citations: {data['queries_with_citations']} ({data['queries_with_citations']/data['total_queries']*100:.1f}%)")
    print(f"Total citations found: {data['total_citations']}")
    print(f"Average citations per query: {data['total_citations']/data['total_queries']:.1f}")
    print(f"Unique apartment communities: {len(apartment_counts)}")
    print(f"Unique domains: {len(domain_counts)}")
    print(f"Unique URLs: {len(url_counts)}")
    print()


if __name__ == '__main__':
    import sys

    csv_file = sys.argv[1] if len(sys.argv) > 1 else 'dual_provider_results.csv'

    print(f"Analyzing: {csv_file}")

    data = analyze_csv(csv_file)
    print_report(data)
