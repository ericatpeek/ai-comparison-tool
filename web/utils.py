"""CSV parsing and utility functions for AI Comparison Tool web interface.

This module provides pure functions for CSV file operations, citation extraction,
and metadata retrieval. All functions follow functional programming patterns with
no side effects.
"""

import csv
import os
import re
from datetime import datetime
from typing import List, Dict, Optional, Any
from urllib.parse import urlparse


def get_all_csv_files(base_dir: str) -> List[Dict[str, Any]]:
    """
    Get all CSV files in the base directory with metadata.

    Args:
        base_dir: Directory path to search for CSV files

    Returns:
        List of dictionaries containing file metadata:
        - filename: Name of the CSV file
        - filepath: Full path to the file
        - row_count: Number of data rows (excluding header)
        - created_date: File creation timestamp
        - size_bytes: File size in bytes
    """
    csv_files = []

    try:
        for filename in os.listdir(base_dir):
            if not filename.endswith('.csv'):
                continue

            filepath = os.path.join(base_dir, filename)

            # Skip if not a file
            if not os.path.isfile(filepath):
                continue

            metadata = get_csv_metadata(filepath)
            metadata['filename'] = filename
            metadata['filepath'] = filepath

            csv_files.append(metadata)
    except (OSError, PermissionError) as e:
        print(f"Error reading directory {base_dir}: {e}")
        return []

    # Sort by creation date, newest first
    return sorted(csv_files, key=lambda x: x['created_date'], reverse=True)


def get_csv_metadata(filepath: str) -> Dict[str, Any]:
    """
    Get metadata for a single CSV file.

    Args:
        filepath: Full path to CSV file

    Returns:
        Dictionary with metadata:
        - row_count: Number of data rows
        - created_date: File creation timestamp
        - size_bytes: File size in bytes
    """
    try:
        stat_info = os.stat(filepath)
        row_count = count_csv_rows(filepath)

        return {
            'row_count': row_count,
            'created_date': datetime.fromtimestamp(stat_info.st_ctime),
            'size_bytes': stat_info.st_size
        }
    except (OSError, PermissionError) as e:
        print(f"Error reading file metadata {filepath}: {e}")
        return {
            'row_count': 0,
            'created_date': datetime.now(),
            'size_bytes': 0
        }


def count_csv_rows(filepath: str) -> int:
    """
    Count the number of data rows in a CSV file (excluding header).

    Args:
        filepath: Full path to CSV file

    Returns:
        Number of data rows
    """
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.reader(f)
            next(reader, None)  # Skip header
            return sum(1 for row in reader if row)  # Count non-empty rows
    except Exception as e:
        print(f"Error counting rows in {filepath}: {e}")
        return 0


def parse_csv_file(filepath: str) -> List[Dict[str, str]]:
    """
    Parse entire CSV file into list of row dictionaries.

    Args:
        filepath: Full path to CSV file

    Returns:
        List of dictionaries, one per row (excluding header)
    """
    rows = []

    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row:  # Skip empty rows
                    rows.append(row)
    except Exception as e:
        print(f"Error parsing CSV file {filepath}: {e}")
        return []

    return rows


def get_csv_row(filepath: str, row_number: int) -> Optional[Dict[str, str]]:
    """
    Get a specific row from CSV file by index.

    Args:
        filepath: Full path to CSV file
        row_number: 0-indexed row number (excluding header)

    Returns:
        Dictionary of column:value pairs, or None if row doesn't exist
    """
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.DictReader(f)

            for i, row in enumerate(reader):
                if i == row_number and row:
                    return row

            # Row number out of range
            return None

    except Exception as e:
        print(f"Error reading row {row_number} from {filepath}: {e}")
        return None


