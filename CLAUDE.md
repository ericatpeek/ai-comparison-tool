# CLAUDE.md - AI API Comparison Tool

This file provides comprehensive guidance for developers working with the AI API Comparison Tool codebase. This is a production-ready Python tool for comparing responses from multiple AI APIs with support for source extraction, batch processing, and flexible configuration.

## 🚨 STRICT AGENT ENFORCEMENT RULES

**CRITICAL: Claude MUST follow these agent delegation rules at all times:**

### Mandatory Agent Delegation
- **ALL coding tasks** → Delegate to `programmer` agent (NO exceptions)
- **ALL documentation** → Delegate to `technical-documentation-writer` agent
- **ALL code reviews** → Delegate to `code-reviewer` agent before any commits
- **ALL security concerns** → Delegate to `security-auditor` agent
- **ALL infrastructure/deployment** → Delegate to `infrastructure-specialist` agent

### Main LLM Role (This Claude Instance)
- **Orchestration ONLY**: Coordinate between agents
- **NO direct coding**: Never write Python/code directly
- **NO direct file creation**: Always delegate to appropriate agent
- **Task detection**: Identify which agent is needed and delegate immediately

### Enforcement Mechanism
- **User reminder**: If Claude writes code directly, user should remind: "Use the programmer agent"
- **Self-check**: Before writing any code, Claude must ask: "Should this be delegated to programmer agent?"
- **Violation protocol**: If caught violating, immediately delegate the work to the correct agent for review/refactoring

### Agent Usage Examples
```
❌ BAD: Claude writes code directly
✅ GOOD: Task(subagent_type="programmer", prompt="Create a new Python script that...")

❌ BAD: Claude updates documentation inline
✅ GOOD: Task(subagent_type="technical-documentation-writer", prompt="Update CLAUDE.md with...")

❌ BAD: Claude reviews code logic in response
✅ GOOD: Task(subagent_type="code-reviewer", prompt="Review the following code...")
```

---

## Project Overview

The AI API Comparison Tool is a sophisticated Python application that enables side-by-side comparison of AI responses from OpenAI and Google Gemini. It supports batch processing, web search integration, automatic citation extraction, and outputs structured CSV results for analysis. The tool is designed for researchers, developers, and analysts who need to compare AI model performance with web-grounded responses.

### Key Capabilities
- **Dual-Provider Comparison**: OpenAI GPT and Google Gemini with web search
- **Web Search Integration**: OpenAI Responses API + Gemini grounding for current information
- **Interactive Conversations**: Desktop-like ChatGPT experience with multi-turn state
- **Citation Extraction**: Automatic URL and reference extraction from both providers
- **Error Resilience**: Graceful handling of API failures with detailed error reporting
- **Model Selection**: Configurable model choices for each provider
- **Rate Limiting**: Built-in delays and throttling to respect API limits

## Complete Setup Guide

### Prerequisites
- Python 3.8 or higher
- Internet connection for API calls
- API keys for desired providers

### Step-by-Step Installation

