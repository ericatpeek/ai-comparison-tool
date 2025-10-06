#!/usr/bin/env python3
"""
Batch Desktop Conversation Processor

Process multiple queries through OpenAI Responses API with web search,
simulating ChatGPT desktop conversations for each query. Results are saved
to CSV with responses, citations, and metadata.

Usage:
    python batch_desktop_conversation.py --queries-file sample_queries.txt
    python batch_desktop_conversation.py --queries-file queries.json --output results.csv
    python batch_desktop_conversation.py --queries-file sample_queries.txt --delay 2.0
"""

import os
import sys
import csv
import json
import time
import argparse
from datetime import datetime
from typing import List, Dict, Any, Optional

# Import shared utilities
from utils.file_utils import load_queries_from_file

try:
    from openai import OpenAI
except ImportError:
    print("Error: openai package not installed. Run: pip install openai")
    sys.exit(1)


def call_responses_api_with_search(
    prompt: str,
    api_key: str,
    model: str = "gpt-4o",
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Call OpenAI Responses API with web search enabled.

    Args:
        prompt: User query
        api_key: OpenAI API key
        model: Model to use
        verbose: Print detailed progress

    Returns:
        Dictionary with response, citations, and metadata
    """
    client = OpenAI(api_key=api_key)

    try:
        if verbose:
            print(f"  Calling Responses API with web search...")

        response = client.responses.create(
            model=model,
            tools=[{"type": "web_search"}],
            input=prompt
        )

        # Extract response text
        output_text = response.output_text if hasattr(response, 'output_text') else str(response)

        # Extract citations
        citations = []
        citation_urls = []
        if hasattr(response, 'annotations'):
            for annotation in response.annotations:
                if hasattr(annotation, 'type') and annotation.type == 'url_citation':
                    url = getattr(annotation, 'url', None)
                    title = getattr(annotation, 'title', None)
                    citations.append({
                        'url': url,
                        'title': title,
                        'location': getattr(annotation, 'location', None)
                    })
                    if url:
                        citation_urls.append(url)

        return {
            'content': output_text,
            'citations': citations,
            'citation_urls': citation_urls,
            'success': True,
            'error': None
        }

    except Exception as e:
        return {
            'content': None,
            'citations': [],
            'citation_urls': [],
            'success': False,
            'error': str(e)
        }


def process_batch_with_web_search(
    queries: List[str],
    api_key: str,
    output_file: str,
    model: str = "gpt-4o",
    delay: float = 1.0,
    verbose: bool = True
) -> Dict[str, Any]:
    """
    Process batch of queries through Responses API with web search.

    Args:
        queries: List of query strings
        api_key: OpenAI API key
        output_file: CSV output file path
        model: OpenAI model to use
        delay: Delay between queries in seconds
        verbose: Print progress

    Returns:
        Statistics dictionary
    """
    stats = {
        'total_queries': len(queries),
        'successful': 0,
        'failed': 0,
        'queries_with_citations': 0,
        'total_citations': 0,
        'start_time': datetime.now(),
        'end_time': None
    }

    # Create or append to CSV
    file_exists = os.path.isfile(output_file)

    with open(output_file, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'timestamp',
            'query_number',
            'prompt',
            'response',
            'num_citations',
            'citation_urls',
            'citation_titles',
            'success',
            'error',
            'model'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        for idx, query in enumerate(queries, 1):
            if verbose:
                print(f"\nProcessing query {idx}/{len(queries)}")
                print(f"Query: {query[:80]}...")

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Call API
            result = call_responses_api_with_search(
                prompt=query,
                api_key=api_key,
                model=model,
                verbose=verbose
            )

            # Update stats
            if result['success']:
                stats['successful'] += 1
                if result['citations']:
                    stats['queries_with_citations'] += 1
                    stats['total_citations'] += len(result['citations'])

                if verbose:
                    print(f"  ✓ Success - {len(result['citations'])} citations")
            else:
                stats['failed'] += 1
                if verbose:
                    print(f"  ✗ Failed: {result['error']}")

            # Prepare citation data
            citation_urls = '|'.join(result['citation_urls']) if result['citation_urls'] else ''
            citation_titles = '|'.join([c['title'] or '' for c in result['citations']]) if result['citations'] else ''

            # Write to CSV
            row = {
                'timestamp': timestamp,
                'query_number': idx,
                'prompt': query,
                'response': result['content'],
                'num_citations': len(result['citations']),
                'citation_urls': citation_urls,
                'citation_titles': citation_titles,
                'success': result['success'],
                'error': result['error'],
                'model': model
            }
            writer.writerow(row)

            # Delay between queries (except last one)
            if idx < len(queries):
                time.sleep(delay)

    stats['end_time'] = datetime.now()
    stats['duration'] = (stats['end_time'] - stats['start_time']).total_seconds()

    return stats


def print_summary(stats: Dict[str, Any]):
    """Print batch processing summary."""
    print("\n" + "="*60)
    print("BATCH DESKTOP CONVERSATION PROCESSING SUMMARY")
    print("="*60)
    print(f"Total queries: {stats['total_queries']}")
    print(f"Duration: {stats['duration']:.2f} seconds")
    print(f"\nResults:")
    print(f"  ✓ Successful: {stats['successful']}")
    print(f"  ✗ Failed: {stats['failed']}")
    print(f"\nCitations:")
    print(f"  Queries with citations: {stats['queries_with_citations']}")
    print(f"  Total citations found: {stats['total_citations']}")
    if stats['queries_with_citations'] > 0:
        avg_citations = stats['total_citations'] / stats['queries_with_citations']
        print(f"  Average per query: {avg_citations:.1f}")
    print("="*60)


def load_api_key(config_file: str = 'api_keys.json') -> str:
    """Load OpenAI API key from config file or environment."""
    from utils.file_utils import load_api_keys

    api_keys = load_api_keys(config_file)

    if api_keys.get('openai'):
        return api_keys['openai']

    raise ValueError(
        "OpenAI API key not found. Please either:\n"
        "  1. Create api_keys.json with {'openai': 'your-key'}\n"
        "  2. Set OPENAI_API_KEY environment variable"
    )


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Batch process queries through OpenAI Responses API with web search',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process queries from text file
  python batch_desktop_conversation.py --queries-file sample_queries.txt

  # Custom output file and delay
  python batch_desktop_conversation.py --queries-file queries.txt --output results.csv --delay 2.0

  # Use specific model
  python batch_desktop_conversation.py --queries-file queries.txt --model gpt-5

  # Quiet mode
  python batch_desktop_conversation.py --queries-file queries.txt --quiet
        """
    )

    parser.add_argument(
        '--queries-file',
        type=str,
        required=True,
        help='File containing queries (text or JSON format)'
    )

    parser.add_argument(
        '--output',
        type=str,
        default='batch_desktop_results.csv',
        help='Output CSV file (default: batch_desktop_results.csv)'
    )

    parser.add_argument(
        '--model',
        type=str,
        default='gpt-4o',
        help='OpenAI model to use (default: gpt-4o)'
    )

    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='Delay between queries in seconds (default: 1.0)'
    )

    parser.add_argument(
        '--config',
        type=str,
        default='api_keys.json',
        help='API keys configuration file (default: api_keys.json)'
    )

    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Minimize output'
    )

    args = parser.parse_args()

    # Load API key
    try:
        api_key = load_api_key(args.config)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    # Load queries
    if not args.quiet:
        print(f"Loading queries from {args.queries_file}...")

    queries = load_queries_from_file(args.queries_file)

    if not queries:
        print(f"Error: No queries found in {args.queries_file}")
        sys.exit(1)

    if not args.quiet:
        print(f"Loaded {len(queries)} queries")
        print(f"Model: {args.model}")
        print(f"Output: {args.output}")
        print(f"Delay: {args.delay}s between queries")
        print(f"\nStarting batch processing...\n")

    # Process batch
    stats = process_batch_with_web_search(
        queries=queries,
        api_key=api_key,
        output_file=args.output,
        model=args.model,
        delay=args.delay,
        verbose=not args.quiet
    )

    # Print summary
    if not args.quiet:
        print_summary(stats)
        print(f"\nResults saved to: {args.output}")


if __name__ == "__main__":
    main()
