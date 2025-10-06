#!/usr/bin/env python3
"""
Advanced analysis: Find which sources mention which top communities
"""

import csv
import re
from collections import defaultdict
from typing import Dict, List

def extract_urls_from_text(text: str) -> List[str]:
    """Extract all URLs from text."""
    urls = []

    # Markdown links
    markdown_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
    markdown_matches = re.findall(markdown_pattern, text)
    urls.extend([url for _, url in markdown_matches])

    # Bare URLs
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\])]+'
    bare_urls = re.findall(url_pattern, text)
    urls.extend(bare_urls)

    # Domain references
    domain_pattern = r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+(?:com|org|net|edu|gov|io|co|app|ai|dev|info|biz)\b'
    domains = re.findall(domain_pattern, text)
    urls.extend([f"https://{domain}" for domain in domains])

    return urls

def normalize_domain(url: str) -> str:
    """Normalize URL to base domain."""
    try:
        if not url.startswith('http'):
            url = f"https://{url}"
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        domain = re.sub(r'^www\.', '', domain)
        return domain if domain else url
    except:
        return url.lower()

def analyze_community_source_correlation(filepath: str):
    """Analyze which sources mention which top communities."""

    top_communities = [
        'The Mitchell',
        'The Mix Apartments',
        'Westmar Student Lofts',
        'The Rocca Piazza',
        'Roosevelt School',
        'Roosevelt School Apartments',
        'Park Central Atlanta'
    ]

    # Track which sources appear with which communities
    community_sources = defaultdict(lambda: defaultdict(int))

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            response = row.get('response', '').lower()

            # Check which top communities are mentioned
            mentioned_communities = []
            for community in top_communities:
                if community.lower() in response:
                    mentioned_communities.append(community)

            # Extract sources from this response
            urls = extract_urls_from_text(row.get('response', ''))
            sources = [normalize_domain(url) for url in urls]

            # Associate sources with communities
            for community in mentioned_communities:
                for source in sources:
                    if source and len(source) > 3:
                        community_sources[community][source] += 1

    # Print results
    print("\n# Top Communities and Their Most Common Sources\n")

    for community in top_communities:
        if community in community_sources:
            sources = community_sources[community]
            top_sources = sorted(sources.items(), key=lambda x: x[1], reverse=True)[:10]

            print(f"## {community}")
            print(f"**Total unique sources mentioning this property:** {len(sources)}\n")

            if top_sources:
                print("| Rank | Source | Co-occurrences |")
                print("|------|--------|----------------|")
                for rank, (source, count) in enumerate(top_sources, 1):
                    print(f"| {rank} | {source} | {count} |")
            print()

def analyze_source_diversity():
    """Analyze source type distribution."""

    source_categories = {
        'Social/Community': ['reddit.com', 'diggz.co'],
        'Rental Aggregators': ['apartmentlist.com', 'zillow.com', 'apartments.com',
                              'apartmentguide.com', 'zumper.com', 'apartmentfinder.com',
                              'rent.com', 'rentcafe.com'],
        'Real Estate': ['redfin.com', 'realtor.com', 'trulia.com', 'hotpads.com'],
        'Student Housing': ['offcampushousing.emory.edu', 'offcampus.housing.gatech.edu',
                           'georgiastateoffcampus.com'],
        'Local Atlanta': ['hereatlanta.com', 'rambleratlanta.com', 'whatnowatlanta.com',
                         'ajc.com', '11alive.com', 'axios.com'],
        'News/Media': ['nypost.com', 'apnews.com', 'multihousingnews.com'],
        'Housing Resources': ['atlantahousing.org', 'hafc.org', 'housinghelpcenter.com'],
        'Property-Specific': ['themarkatlanta.com', 'thedagnymidtown.com', 'theriveatlanta.com',
                             'parkcentralatlanta.com', 'livefultoncottonmill.com'],
    }

    print("\n# Source Category Distribution\n")
    print("| Category | Key Sources | Example Sites |")
    print("|----------|-------------|---------------|")

    for category, sources in source_categories.items():
        key_count = len(sources)
        examples = ', '.join(sources[:3])
        print(f"| {category} | {key_count} sources | {examples} |")

def main():
    filepath = '/Users/ericmckenna/Projects/ai-comparison-tool/atlanta_apartments_complete.csv'

    print("=" * 80)
    print("ADVANCED ANALYSIS: Community-Source Correlation")
    print("=" * 80)

    analyze_community_source_correlation(filepath)
    analyze_source_diversity()

    print("\n" + "=" * 80)
    print("Analysis complete!")
    print("=" * 80)

if __name__ == '__main__':
    main()
