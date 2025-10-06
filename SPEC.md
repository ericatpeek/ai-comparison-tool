# Technical Specification - AI API Comparison Tool

## Overview

The AI API Comparison Tool is a production-ready Python application designed to compare and analyze responses from multiple AI providers, specifically OpenAI and Google Gemini, with integrated web search capabilities.

### Purpose
- Side-by-side comparison of AI model responses
- Automatic citation extraction and validation
- Batch processing for research and analysis
- Interactive conversation simulation

### Target Users
- AI researchers and analysts
- Developers evaluating AI provider performance
- Content creators comparing AI-generated content
- Data scientists conducting comparative studies

---

## Architecture

### High-Level Design

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface                           │
│  (CLI - argparse-based command-line interface)              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Core Processing                           │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ Batch Dual       │  │ Batch Desktop    │                │
│  │ Provider         │  │ Conversation     │                │
│  │ (OpenAI+Gemini)  │  │ (OpenAI Only)    │                │
│  └──────────────────┘  └──────────────────┘                │
│  ┌──────────────────────────────────────────┐              │
│  │ Simulate Desktop Conversation            │              │
│  │ (Interactive ChatGPT-like sessions)      │              │
│  └──────────────────────────────────────────┘              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Utility Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ API Clients  │  │  Citation    │  │  File Utils  │     │
│  │              │  │  Extraction  │  │              │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│               External API Integrations                      │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │ OpenAI Responses │         │ Google Gemini    │         │
│  │ API + Web Search │         │ + Grounding API  │         │
│  └──────────────────┘         └──────────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Output Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  CSV Files   │  │  JSON Logs   │  │   Console    │     │
│  │              │  │              │  │   Output     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### Module Structure

```
ai-comparison-tool/
├── core/                          # Main processing scripts
│   ├── __init__.py
│   ├── batch_dual_provider_websearch.py    # Dual provider comparison
│   ├── batch_desktop_conversation.py       # OpenAI batch processing
│   └── simulate_desktop_conversation.py    # Interactive sessions
├── utils/                         # Shared utilities
│   ├── __init__.py
│   ├── api_clients.py            # API wrapper functions
│   ├── citation_utils.py         # Citation extraction logic
│   ├── file_utils.py             # File I/O and configuration
│   └── check_openai_models.py    # Model availability checker
└── examples/                      # Usage examples and case studies
    ├── sample_queries.txt
    ├── sample_queries.json
    └── atlanta_apartments/        # Domain-specific analysis example
```

---

## API Integration

### OpenAI Responses API

**Endpoint**: `client.responses.create()`

**Features**:
- Built-in web search tool (similar to ChatGPT desktop)
- Server-side conversation state management
- Automatic citation with URL and title extraction
- Real-time internet access

**Request Structure**:
```python
{
    "model": "gpt-4o",
    "tools": [{"type": "web_search"}],
    "input": "user query",
    "state_id": "optional-conversation-id"  # For multi-turn
}
```

**Response Structure**:
```python
{
    "output_text": "AI-generated response",
    "annotations": [
        {
            "type": "url_citation",
            "url": "https://example.com/article",
            "title": "Article Title",
            "location": {"start": 10, "end": 50}
        }
    ]
}
```

**Supported Models**:
- `gpt-4o` (default)
- `gpt-5`, `gpt-5-mini`, `gpt-5-nano`
- `gpt-4.1`, `gpt-4.1-mini`
- Reasoning models: `o3`, `o3-mini`, `o4-mini`

### Google Gemini Grounding API

**Endpoint**: `client.models.generate_content()`

**Features**:
- Google Search grounding for current information
- Dynamic retrieval for factual queries
- Built-in source attribution
- Grounding metadata with chunk-level citations

**Request Structure**:
```python
{
    "model": "gemini-2.5-flash",
    "contents": "user query",
    "config": {
        "tools": [
            {"google_search": {}}
        ]
    }
}
```

**Response Structure**:
```python
{
    "text": "AI-generated response",
    "candidates": [
        {
            "grounding_metadata": {
                "grounding_chunks": [
                    {
                        "web": {
                            "uri": "https://example.com",
                            "title": "Source Title"
                        }
                    }
                ]
            }
        }
    ]
}
```

**Supported Models**:
- `gemini-2.5-flash` (default)
- `gemini-1.5-pro-latest`
- `gemini-pro`

---

## Data Flow

### Batch Processing Flow

