#!/usr/bin/env python3
"""
Dual-Provider Batch Web Search Processor

Process queries through BOTH OpenAI Responses API and Gemini with Google Search grounding.
Outputs side-by-side comparison CSV with citations from both providers.

This script runs both providers for every query, handling failures independently so that
if one provider fails, the other still processes successfully.

Usage:
    python batch_dual_provider_websearch.py --queries-file sample_queries.txt
    python batch_dual_provider_websearch.py --queries-file queries.json --output results.csv
    python batch_dual_provider_websearch.py --queries-file queries.txt --openai-delay 1.0 --gemini-delay 1.5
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
from utils.file_utils import load_api_keys, load_queries_from_file
from utils.api_clients import call_openai_responses_api, call_gemini_grounding_api

# OpenAI Responses API
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: openai package not installed. OpenAI provider will be skipped.")

# Google Gemini API (new SDK)
try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("Warning: google-genai package not installed. Gemini provider will be skipped.")


def process_batch_dual_provider(
    queries: List[str],
    api_keys: Dict[str, str],
    output_file: str,
    openai_model: str = "gpt-4o",
    gemini_model: str = "gemini-2.5-flash",
    openai_delay: float = 1.0,
    gemini_delay: float = 1.0,
    verbose: bool = True
) -> Dict[str, Any]:
    """
    Process batch of queries through both providers with web search.

    Each query is processed by BOTH OpenAI and Gemini independently.
    Failures in one provider don't affect the other.

    Args:
        queries: List of query strings
        api_keys: Dictionary with 'openai' and 'gemini' keys
        output_file: CSV output file path
        openai_model: OpenAI model to use
        gemini_model: Gemini model to use
        openai_delay: Delay after OpenAI calls (seconds)
        gemini_delay: Delay after Gemini calls (seconds)
        verbose: Print progress

    Returns:
        Statistics dictionary
    """
    stats = {
        'total_queries': len(queries),
        'openai_successful': 0,
        'openai_failed': 0,
        'openai_with_citations': 0,
        'openai_total_citations': 0,
        'gemini_successful': 0,
        'gemini_failed': 0,
        'gemini_with_citations': 0,
        'gemini_total_citations': 0,
        'start_time': datetime.now(),
        'end_time': None
    }

    # Check which providers are available
    has_openai = bool(api_keys.get('openai')) and OPENAI_AVAILABLE
    has_gemini = bool(api_keys.get('gemini')) and GEMINI_AVAILABLE

    if not has_openai and not has_gemini:
        print("Error: No API keys available for either provider")
        return stats

    if verbose:
        providers = []
        if has_openai:
            providers.append(f"OpenAI ({openai_model})")
        if has_gemini:
            providers.append(f"Gemini ({gemini_model})")
        print(f"\nProcessing with providers: {', '.join(providers)}")

    # Create or append to CSV
    file_exists = os.path.isfile(output_file)

    with open(output_file, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'timestamp',
            'query_number',
            'prompt',
            'openai_response',
            'openai_num_citations',
            'openai_citation_urls',
            'openai_citation_titles',
            'openai_success',
            'openai_error',
            'gemini_response',
            'gemini_num_citations',
            'gemini_citation_urls',
            'gemini_citation_titles',
            'gemini_success',
            'gemini_error',
            'model_openai',
            'model_gemini'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        for idx, query in enumerate(queries, 1):
            if verbose:
                print(f"\nProcessing query {idx}/{len(queries)}")
                print(f"Query: {query[:80]}...")

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Initialize results with failure defaults
            openai_result = {
                'content': None,
                'citations': [],
                'citation_urls': [],
                'citation_titles': [],
                'success': False,
                'error': 'No API key or package not available'
            }

            gemini_result = {
                'content': None,
                'citations': [],
                'citation_urls': [],
                'citation_titles': [],
                'success': False,
                'error': 'No API key or package not available'
            }

            # Call OpenAI if available
            if has_openai:
                openai_result = call_openai_responses_api(
                    prompt=query,
                    api_key=api_keys['openai'],
                    model=openai_model,
                    verbose=verbose
                )

                # Update stats
                if openai_result['success']:
                    stats['openai_successful'] += 1
                    if openai_result['citation_urls']:
                        stats['openai_with_citations'] += 1
                        stats['openai_total_citations'] += len(openai_result['citation_urls'])
                else:
                    stats['openai_failed'] += 1

                # Rate limiting delay
                time.sleep(openai_delay)
            else:
                stats['openai_failed'] += 1

            # Call Gemini if available
            if has_gemini:
                gemini_result = call_gemini_grounding_api(
                    prompt=query,
                    api_key=api_keys['gemini'],
                    model=gemini_model,
                    verbose=verbose
                )

                # Update stats
                if gemini_result['success']:
                    stats['gemini_successful'] += 1
                    if gemini_result['citation_urls']:
                        stats['gemini_with_citations'] += 1
                        stats['gemini_total_citations'] += len(gemini_result['citation_urls'])
                else:
                    stats['gemini_failed'] += 1

                # Rate limiting delay
                time.sleep(gemini_delay)
            else:
                stats['gemini_failed'] += 1

            # Prepare CSV row
            row = {
                'timestamp': timestamp,
                'query_number': idx,
                'prompt': query,
                'openai_response': openai_result['content'],
                'openai_num_citations': len(openai_result['citation_urls']),
                'openai_citation_urls': '|'.join(openai_result['citation_urls']) if openai_result['citation_urls'] else '',
                'openai_citation_titles': '|'.join(openai_result['citation_titles']) if openai_result['citation_titles'] else '',
                'openai_success': openai_result['success'],
                'openai_error': openai_result['error'] if openai_result['error'] else '',
                'gemini_response': gemini_result['content'],
                'gemini_num_citations': len(gemini_result['citation_urls']),
                'gemini_citation_urls': '|'.join(gemini_result['citation_urls']) if gemini_result['citation_urls'] else '',
                'gemini_citation_titles': '|'.join(gemini_result['citation_titles']) if gemini_result['citation_titles'] else '',
                'gemini_success': gemini_result['success'],
                'gemini_error': gemini_result['error'] if gemini_result['error'] else '',
                'model_openai': openai_model if has_openai else '',
                'model_gemini': gemini_model if has_gemini else ''
            }

            writer.writerow(row)

    stats['end_time'] = datetime.now()
    stats['duration'] = (stats['end_time'] - stats['start_time']).total_seconds()

    return stats


def print_summary(stats: Dict[str, Any]):
    """Print batch processing summary."""
    print("\n" + "="*60)
    print("DUAL-PROVIDER BATCH PROCESSING SUMMARY")
    print("="*60)
    print(f"Total queries: {stats['total_queries']}")
    print(f"Duration: {stats['duration']:.2f} seconds")

    print(f"\nOpenAI Results:")
    print(f"  ✓ Successful: {stats['openai_successful']}")
    print(f"  ✗ Failed: {stats['openai_failed']}")
    print(f"  Citations:")
    print(f"    - Queries with citations: {stats['openai_with_citations']}")
    print(f"    - Total citations: {stats['openai_total_citations']}")
    if stats['openai_with_citations'] > 0:
        avg = stats['openai_total_citations'] / stats['openai_with_citations']
        print(f"    - Average per query: {avg:.1f}")

    print(f"\nGemini Results:")
    print(f"  ✓ Successful: {stats['gemini_successful']}")
    print(f"  ✗ Failed: {stats['gemini_failed']}")
    print(f"  Citations:")
    print(f"    - Queries with citations: {stats['gemini_with_citations']}")
    print(f"    - Total citations: {stats['gemini_total_citations']}")
    if stats['gemini_with_citations'] > 0:
        avg = stats['gemini_total_citations'] / stats['gemini_with_citations']
        print(f"    - Average per query: {avg:.1f}")

    print("="*60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Batch process queries through both OpenAI and Gemini with web search',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process queries from text file (both providers)
  python batch_dual_provider_websearch.py --queries-file sample_queries.txt

  # Custom output file and models
  python batch_dual_provider_websearch.py --queries-file queries.txt \\
    --output results.csv \\
    --openai-model gpt-5 \\
    --gemini-model gemini-2.5-pro

  # Different delays per provider
  python batch_dual_provider_websearch.py --queries-file queries.txt \\
    --openai-delay 1.0 \\
    --gemini-delay 1.5

  # Quiet mode
  python batch_dual_provider_websearch.py --queries-file queries.txt --quiet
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
        default='dual_provider_results.csv',
        help='Output CSV file (default: dual_provider_results.csv)'
    )

    parser.add_argument(
        '--openai-model',
        type=str,
        default='gpt-4o',
        help='OpenAI model to use (default: gpt-4o)'
    )

    parser.add_argument(
        '--gemini-model',
        type=str,
        default='gemini-2.5-flash',
        help='Gemini model to use (default: gemini-2.5-flash)'
    )

    parser.add_argument(
        '--openai-delay',
        type=float,
        default=1.0,
        help='Delay after OpenAI calls in seconds (default: 1.0)'
    )

    parser.add_argument(
        '--gemini-delay',
        type=float,
        default=1.0,
        help='Delay after Gemini calls in seconds (default: 1.0)'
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

    # Load API keys
    if not args.quiet:
        print(f"Loading API keys from {args.config}...")

    api_keys = load_api_keys(args.config)

    # Validate at least one provider is available
    if not api_keys.get('openai') and not api_keys.get('gemini'):
        print("Error: No API keys found. Please provide at least one API key:")
        print("  1. Create api_keys.json with {'openai': 'key', 'gemini': 'key'}")
        print("  2. Set OPENAI_API_KEY or GEMINI_API_KEY environment variable")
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
        print(f"Output: {args.output}")
        print(f"OpenAI: {args.openai_model} (delay: {args.openai_delay}s)")
        print(f"Gemini: {args.gemini_model} (delay: {args.gemini_delay}s)")

    # Process batch
    stats = process_batch_dual_provider(
        queries=queries,
        api_keys=api_keys,
        output_file=args.output,
        openai_model=args.openai_model,
        gemini_model=args.gemini_model,
        openai_delay=args.openai_delay,
        gemini_delay=args.gemini_delay,
        verbose=not args.quiet
    )

    # Print summary
    if not args.quiet:
        print_summary(stats)
        print(f"\nResults saved to: {args.output}")


if __name__ == "__main__":
    main()
