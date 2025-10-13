# AI API Comparison Tool

Professional-grade Python tool for comparing AI API responses from OpenAI and Google Gemini with built-in web search and batch processing capabilities.

## Key Features

- **Dual-Provider Comparison**: OpenAI GPT and Google Gemini side-by-side
- **Web Search Integration**: OpenAI Responses API with web search + Gemini grounding
- **Batch Processing**: Process multiple queries efficiently with rate limiting
- **Interactive Conversations**: Desktop-like ChatGPT experience with multi-turn state
- **Citation Extraction**: Automatic source detection and URL validation
- **CSV Output**: Structured results for analysis and reporting
- **Analytics & Reporting**: Generate comprehensive analysis reports from CSV results with entity extraction

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Keys
```bash
cp api_keys.json.template api_keys.json
# Edit api_keys.json with your OpenAI and Gemini API keys
```

Example `api_keys.json`:
```json
{
    "openai": "sk-proj-your-openai-key-here",
    "gemini": "your-gemini-api-key-here"
}
```

### 3. Run Your First Comparison
```bash
python -m core.batch_dual_provider_websearch --queries-file examples/sample_queries.txt
```

## Project Structure

```
ai-comparison-tool/
├── core/                   # Main comparison scripts
│   ├── batch_dual_provider_websearch.py
│   ├── batch_desktop_conversation.py
│   └── simulate_desktop_conversation.py
├── utils/                  # Shared utilities
│   ├── api_clients.py      # OpenAI & Gemini API clients
│   ├── citation_utils.py   # Citation extraction
│   ├── file_utils.py       # Config & query loading
│   ├── generate_report.py  # CSV analysis & report generation
│   └── check_openai_models.py
├── examples/               # Sample queries and case studies
│   ├── sample_queries.json
│   ├── sample_queries.txt
│   └── atlanta_apartments/ # Domain-specific analysis example
├── tests/                  # Test suite
├── api_keys.json          # Your API keys (gitignored)
├── requirements.txt       # Package dependencies
└── README.md             # This file
```

## Core Scripts

| Script | Purpose | Key Features | Example Usage |
|--------|---------|--------------|---------------|
| `batch_dual_provider_websearch.py` | Compare OpenAI + Gemini with web search | Dual-provider, citations, batch processing | `python -m core.batch_dual_provider_websearch --queries-file queries.txt` |
| `batch_desktop_conversation.py` | OpenAI Responses API batch processing | Web search, server-side state, CSV output | `python -m core.batch_desktop_conversation --queries-file queries.json` |
| `simulate_desktop_conversation.py` | Interactive ChatGPT-like conversations | Multi-turn, conversation saving, web search | `python -m core.simulate_desktop_conversation --interactive` |

## Usage Examples

### Batch Comparison (OpenAI + Gemini)
```bash
# Process queries from text file
python -m core.batch_dual_provider_websearch --queries-file examples/sample_queries.txt

# Process from JSON file with custom output
python -m core.batch_dual_provider_websearch \
  --queries-file examples/sample_queries.json \
  --output my_results.csv

# Specify models explicitly
python -m core.batch_dual_provider_websearch \
  --queries-file queries.txt \
  --openai-model gpt-5 \
  --gemini-model gemini-1.5-pro-latest
```

### Interactive Desktop Conversation
```bash
# Start interactive session
python -m core.simulate_desktop_conversation --interactive

# Use specific model
python -m core.simulate_desktop_conversation --interactive --model gpt-5

# Continue previous conversation
python -m core.simulate_desktop_conversation \
  --interactive \
  --conversation-id session_123

# Save conversation for later
python -m core.simulate_desktop_conversation \
  --interactive \
  --save-as important_research
```

### Batch Desktop Conversations
```bash
# Process multiple queries with OpenAI Responses API
python -m core.batch_desktop_conversation --queries-file examples/sample_queries.json

# Use different model
python -m core.batch_desktop_conversation \
  --queries-file queries.json \
  --model gpt-4o
```

## Analysis & Reporting

After running batch comparisons, generate detailed analysis reports from your CSV results.

### Generate Reports

```bash
# Generate markdown report
python -m utils.generate_report --csv dual_provider_results.csv --output markdown

# Generate JSON report for programmatic analysis
python -m utils.generate_report --csv dual_provider_results.csv --output json

# Display console report (always shown by default)
python -m utils.generate_report --csv dual_provider_results.csv
```

### Report Contents

The report generator extracts and analyzes:

**Apartment Communities** (for domain-specific queries):
- List all mentioned apartment/community names
- Count mentions across all queries
- Show which queries mentioned each community
- Rank by frequency