```
1. User Input
   ├── Query File (text or JSON)
   ├── Configuration (API keys, models)
   └── Output preferences (CSV path, delay)
         │
         ▼
2. Configuration Loading
   ├── Load API keys (file or env vars)
   ├── Load queries from file
   └── Validate configuration
         │
         ▼
3. API Calls (for each query)
   ├── Call OpenAI Responses API
   │   ├── Send request with web_search tool
   │   ├── Extract response text
   │   └── Extract citations from annotations
   │
   ├── Call Gemini Grounding API
   │   ├── Send request with Google Search
   │   ├── Extract response text
   │   └── Extract citations from grounding_metadata
   │
   └── Rate limiting delay
         │
         ▼
4. Citation Processing
   ├── Extract URLs from citations
   ├── Extract titles from citations
   ├── Normalize and deduplicate
   └── Format for CSV storage
         │
         ▼
5. CSV Output
   ├── Create/append to CSV file
   ├── Write row with all data
   └── Flush to disk
         │
         ▼
6. Statistics Generation
   ├── Count successful/failed requests
   ├── Count queries with citations
   ├── Calculate averages
   └── Display summary
```

### Interactive Session Flow

```
1. Session Initialization
   ├── Load API key
   ├── Generate session ID
   └── Initialize conversation history
         │
         ▼
2. Interactive Loop
   ├── User input prompt
   │
   ├── Send to OpenAI Responses API
   │   ├── Include state_id for continuity
   │   └── Enable web_search tool
   │
   ├── Display response
   │   ├── Show response text
   │   └── Show numbered citations
   │
   ├── Save to conversation history
   │
   └── Repeat until quit/exit
         │
         ▼
3. Session Saving (optional)
   ├── Convert history to JSON
   ├── Include metadata (model, timestamps)
   └── Write to file
```

---

## Configuration

### API Key Management

**Priority Order**:
1. Configuration file (`api_keys.json`)
2. Environment variables (`OPENAI_API_KEY`, `GEMINI_API_KEY`)
3. Command-line arguments (`--config path/to/keys.json`)

**Configuration File Format** (`api_keys.json`):
```json
{
    "openai": "sk-proj-your-openai-key-here",
    "gemini": "your-gemini-api-key-here"
}
```

**Environment Variables** (`.env`):
```bash
OPENAI_API_KEY=sk-proj-your-key-here
GEMINI_API_KEY=your-gemini-key-here
```

### Query File Formats

**Text Format** (one query per line):
```
What is machine learning?
Explain quantum computing
Best apartments in Atlanta
```

**JSON Array Format**:
```json
[
    "What is machine learning?",
    "Explain quantum computing",
    "Best apartments in Atlanta"
]
```

**JSON Object Format**:
```json
{
    "queries": [
        "What is machine learning?",
        "Explain quantum computing",
        "Best apartments in Atlanta"
    ]
}
```

---

## Output Format

### CSV Structure

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `timestamp` | ISO 8601 | Query timestamp | `2024-10-06 14:30:45` |
| `query_number` | Integer | Sequential number | `1`, `2`, `3`... |
| `prompt` | String | Original query | `"What is AI?"` |
| `openai_response` | String | OpenAI response text | `"Artificial intelligence..."` |
| `openai_num_citations` | Integer | Citation count | `5` |
| `openai_citation_urls` | String | Pipe-separated URLs | `"url1\|url2\|url3"` |
| `openai_citation_titles` | String | Pipe-separated titles | `"Title 1\|Title 2"` |
| `openai_success` | Boolean | Success flag | `True` / `False` |
| `openai_error` | String | Error message (if failed) | `"API timeout"` |
| `gemini_response` | String | Gemini response text | `"AI refers to..."` |
| `gemini_num_citations` | Integer | Citation count | `3` |
| `gemini_citation_urls` | String | Pipe-separated URLs | `"url1\|url2"` |
| `gemini_citation_titles` | String | Pipe-separated titles | `"Source 1\|Source 2"` |
| `gemini_success` | Boolean | Success flag | `True` / `False` |
| `gemini_error` | String | Error message (if failed) | `"Invalid API key"` |
| `model_openai` | String | Model used | `"gpt-4o"` |
| `model_gemini` | String | Model used | `"gemini-2.5-flash"` |

### Citation Format

**Storage**: Pipe-separated values in CSV
**Example**: `https://example.com|https://another.com|https://third.com`

**Parsing**:
```python
urls = row['openai_citation_urls'].split('|')
titles = row['openai_citation_titles'].split('|')
citations = list(zip(urls, titles))
```

### JSON Conversation Format

**Interactive session saves**:
```json
{
    "model": "gpt-4o",
    "saved_at": "2024-10-06T14:30:45.123456",
    "conversation": [
        {
            "message": "What is AI?",
            "response": "Artificial intelligence...",
            "citations": [
                {
                    "url": "https://example.com",
                    "title": "Introduction to AI",
                    "location": {"start": 10, "end": 50}
                }
            ],
            "state_id": "session_20241006_143045",
            "model": "gpt-4o",
            "timestamp": "2024-10-06T14:30:45.123456",
            "success": true,
            "error": null
        }
    ]
}
```

---

## Performance Characteristics

### Rate Limiting

**Default Delays**:
- Batch processing: 1.0 second between API calls
- Dual provider: Separate delays per provider (configurable)
- No delays for single queries

**Configuration**:
```bash
# Single delay for both providers
--delay 2.0

# Separate delays per provider
--openai-delay 1.0 --gemini-delay 1.5
```

