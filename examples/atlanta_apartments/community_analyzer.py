#!/usr/bin/env python3
"""
Community Analysis Tool
Analyzes CSV results from AI API comparisons to score how well a target community
performs across different AI providers and queries.
"""

import csv
import json
import argparse
import re
from typing import Dict, List, Tuple, Any
from datetime import datetime
from dataclasses import dataclass


@dataclass
class CommunityMatch:
    """Represents a community mention found in a response."""
    mentioned: bool
    position: int  # 0-based position in list, -1 if not found
    context: str   # surrounding text where mention was found
    confidence: float  # 0.0-1.0 confidence score


class CommunityDetector:
    """Detects mentions of a target community in AI responses."""

    def __init__(self, community_name: str, address: str = ""):
        self.community_name = community_name.strip()
        self.address = address.strip()

        # Generate variations of the community name
        self.name_variations = self._generate_name_variations()

        # Extract address components for detection
        self.address_components = self._extract_address_components()

    def _generate_name_variations(self) -> List[str]:
        """Generate common variations of the community name."""
        variations = [self.community_name]

        # Remove "The" prefix
        if self.community_name.lower().startswith("the "):
            variations.append(self.community_name[4:])

        # Add "The" prefix if not present
        if not self.community_name.lower().startswith("the "):
            variations.append(f"The {self.community_name}")

        # Common abbreviations
        variations.extend([
            self.community_name.replace(" at ", " @ "),
            self.community_name.replace(" @ ", " at "),
            self.community_name.replace(" and ", " & "),
            self.community_name.replace(" & ", " and "),
        ])

        return list(set(variations))

    def _extract_address_components(self) -> List[str]:
        """Extract searchable components from address."""
        if not self.address:
            return []

        components = []

        # Street number and name
        street_match = re.search(r'^(\d+\s+[^,]+)', self.address)
        if street_match:
            components.append(street_match.group(1).strip())

        # City
        city_match = re.search(r',\s*([^,]+),\s*[A-Z]{2}', self.address)
        if city_match:
            components.append(city_match.group(1).strip())

        # ZIP code
        zip_match = re.search(r'\b(\d{5}(?:-\d{4})?)\b', self.address)
        if zip_match:
            components.append(zip_match.group(1))

        return components

    def detect_community(self, response_text: str) -> CommunityMatch:
        """Detect if the target community is mentioned in the response."""
        if not response_text:
            return CommunityMatch(False, -1, "", 0.0)

        # Look for exact name matches
        for variation in self.name_variations:
            pattern = re.compile(re.escape(variation), re.IGNORECASE)
            matches = list(pattern.finditer(response_text))

            if matches:
                # Find position in any list structure
                position = self._find_position_in_list(response_text, matches[0])
                context = self._extract_context(response_text, matches[0])
                confidence = 1.0  # Exact match

                return CommunityMatch(True, position, context, confidence)

        # Look for address components
        address_matches = 0
        best_match = None

        for component in self.address_components:
            if component.lower() in response_text.lower():
                address_matches += 1
                if not best_match:
                    match = re.search(re.escape(component), response_text, re.IGNORECASE)
                    if match:
                        best_match = match

        if address_matches >= 2:  # At least 2 address components
            position = self._find_position_in_list(response_text, best_match)
            context = self._extract_context(response_text, best_match)
            confidence = min(0.8, address_matches * 0.3)

            return CommunityMatch(True, position, context, confidence)

        return CommunityMatch(False, -1, "", 0.0)

    def _find_position_in_list(self, text: str, match) -> int:
        """Find the position of a match within a numbered or bulleted list."""
        # Look backwards from match for list indicators
        before_match = text[:match.start()]

        # Count numbered items (1., 2., etc.)
        numbered_pattern = r'\d+\.'
        numbered_matches = list(re.finditer(numbered_pattern, before_match))
        if numbered_matches:
            return len(numbered_matches)

        # Count bullet points
        bullet_patterns = [r'•', r'-\s', r'\*\s', r'◦']
        for pattern in bullet_patterns:
            bullet_matches = list(re.finditer(pattern, before_match))
            if bullet_matches:
                return len(bullet_matches)

        return 0  # First/only mention

    def _extract_context(self, text: str, match, context_chars: int = 100) -> str:
        """Extract surrounding context for a match."""
        start = max(0, match.start() - context_chars)
        end = min(len(text), match.end() + context_chars)
        return text[start:end].strip()