1. **Clone and Navigate to Project**
   ```bash
   cd /path/to/ai-comparison-tool
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   Or install individually:
   ```bash
   pip install openai>=1.0.0 anthropic>=0.18.0 google-generativeai>=0.3.0 requests>=2.31.0
   ```

3. **Configure API Keys**

   **Option A: Configuration File (Recommended)**
   ```bash
   cp api_keys.json.template api_keys.json
   ```

   Edit `api_keys.json`:
   ```json
   {
       "openai": "sk-proj-your-openai-key-here",
       "perplexity": "pplx-your-perplexity-key",
       "gemini": "your-gemini-api-key",
       "anthropic": "sk-ant-your-anthropic-key"
   }
   ```

   **Option B: Environment Variables**
   ```bash
   export OPENAI_API_KEY="sk-proj-your-key-here"
   export PERPLEXITY_API_KEY="pplx-your-key"
   export GEMINI_API_KEY="your-gemini-key"
   export ANTHROPIC_API_KEY="sk-ant-your-key"
   ```

4. **Verify Installation**
   ```bash
   python -m pytest tests/
   python -m core.batch_dual_provider_websearch --queries-file examples/sample_queries.txt
   ```

### Troubleshooting Setup Issues

| Issue | Solution |
|-------|----------|
| `ImportError: No module named 'openai'` | Run `pip install openai>=1.0.0` |
| `Gemini API Error: not installed` | Run `pip install google-generativeai>=0.3.0` |
| `Anthropic API Error: not installed` | Run `pip install anthropic>=0.18.0` |
| API key not found | Check configuration file and environment variables |
| Permission denied writing CSV | Ensure write permissions in output directory |

## Project Architecture

### Directory Structure
```
ai-comparison-tool/
├── core/                        # Main comparison scripts
│   ├── __init__.py
│   ├── batch_dual_provider_websearch.py   # OpenAI + Gemini with web search
│   ├── batch_desktop_conversation.py      # OpenAI Responses API batch
│   └── simulate_desktop_conversation.py   # Interactive ChatGPT simulator
├── utils/                       # Shared utilities
│   ├── __init__.py
│   ├── api_clients.py          # OpenAI & Gemini API clients
│   ├── citation_utils.py       # Citation extraction logic
│   ├── file_utils.py           # Config & query file loading
│   └── check_openai_models.py  # Model availability checker
├── examples/                    # Sample queries and case studies
│   ├── sample_queries.json     # Example JSON format queries
│   ├── sample_queries.txt      # Example text format queries
│   ├── atlanta_apartments/     # Domain-specific analysis example
│   └── README.md               # Examples documentation
├── tests/                       # Test suite
├── requirements.txt             # Package dependencies
├── api_keys.json.template       # API key template
├── api_keys.json               # Your API keys (gitignored)
├── CLAUDE.md                   # This documentation
└── README.md                   # User-facing documentation
```

### Script Responsibilities

| Script | Primary Use Case | APIs Supported | Key Features |
|--------|------------------|----------------|--------------|
| `core/batch_dual_provider_websearch.py` | Batch comparison with web search | OpenAI Responses API, Gemini | Dual-provider, citations, web grounding |
| `core/batch_desktop_conversation.py` | Batch OpenAI Responses API | OpenAI Responses API | Web search, server-side state, CSV output |
| `core/simulate_desktop_conversation.py` | Interactive conversations | OpenAI Responses API | ChatGPT-like UX, multi-turn, conversation saving |

### Shared Utilities

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `utils/api_clients.py` | API client implementations | `call_openai_responses_api()`, `call_gemini_grounding_api()` |
| `utils/citation_utils.py` | Citation extraction | `extract_citations_unified()`, `extract_urls_from_text()` |
| `utils/file_utils.py` | Configuration & file loading | `load_api_keys()`, `load_queries_from_file()` |
| `utils/check_openai_models.py` | Model availability checker | `check_available_models()` |

### Core Function Architecture

#### API Integration Pattern
All API functions follow a standardized interface:

```python
def call_[provider]_api(prompt: str, api_key: str, model: str = "default") -> Dict[str, Any]:
    """
    Returns: {
        "content": str | None,    # Response text or None if failed
        "success": bool,          # Whether call succeeded
        "error": str | None,      # Error message if failed
        "sources": List[str]      # Extracted sources (if applicable)
    }
    """
```

#### Data Flow Architecture
```
User Input (prompt/file)
    ↓
Configuration Loading (API keys, models)
    ↓
API Calls (parallel/sequential depending on script)
    ↓
Response Processing & Source Extraction
    ↓
CSV Output & Statistics
```

## API Integration Details

### OpenAI Integration
- **Model**: Configurable (default: gpt-3.5-turbo or gpt-5-mini)
- **Authentication**: Bearer token via API key
- **Rate Limiting**: 1-second delays in batch processing
- **Source Strategy**: Follow-up query for source extraction
- **Error Handling**: Connection timeouts, invalid keys, model errors

Example usage:
```python
from utils.api_clients import call_openai_responses_api
result = call_openai_responses_api(
    prompt="Explain quantum computing",
    api_key="sk-proj-...",
    model="gpt-5",
    enable_web_search=True
)
```


### Google Gemini Integration
- **Model**: Configurable (default: gemini-pro or gemini-1.5-pro-latest)
- **Authentication**: API key configuration
- **SDK**: `google-generativeai` package
- **Source Strategy**: Follow-up content generation for sources
- **Safety**: Built-in content filtering


### Error Handling Patterns

#### Graceful Degradation
```python
# APIs are called individually - failures don't stop other APIs
if api_keys.get('openai'):
    results['openai'] = call_openai_api(prompt, api_keys['openai'])
else:
    print("Skipping OpenAI API (no API key provided)")