### Resource Usage

**Memory**:
- Streaming CSV writes (minimal memory footprint)
- No in-memory query accumulation
- Conversation history stored incrementally

**Network**:
- Standard HTTPS requests to API endpoints
- Retry logic for transient failures (handled by client libraries)
- Timeout handling (configurable)

### Error Handling

**Strategy**: Graceful degradation
- Individual API failures don't stop processing
- Each provider processed independently
- Detailed error logging in CSV output

**Error Categories**:
1. **API Errors**: Invalid keys, rate limits, model unavailable
2. **Network Errors**: Timeouts, connection failures
3. **File Errors**: Invalid query files, CSV write failures
4. **Configuration Errors**: Missing API keys, invalid models

---

## Security Considerations

### API Key Security

**Best Practices**:
- Never commit `api_keys.json` to version control (`.gitignore` enforced)
- Use environment variables in production
- Rotate keys regularly
- Use restricted API keys with minimal scopes

**Template**: Use `.env.example` as starting point

### Input Validation

**Query Validation**:
- UTF-8 encoding enforced
- Maximum query length (handled by API limits)
- JSON validation with error handling

**File Path Validation**:
- Existence checks before processing
- Absolute path resolution
- Write permission verification

### Output Security

**CSV Injection Prevention**:
- Proper escaping of special characters
- CSV writer handles quoting automatically

**Data Privacy**:
- User responsible for sensitive data in queries
- No data transmitted beyond chosen API providers
- Local CSV storage (no cloud uploads)

---

## Extension Points

### Adding New API Providers

**Required Steps**:

1. **Create API client function** in `utils/api_clients.py`:
```python
def call_newapi_api(
    prompt: str,
    api_key: str,
    model: str = "default",
    verbose: bool = False
) -> Dict[str, Any]:
    return {
        'content': response_text,
        'citations': [],
        'citation_urls': [],
        'citation_titles': [],
        'success': True,
        'error': None
    }
```

2. **Add citation extraction** in `utils/citation_utils.py`
3. **Update batch scripts** to call new provider
4. **Update CSV fieldnames** to include new columns
5. **Update documentation** and tests

### Adding New Features

**Citation Deduplication**:
- Implement URL normalization
- Cross-provider citation matching
- Duplicate detection and removal

**Advanced Analytics**:
- Response similarity scoring
- Citation quality metrics
- Provider performance comparison

**Export Formats**:
- JSON output
- Excel/XLSX export
- Markdown report generation

---

## Testing Strategy

### Unit Tests (Planned)

**Coverage Goals**: 80%+

**Test Files**:
- `tests/test_api_clients.py` - API wrapper functions
- `tests/test_citation_utils.py` - Citation extraction
- `tests/test_file_utils.py` - File loading and configuration

**Mocking**:
- Mock external API calls
- Use fixtures for consistent test data
- Test error handling paths

### Integration Tests (Planned)

**Scenarios**:
- End-to-end batch processing
- Multi-turn conversation simulation
- CSV output validation

### Manual Testing

**Test Cases**:
1. Single query with both providers
2. Batch processing with rate limiting
3. Interactive session with conversation history
4. Error recovery (invalid API key, network failure)
5. Various query file formats

---

## Dependencies

### Production Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `openai` | >=1.0.0 | OpenAI API client |
| `google-genai` | >=1.0.0 | Google Gemini API client |
| `requests` | >=2.31.0 | HTTP library for general use |

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | >=8.0.0 | Testing framework |
| `pytest-cov` | >=4.1.0 | Coverage reporting |
| `ruff` | >=0.1.0 | Fast Python linter |
| `black` | >=24.0.0 | Code formatter |
| `mypy` | >=1.8.0 | Static type checker |

---

## Versioning and Releases

**Current Version**: 0.1.0 (Beta)

**Versioning Scheme**: Semantic Versioning (SemVer)
- MAJOR: Breaking API changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes

**Release Process**:
1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md` (when created)
3. Tag release in git
4. Push to repository

---

## Future Enhancements

### Planned Features
- [ ] Add Anthropic Claude API support
- [ ] Response caching for repeated queries
- [ ] Parallel API calls for faster batch processing
- [ ] Web UI for interactive comparison
- [ ] Advanced analytics dashboard
- [ ] Export to multiple formats (JSON, Excel, Markdown)
- [ ] Citation validation and link checking
- [ ] Cost tracking and budgeting
- [ ] Streaming responses for real-time updates

### Under Consideration
- [ ] Database backend (SQLite/PostgreSQL)
- [ ] Distributed processing for large batches
- [ ] Plugin system for custom providers
- [ ] Webhook integration
- [ ] Cloud deployment options

---

## Contributing

See `CLAUDE.md` for development guidelines and coding standards.

## License

MIT License (see LICENSE file)

---

**Document Version**: 1.0
**Last Updated**: October 6, 2024
**Maintained By**: AI Comparison Tool Contributors
