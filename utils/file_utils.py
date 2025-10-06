"""File and configuration utilities for AI API comparison tool."""

import os
import json
from typing import Dict, List


def load_api_keys(config_file: str = 'api_keys.json') -> Dict[str, str]:
    """
    Load API keys from config file with environment variable fallback.

    Supports both file-based configuration and environment variables.
    File takes precedence, with environment variables as fallback.

    Args:
        config_file: Path to JSON config file (default: 'api_keys.json')

    Returns:
        Dictionary with API keys for different providers.
        Keys: 'openai', 'gemini', etc.

    Example:
        >>> api_keys = load_api_keys('api_keys.json')
        >>> openai_key = api_keys.get('openai')
    """
    api_keys = {}

    # Try loading from config file
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                api_keys = json.load(f)
        except Exception as e:
            print(f"Warning: Error reading config file: {e}")

    # Environment variable fallbacks
    api_keys['openai'] = api_keys.get('openai') or os.environ.get('OPENAI_API_KEY')
    api_keys['gemini'] = api_keys.get('gemini') or os.environ.get('GEMINI_API_KEY')

    return api_keys


def load_queries_from_file(file_path: str) -> List[str]:
    """
    Load queries from text or JSON file.

    Handles multiple file formats:
    - JSON array: ["query1", "query2", ...]
    - JSON object: {"queries": ["query1", "query2", ...]}
    - Text file: one query per line
    - Quotes around queries (automatically stripped)
    - Empty lines and whitespace (ignored)
    - Trailing commas (removed)

    Args:
        file_path: Path to queries file

    Returns:
        List of query strings (empty list if file cannot be loaded)

    Example:
        >>> queries = load_queries_from_file('sample_queries.txt')
        >>> for query in queries:
        ...     print(query)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Try JSON first
        try:
            data = json.loads(content)
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and 'queries' in data:
                return data['queries']
        except json.JSONDecodeError:
            pass

        # Parse as text file (one query per line)
        queries = []
        for line in content.strip().split('\n'):
            line = line.strip()
            if not line:
                continue

            # Remove surrounding quotes if present
            if (line.startswith('"') and line.endswith('"')) or \
               (line.startswith("'") and line.endswith("'")):
                line = line[1:-1]

            # Remove trailing commas
            line = line.rstrip(',').strip()

            if line:
                queries.append(line)

        return queries

    except Exception as e:
        print(f"Error loading queries from {file_path}: {e}")
        return []
