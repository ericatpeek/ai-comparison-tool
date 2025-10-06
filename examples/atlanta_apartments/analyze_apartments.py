#!/usr/bin/env python3
"""
Analyze apartment batch processing results to extract and rank:
1. Apartment community names by mentions
2. Source domains by usage
"""

import csv
import re
from collections import Counter, defaultdict
from typing import Dict, List, Set, Tuple
import urllib.parse

def extract_urls_from_text(text: str) -> List[str]:
    """Extract all URLs from text using multiple patterns."""
    urls = []

    # Pattern 1: Markdown links [text](url)
    markdown_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
    markdown_matches = re.findall(markdown_pattern, text)
    urls.extend([url for _, url in markdown_matches])

    # Pattern 2: Inline citations (domain.com)(https://...)
    inline_citation_pattern = r'\([^)]*\)\(https?://[^)]+\)'
    inline_matches = re.findall(inline_citation_pattern, text)
    for match in inline_matches:
        url_match = re.search(r'https?://[^)]+', match)
        if url_match:
            urls.append(url_match.group())

    # Pattern 3: Bare URLs
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\])]+'
    bare_urls = re.findall(url_pattern, text)
    urls.extend(bare_urls)

    # Pattern 4: Domain references without protocol
    domain_pattern = r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+(?:com|org|net|edu|gov|io|co|app|ai|dev|info|biz)\b'
    domains = re.findall(domain_pattern, text)
    urls.extend([f"https://{domain}" for domain in domains])

    return urls

def normalize_domain(url: str) -> str:
    """Normalize URL to base domain."""
    try:
        if not url.startswith('http'):
            url = f"https://{url}"
        parsed = urllib.parse.urlparse(url)
        domain = parsed.netloc.lower()
        # Remove www. prefix
        domain = re.sub(r'^www\.', '', domain)
        return domain if domain else url
    except:
        return url.lower()

def extract_apartment_names(text: str) -> List[str]:
    """
    Extract apartment community names from text.
    Look for patterns like:
    - "The [Name]"
    - "[Name] Apartments"
    - Proper nouns in context of apartments/communities
    """
    communities = []

    # Common apartment name patterns
    patterns = [
        # "The [Name]" or "[Name] at [Location]"
        r'\b(?:The\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\s+(?:at|Apartments|Lofts|Tower|Towers|Place|House|Building|Commons|Court|Square|Station|Crossing|Park|Village|Manor|Estate|Heights|Ridge|Run|Green|Glen|Point|Pointe|Creek|Walk|Way|Landing|Reserve|Retreat)\b',

        # "The [Name]" as standalone
        r'\bThe\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\b(?=\s+(?:is|offers|features|provides|has|includes|boasts|located|in|near))',

        # "[Name] at [Location]"
        r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\s+at\s+[A-Z][a-z]+',

        # Quoted names
        r'"([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})"',

        # Bold/emphasized names (markdown)
        r'\*\*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\*\*',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, text)
        communities.extend([m.strip() for m in matches if isinstance(m, str)])

    # Additional: Look for numbered list items with capitalized names
    list_pattern = r'(?:^\d+\.|[-*])\s+\*?\*?([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,4})\*?\*?'
    list_matches = re.findall(list_pattern, text, re.MULTILINE)
    communities.extend([m.strip() for m in list_matches])

    return communities