```

#### Standardized Error Format
```python
try:
    # API call logic
    return {"content": response, "success": True, "error": None}
except Exception as e:
    return {"content": None, "success": False, "error": str(e)}
```

## Source Extraction System

### URL Extraction Strategy
The tool uses multiple methods to extract and identify sources:

1. **Regex-based URL Detection**
   ```python
   url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+\.[^\s<>"{}|\\^`\[\]]+'
   urls = re.findall(url_pattern, text)
   ```

2. **Domain Pattern Matching**
   ```python
   domain_pattern = r'\b(?:[A-Za-z0-9-]+\.)+(?:com|org|net|edu|gov|io|co|app|ai|dev|info|biz)\b'
   domains = re.findall(domain_pattern, text)
   ```

3. **Follow-up Source Requests**
   - Automatic secondary API calls asking for source lists
   - 0.5-second delay between initial response and source request
   - Deduplication and URL validation

### Source Data Flow
```
Initial API Response
    ↓
Source Content Detection (keywords: "sources", "reference")
    ↓
Follow-up API Call: "Please list all sources used"
    ↓
Text Processing: URL & Domain Extraction
    ↓
Deduplication & Validation
    ↓
CSV Storage (pipe-separated URLs)
```

## Configuration System

### Configuration Hierarchy
1. **Command-line arguments** (highest priority)
2. **Configuration file** (`api_keys.json`)
3. **Environment variables** (fallback)
4. **Default values** (lowest priority)

### API Key Management
```python
# Loading hierarchy implementation
api_keys['openai'] = api_keys.get('openai') or os.environ.get('OPENAI_API_KEY')
```

### Model Configuration
Each script supports different model selection:

| Script | OpenAI Models | Gemini Models |
|--------|---------------|---------------|
| `core/batch_dual_provider_websearch.py` | gpt-4o (default) | gemini-1.5-pro-latest |
| `core/batch_desktop_conversation.py` | gpt-4o (default) | N/A |
| `core/simulate_desktop_conversation.py` | gpt-4o (default) | N/A |

## Development Workflows

### Running Tests
```bash
# Full test suite
python -m pytest tests/ -v

# Run with coverage (if coverage.py installed)
pytest --cov=core --cov=utils tests/
```

### Development Testing
```bash
# Test batch dual provider
python -m core.batch_dual_provider_websearch --queries-file examples/sample_queries.txt

# Test interactive mode
python -m core.simulate_desktop_conversation --interactive --model gpt-5

# Test batch desktop conversation
python -m core.batch_desktop_conversation --queries-file examples/sample_queries.json
```

### Adding New Models
To add support for new models in existing providers:

1. **Update default model in utils/api_clients.py**
   ```python
   def call_openai_responses_api(prompt: str, api_key: str, model: str = "new-model-name", ...):
   ```

2. **Add command-line argument in core scripts**
   ```python
   parser.add_argument('--openai-model', default='new-model-name', help='OpenAI model to use')
   ```

3. **Update documentation and tests**

### Adding New API Providers
To add a completely new API provider:

1. **Create API client function in utils/api_clients.py**
   ```python
   def call_newapi_api(prompt: str, api_key: str) -> Dict[str, Any]:
       """
       Call New API with standardized interface.

       Returns:
           {
               "response": str | None,
               "citations": List[str],
               "success": bool,
               "error": str | None
           }
       """
       try:
           # Implementation
           return {"response": response, "citations": urls, "success": True, "error": None}
       except Exception as e:
           return {"response": None, "citations": [], "success": False, "error": str(e)}
   ```

2. **Update core/batch_dual_provider_websearch.py**
   - Import new client function
   - Add to CSV fieldnames
   - Call in processing loop

3. **Update configuration template and documentation**

## Usage Examples and Patterns

### Batch Dual-Provider Comparison
```bash
# Basic comparison with web search (OpenAI + Gemini)
python -m core.batch_dual_provider_websearch --queries-file examples/sample_queries.txt

# Custom output file
python -m core.batch_dual_provider_websearch \
  --queries-file examples/sample_queries.json \
  --output custom_results.csv

# Model-specific batch processing
python -m core.batch_dual_provider_websearch \
  --queries-file queries.txt \
  --openai-model gpt-5 \
  --gemini-model gemini-1.5-pro-latest
```

### Interactive Conversations
```bash
# Start interactive ChatGPT-like session
python -m core.simulate_desktop_conversation --interactive

# Use specific model
python -m core.simulate_desktop_conversation --interactive --model gpt-5

# Continue previous conversation
python -m core.simulate_desktop_conversation \
  --interactive \
  --conversation-id session_123

# Save conversation
python -m core.simulate_desktop_conversation \
  --interactive \
  --save-as research_session
```

### Batch Desktop Conversations
```bash
# Process queries with OpenAI Responses API
python -m core.batch_desktop_conversation --queries-file examples/sample_queries.json

# Extended delays for rate limiting
python -m core.batch_desktop_conversation \
  --queries-file large_batch.json \
  --delay 2.0

# Quiet mode
python -m core.batch_desktop_conversation \
  --queries-file queries.json \
  --quiet
```

## Output Format and Analysis

### CSV Structure
Standard output includes these columns:

| Column | Description | Example |
|--------|-------------|---------|
| timestamp | ISO format timestamp | 2024-09-16 10:30:45 |
| query_number | Sequential number (batch only) | 1, 2, 3... |
| prompt | Original query text | "What is machine learning?" |
| [api]_response | API response text | "Machine learning is..." |
| [api]_sources | Extracted sources | "https://example.com\|https://other.com" |
| [api]_success | Success/failure flag | TRUE/FALSE |
| [api]_error | Error message if failed | "API key invalid" |

### Processing Statistics
Batch processing scripts provide detailed statistics:

```
BATCH PROCESSING SUMMARY WITH SOURCES
============================================================
Total queries processed: 8
Duration: 45.23 seconds
OpenAI Results:
  - Successful: 8
  - Failed: 0
  - Queries with sources found: 6
Gemini Results:
  - Successful: 7
  - Failed: 1
  - Queries with sources found: 4
============================================================
```

## Code Patterns and Conventions

### Function Naming Convention
- API functions: `call_{provider}_api()`
- Processing functions: `process_{operation}_{details}()`
- Utility functions: `{verb}_{noun}()` (e.g., `extract_urls_from_text()`)
- Helper functions: `{purpose}()` (e.g., `load_queries_from_file()`)

### Error Handling Pattern
```python
# Standard error handling in all API functions
try:
    # API-specific logic here
    return {"content": result, "success": True, "error": None}
except Exception as e:
    return {"content": None, "success": False, "error": str(e)}
```

### Configuration Loading Pattern
```python
# Standard configuration with fallbacks
api_keys = {}
if os.path.exists(config_file):
    with open(config_file, 'r') as f:
        api_keys = json.load(f)

# Environment variable fallbacks
api_keys['provider'] = api_keys.get('provider') or os.environ.get('PROVIDER_API_KEY')
```

### CSV Writing Pattern
```python
# Consistent CSV handling across scripts
file_exists = os.path.isfile(output_file)
with open(output_file, 'a', newline='', encoding='utf-8') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    if not file_exists:
        writer.writeheader()
    writer.writerow(row_data)
```

## Performance and Rate Limiting

### Default Rate Limits
- **Single queries**: No delays (immediate execution)
- **Batch processing**: 1.0 second delay between API calls
- **Source extraction**: 0.5 second delay between initial and follow-up calls
- **Configurable**: All delays can be adjusted via `--delay` parameter

### Memory Management
- **Streaming CSV writes**: Results written immediately, not stored in memory
- **Generator patterns**: Large query files processed line-by-line
- **Resource cleanup**: Automatic file handle closure with context managers

### Error Recovery
- **Individual API failures**: Don't stop processing other APIs
- **Network timeouts**: Handled gracefully with error logging
- **Invalid responses**: Captured and logged with detailed error messages

## Security Considerations

### API Key Management
- **Never commit keys**: `api_keys.json` is gitignored
- **Environment variables**: Secure alternative to configuration files
- **Key rotation**: Easy to update keys without code changes
- **Proxy usage**: Anthropic integration uses Costa AI proxy for security

### Input Validation
- **File path validation**: Checks for file existence before processing
- **JSON validation**: Graceful handling of malformed query files
- **Encoding**: UTF-8 encoding enforced for international character support

## ChatGPT Desktop Conversation Simulator

### Overview

The `simulate_desktop_conversation.py` script simulates ChatGPT desktop app conversations using OpenAI's **Responses API** with built-in web search capabilities. This provides the closest approximation to the ChatGPT desktop experience via API.

### Key Features

- **Built-in Web Search**: Uses OpenAI's native web search tool (same as ChatGPT)
- **Server-side State Management**: Multi-turn conversations without managing full message history
- **Automatic Citations**: Extracts and displays URL citations with titles
- **Interactive Mode**: Chat-like interface for natural conversations
- **Conversation Persistence**: Save and load conversation history as JSON

### Web Search Capabilities

Unlike standard Chat Completions API, the Responses API with `web_search` tool provides:
- Real-time internet access for current information
- Automatic source discovery and citation
- No manual function calling or orchestration required
- Built-in URL validation and extraction

### Usage Examples

#### Single Query with Web Search
```bash
python simulate_desktop_conversation.py --prompt "What are the latest AI breakthroughs?"
```

#### Interactive Conversation Mode
```bash
python simulate_desktop_conversation.py --interactive
```

#### Continue Previous Conversation
```bash
python simulate_desktop_conversation.py --interactive --conversation-id session_123
```

#### Use Specific Model
```bash
python simulate_desktop_conversation.py --interactive --model gpt-5
```

#### Save Conversation
```bash
python simulate_desktop_conversation.py --interactive --save-as my_session
```

### Interactive Mode Commands

When in interactive mode, you can use these commands:
- **Type your message**: Send message and get response with citations
- **`history`**: View conversation history summary
- **`save`**: Save conversation to JSON file
- **`quit` or `exit`**: End conversation

### Response Format

The simulator provides ChatGPT-like responses with:
1. **Response text**: Full AI-generated answer
2. **Citations**: Numbered list of sources with titles and URLs
3. **Timestamps**: Each turn timestamped for tracking
4. **Success indicators**: Clear error reporting if API calls fail

Example output:
```
============================================================
User: What are the top AI news stories this week?
============================================================

Calling OpenAI Responses API...
  - Web search: ENABLED

Assistant (gpt-4o):
[Detailed response with current information]

📚 Sources (5):
  [1] OpenAI Announces New Model
      https://www.example.com/ai-news-1
  [2] Google's Latest AI Research
      https://www.example.com/ai-news-2
  ...
```

### API Comparison: Responses vs Chat Completions

| Feature | Responses API | Chat Completions API |
|---------|---------------|----------------------|
| Web Search | Built-in `web_search` tool | Requires search-preview models |
| State Management | Server-side (state_id) | Client-side (send full history) |
| Citations | Automatic extraction | Annotations in search models |
| Implementation | Single API call | Multiple calls or special models |
| Cost | Standard token pricing | $25-30 per 1K queries (search models) |

### Technical Notes

#### Web Search vs DAG (Data Access Grounding)
- **API Models**: Standard models (gpt-4o, gpt-5-mini) do NOT have web access via Chat Completions
- **Responses API**: Enables web search as a tool, not as inherent model capability
- **ChatGPT Interface**: Web search is a feature of the app, not the underlying API model
- **Alternative**: Use Perplexity API (`sonar-medium-online`) for always-on web grounding

#### Model Availability
All standard OpenAI models work with Responses API:
- `gpt-4o` (default)
- `gpt-5`, `gpt-5-mini`, `gpt-5-nano`
- `gpt-4.1`, `gpt-4.1-mini`
- Reasoning models: `o3`, `o3-mini`, `o4-mini`

#### Conversation State
The Responses API manages conversation state server-side:
- Use `state_id` to track conversations across API calls
- No need to send full message history each time
- State persists for the session duration
- Reduces token usage compared to Chat Completions

### Best Practices

1. **Enable Web Search by Default**: For desktop-like behavior, always include `web_search` tool
2. **Use State IDs**: For multi-turn conversations, generate unique state identifiers
3. **Save Important Conversations**: Use `--save-as` flag to preserve conversation history
4. **Handle Citations**: Extract and display URL citations to match desktop app UX
5. **Error Handling**: Check `success` field in responses for graceful degradation

### Limitations

- **Web search cost**: Uses standard token pricing, not special search model pricing
- **State duration**: Server-side state has limited lifetime (session-based)
- **No streaming**: Current implementation doesn't support streaming responses
- **Citation format**: May differ slightly from ChatGPT desktop app presentation

This documentation provides comprehensive guidance for developers working with the AI API Comparison Tool. For additional questions or contributions, refer to the test suite in `tests/test_ai_api_comparison.py` for detailed usage examples and edge case handling.