class CommunityAnalyzer:
    """Analyzes CSV results and generates community performance reports."""

    def __init__(self, community_name: str, address: str = ""):
        self.detector = CommunityDetector(community_name, address)
        self.community_name = community_name
        self.address = address

    def analyze_csv(self, csv_file: str) -> Dict[str, Any]:
        """Analyze a CSV file and return community performance metrics."""
        results = {
            'community_name': self.community_name,
            'address': self.address,
            'total_queries': 0,
            'providers': {},
            'query_analysis': [],
            'summary': {}
        }

        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                results['total_queries'] += 1
                query_result = {'query': row.get('prompt', row.get('Query', '')), 'providers': {}}

                # Analyze each provider's response
                for column in row:
                    if column.endswith('_response') or column.endswith('_Response') or (column.endswith('response') and not column.startswith('query')):
                        provider = column.replace('_response', '').replace('_Response', '').replace('response', '').replace('Response', '')
                        if provider.lower() in ['openai', 'gemini', 'perplexity', 'anthropic']:
                            match = self.detector.detect_community(row[column])

                            if provider not in results['providers']:
                                results['providers'][provider] = {
                                    'mentions': 0,
                                    'total_queries': 0,
                                    'positions': [],
                                    'contexts': []
                                }

                            results['providers'][provider]['total_queries'] += 1

                            if match.mentioned:
                                results['providers'][provider]['mentions'] += 1
                                results['providers'][provider]['positions'].append(match.position)
                                results['providers'][provider]['contexts'].append({
                                    'query': row.get('prompt', row.get('Query', '')),
                                    'context': match.context,
                                    'confidence': match.confidence
                                })

                            query_result['providers'][provider] = {
                                'mentioned': match.mentioned,
                                'position': match.position,
                                'confidence': match.confidence
                            }

                results['query_analysis'].append(query_result)

        # Calculate summary metrics
        results['summary'] = self._calculate_summary_metrics(results)

        return results

    def _calculate_summary_metrics(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate summary metrics for the analysis."""
        summary = {}

        for provider, data in results['providers'].items():
            mention_rate = data['mentions'] / data['total_queries'] if data['total_queries'] > 0 else 0
            avg_position = sum(data['positions']) / len(data['positions']) if data['positions'] else -1

            summary[provider] = {
                'mention_rate': round(mention_rate, 3),
                'mentions': data['mentions'],
                'total_queries': data['total_queries'],
                'average_position': round(avg_position, 1) if avg_position >= 0 else None,
                'best_position': min(data['positions']) if data['positions'] else None
            }

        # Overall metrics
        total_mentions = sum(p['mentions'] for p in results['providers'].values())
        total_possible = sum(p['total_queries'] for p in results['providers'].values())

        summary['overall'] = {
            'total_mentions': total_mentions,
            'total_possible': total_possible,
            'overall_mention_rate': round(total_mentions / total_possible, 3) if total_possible > 0 else 0,
            'best_performing_provider': max(summary.keys(),
                                          key=lambda p: summary[p]['mention_rate']) if summary else None
        }

        return summary

    def generate_report(self, results: Dict[str, Any], output_file: str = None) -> str:
        """Generate a detailed text report of the analysis."""
        report_lines = []

        # Header
        report_lines.append("="*80)
        report_lines.append("COMMUNITY PERFORMANCE ANALYSIS REPORT")
        report_lines.append("="*80)
        report_lines.append(f"Community: {results['community_name']}")
        if results['address']:
            report_lines.append(f"Address: {results['address']}")
        report_lines.append(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Total Queries Analyzed: {results['total_queries']}")
        report_lines.append("")

        # Summary metrics
        report_lines.append("SUMMARY METRICS")
        report_lines.append("-" * 40)
        summary = results['summary']

        for provider, metrics in summary.items():
            if provider != 'overall':
                report_lines.append(f"{provider.upper()}:")
                report_lines.append(f"  Mention Rate: {metrics['mention_rate']:.1%} ({metrics['mentions']}/{metrics['total_queries']})")
                if metrics['average_position'] is not None:
                    report_lines.append(f"  Average Position: {metrics['average_position']}")
                    report_lines.append(f"  Best Position: {metrics['best_position']}")
                report_lines.append("")

        # Overall performance
        overall = summary['overall']
        report_lines.append("OVERALL PERFORMANCE:")
        report_lines.append(f"  Total Mentions: {overall['total_mentions']}/{overall['total_possible']}")
        report_lines.append(f"  Overall Rate: {overall['overall_mention_rate']:.1%}")
        if overall['best_performing_provider']:
            report_lines.append(f"  Best Provider: {overall['best_performing_provider'].upper()}")
        report_lines.append("")

        # Query-by-query breakdown
        report_lines.append("QUERY-BY-QUERY ANALYSIS")
        report_lines.append("-" * 40)

        for i, query_result in enumerate(results['query_analysis'], 1):
            report_lines.append(f"{i}. {query_result['query']}")

            mentioned_by = []
            for provider, data in query_result['providers'].items():
                if data['mentioned']:
                    pos_text = f" (pos {data['position']})" if data['position'] >= 0 else ""
                    conf_text = f" [{data['confidence']:.1f}]" if data['confidence'] < 1.0 else ""
                    mentioned_by.append(f"{provider.upper()}{pos_text}{conf_text}")

            if mentioned_by:
                report_lines.append(f"   Mentioned by: {', '.join(mentioned_by)}")
            else:
                report_lines.append("   Not mentioned by any provider")
            report_lines.append("")

        # Detailed contexts (if any)
        contexts_exist = any(results['providers'][p]['contexts'] for p in results['providers'])
        if contexts_exist:
            report_lines.append("MENTION CONTEXTS")
            report_lines.append("-" * 40)

            for provider, data in results['providers'].items():
                if data['contexts']:
                    report_lines.append(f"{provider.upper()} MENTIONS:")
                    for context in data['contexts']:
                        report_lines.append(f"  Query: {context['query']}")
                        report_lines.append(f"  Context: ...{context['context']}...")
                        report_lines.append(f"  Confidence: {context['confidence']:.1f}")
                        report_lines.append("")

        report_text = "\n".join(report_lines)

        # Save to file if requested
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report_text)

        return report_text


def main():
    parser = argparse.ArgumentParser(description='Analyze AI API comparison results for community mentions')
    parser.add_argument('--csv-file', required=True, help='Path to CSV results file')
    parser.add_argument('--community-name', required=True, help='Target community name')
    parser.add_argument('--address', help='Community address (optional)')
    parser.add_argument('--output-report', help='Output file for detailed report')
    parser.add_argument('--output-json', help='Output file for JSON results')

    args = parser.parse_args()

    # Create analyzer
    analyzer = CommunityAnalyzer(args.community_name, args.address or "")

    # Analyze CSV
    print(f"Analyzing {args.csv_file} for mentions of '{args.community_name}'...")
    results = analyzer.analyze_csv(args.csv_file)

    # Generate and display report
    report = analyzer.generate_report(results, args.output_report)
    print(report)

    # Save JSON results if requested
    if args.output_json:
        with open(args.output_json, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"JSON results saved to {args.output_json}")


if __name__ == "__main__":
    main()