**Source Citations**:
- Extract all URLs from provider responses
- Count citation frequency per domain
- List specific URLs from each source
- Identify most/least cited sources

**Summary Statistics**:
- Total queries processed
- Citation coverage (% of queries with sources)
- Provider success/failure rates
- Unique domains and URLs
- Average citations per query

### Output Files

- `analysis_report.md` - Markdown formatted report
- `analysis_report.json` - JSON data for external tools
- Console output - Formatted text display

### Example Report Output

```
APARTMENT COMMUNITIES MENTIONED
================================
1. Bolton Park (mentioned 5 times)
   - Query 1: "Best apartment communities in Atlanta"
   - Query 15: "Affordable communities near downtown"
   ...

TOP CITED SOURCES
==================
1. apartmentguide.com (35 citations)
   - https://www.apartmentguide.com/blog/most-popular-apartments-in-atlanta/
   - https://www.apartmentguide.com/blog/best-neighborhoods-in-atlanta/
   ...

SUMMARY STATISTICS
===================
Total queries: 40
Queries with citations: 38 (95%)
Total unique URLs: 127
Total unique domains: 8
Total apartment communities: 45
Average citations per query: 8.2
```

## Configuration

### API Keys
The tool supports multiple configuration methods (priority order):

1. **Configuration file** (recommended): `api_keys.json`
2. **Environment variables**: `OPENAI_API_KEY`, `GEMINI_API_KEY`
3. **Command-line arguments**: `--config path/to/keys.json`

### Supported Models

**OpenAI (via Responses API)**
- `gpt-4o` (default)
- `gpt-5`, `gpt-5-mini`, `gpt-5-nano`
- `gpt-4.1`, `gpt-4.1-mini`
- Reasoning models: `o3`, `o3-mini`, `o4-mini`

**Google Gemini**
- `gemini-1.5-pro-latest` (default)
- `gemini-pro`
- `gemini-1.5-flash`

## Output Format

CSV files include these columns:

| Column | Description |
|--------|-------------|
| `timestamp` | ISO format timestamp |
| `query_number` | Sequential query number (batch only) |
| `prompt` | Original query text |
| `openai_response` | OpenAI API response |
| `openai_citations` | Extracted URLs (pipe-separated) |
| `gemini_response` | Gemini API response |
| `gemini_citations` | Extracted URLs (pipe-separated) |
| `success` | Success/failure indicator |

## Web Search Capabilities

### OpenAI Responses API
- Built-in `web_search` tool (same as ChatGPT desktop)
- Server-side conversation state management
- Automatic citation extraction
- Real-time internet access

### Gemini Grounding
- Google Search grounding for current information
- Dynamic retrieval for factual queries
- Built-in source attribution

## Advanced Usage

### Custom Delay Between Queries
```bash
python -m core.batch_dual_provider_websearch \
  --queries-file large_batch.txt \
  --delay 2.0
```

### Quiet Mode
```bash
python -m core.batch_dual_provider_websearch \
  --queries-file queries.txt \
  --quiet
```

### Interactive Mode Commands
When using `simulate_desktop_conversation.py --interactive`:

- Type your message and press Enter
- `history` - View conversation summary
- `save` - Save conversation to JSON
- `quit` or `exit` - End session

## Examples and Case Studies

See `examples/README.md` for:
- Sample query formats (JSON and text)
- Domain-specific analysis examples
- Atlanta apartments case study

## Documentation

- `README.md` (this file) - Quick start and usage
- `CLAUDE.md` - Comprehensive developer documentation
- `examples/README.md` - Sample queries and case studies

## Development

### Running Tests
```bash
python -m pytest tests/
```

### Project Dependencies
```bash
pip install -r requirements.txt
```

**Required packages:**
- `openai>=1.0.0` - OpenAI API client
- `google-generativeai>=0.3.0` - Gemini API client
- `requests>=2.31.0` - HTTP library

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ImportError: No module named 'openai'` | Run `pip install openai>=1.0.0` |
| `Gemini API Error: not installed` | Run `pip install google-generativeai>=0.3.0` |
| API key not found | Check `api_keys.json` or environment variables |
| Permission denied writing CSV | Ensure write permissions in output directory |

## License

This project is provided as-is for comparison and research purposes.

## Architecture Notes

- **Shared utilities**: Common functionality in `utils/` prevents code duplication
- **Modular design**: Core scripts are independent and can be used separately
- **Error resilience**: Individual API failures don't stop processing
- **Rate limiting**: Configurable delays respect API rate limits