def extract_citations(citation_string: Optional[str]) -> List[str]:
    """
    Extract URLs from pipe-separated citation string.

    Args:
        citation_string: Pipe-separated URLs (e.g., "url1|url2|url3")

    Returns:
        List of URL strings, empty list if None or empty string
    """
    if not citation_string or citation_string.strip() == '':
        return []

    # Split by pipe and filter out empty strings
    urls = [url.strip() for url in citation_string.split('|') if url.strip()]

    return urls


def extract_domain(url: str) -> str:
    """
    Extract domain name from URL.

    Args:
        url: Full URL string

    Returns:
        Domain name (e.g., 'reddit.com'), or original URL if parsing fails
    """
    try:
        parsed = urlparse(url)
        domain = parsed.netloc

        # Remove 'www.' prefix if present
        if domain.startswith('www.'):
            domain = domain[4:]

        return domain if domain else url
    except Exception:
        return url


def sanitize_filename(filename: str) -> Optional[str]:
    """
    Sanitize and validate filename to prevent directory traversal.

    Args:
        filename: User-provided filename

    Returns:
        Sanitized filename, or None if invalid
    """
    # Remove any directory components
    filename = os.path.basename(filename)

    # Check for suspicious patterns
    if '..' in filename or '/' in filename or '\\' in filename:
        return None

    # Must end with .csv
    if not filename.endswith('.csv'):
        return None

    # Must not be empty
    if not filename or filename == '.csv':
        return None

    return filename


def validate_row_number(row_num: int, total_rows: int) -> bool:
    """
    Validate that row number is within valid range.

    Args:
        row_num: 0-indexed row number
        total_rows: Total number of rows in CSV

    Returns:
        True if valid, False otherwise
    """
    return 0 <= row_num < total_rows


def format_timestamp(timestamp_str: Optional[str]) -> str:
    """
    Format timestamp string for display.

    Args:
        timestamp_str: Timestamp string from CSV

    Returns:
        Formatted timestamp string, or 'N/A' if invalid
    """
    if not timestamp_str:
        return 'N/A'

    try:
        # Try to parse common timestamp formats
        for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%dT%H:%M:%S']:
            try:
                dt = datetime.strptime(timestamp_str.strip(), fmt)
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            except ValueError:
                continue

        # If no format matches, return as-is
        return timestamp_str
    except Exception:
        return timestamp_str


def get_response_preview(response: Optional[str], max_length: int = 100) -> str:
    """
    Get preview of response text for display in lists.

    Args:
        response: Full response text
        max_length: Maximum length of preview

    Returns:
        Truncated response with ellipsis if needed
    """
    if not response:
        return 'N/A'

    response = response.strip()

    if len(response) <= max_length:
        return response

    return response[:max_length] + '...'


def extract_provider_data(row: Dict[str, str], provider: str) -> Dict[str, Any]:
    """
    Extract all data for a specific provider from a CSV row.

    Args:
        row: CSV row dictionary
        provider: Provider name ('openai' or 'gemini')

    Returns:
        Dictionary with provider-specific data:
        - response: Response text
        - citation_urls: List of citation URLs
        - citation_titles: List of citation titles
        - success: Success status (if available)
        - error: Error message (if available)
    """
    provider_lower = provider.lower()

    response = row.get(f'{provider_lower}_response', '')
    citation_urls_str = row.get(f'{provider_lower}_citation_urls', '')
    citation_titles_str = row.get(f'{provider_lower}_citation_titles', '')
    success = row.get(f'{provider_lower}_success', '')
    error = row.get(f'{provider_lower}_error', '')

    citation_urls = extract_citations(citation_urls_str)
    citation_titles = extract_citations(citation_titles_str)

    # Combine URLs and titles into citation objects
    citations = []
    for i, url in enumerate(citation_urls):
        title = citation_titles[i] if i < len(citation_titles) else None
        domain = extract_domain(url)
        citations.append({
            'url': url,
            'title': title,
            'domain': domain
        })

    return {
        'response': response,
        'citations': citations,
        'success': success.lower() == 'true' if success else None,
        'error': error if error else None
    }