def is_valid_community_name(name: str) -> bool:
    """Filter out false positives."""
    # Exclude common false positives
    exclude_words = {
        'Atlanta', 'Midtown', 'Buckhead', 'Downtown', 'Virginia', 'Highlands',
        'East Atlanta', 'West Midtown', 'Old Fourth', 'Grant Park', 'Inman Park',
        'Ponce City', 'Beltline', 'Marta', 'Georgia', 'Peachtree',
        'North', 'South', 'East', 'West', 'Central', 'Upper', 'Lower',
        'The Best', 'The Top', 'The Most', 'The Main', 'Here Are', 'Some Of',
        'Top Picks', 'Best Bets', 'Great Options', 'Good Choice',
        'I Have', 'You Can', 'They Are', 'This Is', 'These Are',
        'Month Rent', 'Security Deposit', 'Pet Fee', 'Application Fee',
        'Square Feet', 'Bedroom', 'Bathroom', 'Walk Score',
        'Summary Table', 'Next Steps', 'Summary Snapshot', 'General Trend',
        'Safety Enhancements', 'Check Official Crime Data', 'Emerging Areas',
        'New Developments', 'Average Rent Trends', 'Prime Luxury Locations',
        'Apartment Listing Platforms', 'User Recommendations', 'On Reddit',
        'Undisclosed Address', 'Additional Broader Listings', 'Best Value',
        'Classic Elegance', 'Free Garage Parking', 'South Atlanta', 'Southeast Atlanta',
        'Housing Authority', 'Public Housing', 'Recent Development', 'Garden District',
        'Balance Reviews', 'Condo Rentals', 'Furnished Options', 'Recommendation Tips',
        'Neighborhood Overview', 'Walking Distance', 'Transit Overview', 'High Bike Score',
        'Community Feedback', 'Newer Locations', 'Neighborhood Comparison Overview',
        'Traditional Apartments', 'Additional Neighborhood Insights', 'Fall Special',
        'The City', 'Castleberry Hill', 'Old Fourth Ward', 'Glenwood Park', 'Fourth Ward',
        'Candler Park', 'Castleberry Park', 'Ormewood Park', 'Sylvan Hills', 'Peachtree Park',
        'Brookwood Hills', 'Piedmont Heights', 'West End', 'Adair Park', 'Home Park',
        'North Buckhead', 'North Highland', 'East Midtown', 'Rock Springs', 'President Park',
        'Centennial Olympic', 'The Heights', 'Capitol View', 'College Park', 'East Point',
        'Arts Center', 'Sweet Auburn', 'Peachtree Center', 'Perimeter District', 'East Cobb',
        'Johns Creek', 'Artesian East', 'Emory Point', 'Georgia Tech', 'Georgia State University',
        'For Georgia Tech', 'Near Tech', 'The Connector', 'Front Porch', 'High Street',
        'The Boro', 'Prioritize Neighborhoods', 'Additional Georgia', 'National Nu',
        'Clark Community', 'Goat Farm', 'The Basement', 'Star Bar', 'Zillow Listing',
        'Big Bethel', 'Battle Creek',
        'Gwinnett County Public Schools', 'Johns Creek High School', 'Walton High School',
        'Piedmont Dog', 'Atlantic Station Dog', 'The District', 'The Hub', 'Use Georgia Tech',
        'The Earl', 'Variety Playhouse', 'Sabbath Brewing', 'Creative Loafing', 'Star Community Bar',
        'Centennial Yards', 'Fully Furnished Rooms For Rent', 'Townhouse Atlanta', 'Atlantic House',
        'Scout Living', 'Corso Atlanta', 'Arbor Terrace Cascade', 'Summerset Assisted Living Community',
    }

    # Exclude if too short or too long
    if len(name.split()) < 2 or len(name.split()) > 5:
        return False

    # Exclude if in exclusion list
    if name in exclude_words:
        return False

    # Exclude if starts with common false positive words
    exclude_starts = ['The Best', 'The Top', 'Here', 'Some', 'Many', 'Most', 'All', 'Other', 'This', 'These', 'That', 'Those', 'Check ', 'Use ', 'For ']
    if any(name.startswith(word) for word in exclude_starts):
        return False

    # Exclude generic phrases
    exclude_contains = ['Overview', 'Summary', 'Steps', 'Trends', 'Special', 'Tips', 'Insights', 'Score', 'Comparison', 'Feedback', 'Options', 'Listings', 'Table', 'Chart']
    if any(word in name for word in exclude_contains):
        return False

    # Must contain common apartment indicators or be a known proper name pattern
    apartment_indicators = ['Apartments', 'Lofts', 'Tower', 'Towers', 'Place', 'House', 'Building',
                           'Commons', 'Court', 'Square', 'Station', 'Crossing', 'Park', 'Village',
                           'Manor', 'Estate', 'Heights', 'Ridge', 'Run', 'Green', 'Glen', 'Point',
                           'Pointe', 'Creek', 'Walk', 'Way', 'Landing', 'Reserve', 'Retreat',
                           'Residences', 'Living', 'Flats', 'Mill', 'Factory', 'School', 'Villas']

    has_indicator = any(indicator in name for indicator in apartment_indicators)
    starts_with_the = name.startswith('The ')

    if not has_indicator and not starts_with_the:
        return False

    return True

def analyze_csv(filepath: str) -> Tuple[Counter, Counter, Dict]:
    """Analyze CSV file and extract apartment names and sources."""

    apartment_mentions = Counter()
    source_mentions = Counter()
    query_data = defaultdict(lambda: {'apartments': set(), 'sources': set()})

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            query_num = row.get('query_number', '')
            response = row.get('response', '')

            if not response:
                continue

            # Extract apartment names
            raw_communities = extract_apartment_names(response)
            valid_communities = [c for c in raw_communities if is_valid_community_name(c)]

            # Normalize variations (case-insensitive)
            normalized_communities = []
            for community in valid_communities:
                # Remove "The" prefix for comparison but keep for display
                normalized = community.strip()
                normalized_communities.append(normalized)
                apartment_mentions[normalized] += 1
                if query_num:
                    query_data[query_num]['apartments'].add(normalized)

            # Extract sources
            urls = extract_urls_from_text(response)
            for url in urls:
                domain = normalize_domain(url)
                if domain and len(domain) > 3:  # Filter out very short domains
                    source_mentions[domain] += 1
                    if query_num:
                        query_data[query_num]['sources'].add(domain)

    return apartment_mentions, source_mentions, query_data

def print_ranking_table(counter: Counter, title: str, column_name: str):
    """Print a formatted markdown table of rankings."""
    print(f"\n## {title}\n")

    total = sum(counter.values())
    print(f"**Total {column_name}s Found:** {len(counter)}")
    print(f"**Total Mentions:** {total}\n")

    # Table header
    print(f"| Rank | {column_name} | Mentions | % of Total |")
    print(f"|------|{'-' * len(column_name)}|----------|-----------|")

    # Table rows
    for rank, (item, count) in enumerate(counter.most_common(), 1):
        percentage = (count / total * 100) if total > 0 else 0
        print(f"| {rank} | {item} | {count} | {percentage:.1f}% |")

def print_summary_statistics(apartment_counter: Counter, source_counter: Counter, query_data: Dict):
    """Print summary statistics."""
    print("\n## Summary Statistics\n")

    total_queries = len(query_data)
    total_apartments = len(apartment_counter)
    total_sources = len(source_counter)
    total_apartment_mentions = sum(apartment_counter.values())
    total_source_mentions = sum(source_counter.values())

    print(f"- **Total Queries Processed:** {total_queries}")
    print(f"- **Unique Apartment Communities Found:** {total_apartments}")
    print(f"- **Total Apartment Mentions:** {total_apartment_mentions}")
    print(f"- **Average Mentions per Community:** {total_apartment_mentions / total_apartments if total_apartments > 0 else 0:.1f}")
    print(f"- **Unique Source Domains Found:** {total_sources}")
    print(f"- **Total Source Citations:** {total_source_mentions}")
    print(f"- **Average Citations per Source:** {total_source_mentions / total_sources if total_sources > 0 else 0:.1f}")

    # Per-query statistics
    apartments_per_query = [len(data['apartments']) for data in query_data.values()]
    sources_per_query = [len(data['sources']) for data in query_data.values()]

    if apartments_per_query:
        print(f"- **Average Apartments per Query:** {sum(apartments_per_query) / len(apartments_per_query):.1f}")
    if sources_per_query:
        print(f"- **Average Sources per Query:** {sum(sources_per_query) / len(sources_per_query):.1f}")

def find_interesting_patterns(apartment_counter: Counter, source_counter: Counter):
    """Identify interesting patterns in the data."""
    print("\n## Interesting Patterns and Insights\n")

    # Top 5 apartments
    top_apartments = apartment_counter.most_common(5)
    print("### Most Mentioned Apartment Communities")
    for name, count in top_apartments:
        print(f"- **{name}**: {count} mentions")

    # Top 5 sources
    top_sources = source_counter.most_common(5)
    print("\n### Most Cited Sources")
    for domain, count in top_sources:
        print(f"- **{domain}**: {count} citations")

    # Distribution analysis
    apartment_counts = list(apartment_counter.values())
    source_counts = list(source_counter.values())

    print("\n### Distribution Insights")

    if apartment_counts:
        single_mention_apartments = sum(1 for c in apartment_counts if c == 1)
        high_mention_apartments = sum(1 for c in apartment_counts if c >= 5)
        print(f"- **Single-mention communities:** {single_mention_apartments} ({single_mention_apartments / len(apartment_counts) * 100:.1f}%)")
        print(f"- **Highly-mentioned communities (5+ mentions):** {high_mention_apartments}")

    if source_counts:
        single_cite_sources = sum(1 for c in source_counts if c == 1)
        high_cite_sources = sum(1 for c in source_counts if c >= 10)
        print(f"- **Single-citation sources:** {single_cite_sources} ({single_cite_sources / len(source_counts) * 100:.1f}%)")
        print(f"- **Frequently-cited sources (10+ citations):** {high_cite_sources}")

def main():
    filepath = '/Users/ericmckenna/Projects/ai-comparison-tool/atlanta_apartments_complete.csv'

    print("# Atlanta Apartments Analysis Report")
    print("=" * 80)

    print("\nAnalyzing CSV file...")
    apartment_counter, source_counter, query_data = analyze_csv(filepath)

    # Print rankings
    print_ranking_table(apartment_counter, "Apartment Communities Ranked by Mentions", "Community Name")
    print_ranking_table(source_counter, "Sources Ranked by Usage", "Source Domain")

    # Print statistics
    print_summary_statistics(apartment_counter, source_counter, query_data)

    # Print insights
    find_interesting_patterns(apartment_counter, source_counter)

    print("\n" + "=" * 80)
    print("Analysis complete!")

if __name__ == '__main__':
    main()
