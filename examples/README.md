# Examples and Sample Queries

This directory contains sample queries and case studies demonstrating how to use the AI API Comparison Tool effectively.

## Available Sample Files

### sample_queries.json
JSON format query file with structured queries for batch processing.

**Format:**
```json
[
    {"query": "Your first question here"},
    {"query": "Your second question here"},
    {"query": "Your third question here"}
]
```

**Usage:**
```bash
python -m core.batch_dual_provider_websearch --queries-file examples/sample_queries.json
python -m core.batch_desktop_conversation --queries-file examples/sample_queries.json
```

**When to use:**
- Structured batch processing
- Programmatic query generation
- Integration with other JSON-based tools

### sample_queries.txt
Plain text format with one query per line.

**Format:**
```
First question here
Second question here
Third question here
```

**Usage:**
```bash
python -m core.batch_dual_provider_websearch --queries-file examples/sample_queries.txt
```

**When to use:**
- Simple query lists
- Easy manual editing
- Quick testing and prototyping

## Domain-Specific Case Study: Atlanta Apartments

The `atlanta_apartments/` directory contains a complete case study demonstrating advanced usage of the comparison tool for domain-specific research.

### Contents

| File | Purpose |
|------|---------|
| `analyze_apartments.py` | Main analysis script for apartment data |
| `analyze_top_community_sources.py` | Source citation frequency analysis |
| `community_analyzer.py` | Community-level comparison utilities |
| `create_analysis_charts.py` | Visualization generation |
| `ANALYSIS_SUMMARY.md` | Findings and insights summary |
| `atlanta_apartments_analysis_report.md` | Comprehensive analysis report |
| `*_report.txt` | Individual apartment community reports |

### Running the Analysis

```bash
cd examples/atlanta_apartments

# Analyze apartment data
python analyze_apartments.py

# Analyze citation patterns
python analyze_top_community_sources.py

# Generate visualizations
python create_analysis_charts.py
```

### Key Insights

The Atlanta Apartments case study demonstrates:
- **Citation consistency analysis**: Compare source quality across providers
- **Domain-specific evaluation**: Real estate data grounding verification
- **Structured reporting**: Automated report generation from comparisons
- **Source frequency patterns**: Identify most-cited sources per provider

## Creating Custom Query Files

### JSON Format Specification

**Minimal structure:**
```json
[
    {"query": "Question 1"},
    {"query": "Question 2"}
]
```

**Extended metadata (optional):**
```json
[
    {
        "query": "What are the best apartments in Buckhead?",
        "category": "real_estate",
        "expected_sources": ["apartments.com", "zillow.com"]
    }
]
```

**Note:** The comparison tools currently use only the `query` field. Additional fields are preserved but not processed.

### Text Format Specification

**Simple format:**
```
Question 1
Question 2
Question 3
```

**Best practices:**
- One query per line
- No empty lines (they will be processed as queries)
- UTF-8 encoding for international characters
- Maximum recommended: 100 queries per file for manageable batch sizes

## Query Design Best Practices

### For Web Search Queries
```bash
# Good: Factual, time-sensitive questions
"What are the latest developments in quantum computing?"
"Current mortgage rates in Atlanta"
"Recent AI model releases in 2024"

# Avoid: Opinion-based or creative tasks
"Write me a poem about clouds"  # Better for standard chat
"What's your favorite color?"    # Not web-search appropriate
```

### For Citation Comparison
```bash
# Good: Verifiable factual queries
"What is the population of Tokyo?"
"When was the Eiffel Tower built?"
"What are the symptoms of diabetes?"

# These generate comparable citations across providers
```

### For Domain Research
```bash
# Group related queries for comprehensive coverage
queries = [
    "Overview of [topic]",
    "Key players in [industry]",
    "Recent trends in [field]",
    "Challenges facing [domain]",
    "Future outlook for [area]"
]
```

## Example Workflows

### Workflow 1: Quick Comparison
```bash
# Create a simple text file
echo "What is machine learning?" > my_queries.txt
echo "How does neural network training work?" >> my_queries.txt

# Run comparison
python -m core.batch_dual_provider_websearch --queries-file my_queries.txt
```

### Workflow 2: Research Project
```bash
# Organize queries in JSON with metadata
cat > research_queries.json << 'EOF'
[
    {"query": "Latest AI safety research findings", "category": "safety"},
    {"query": "Current AI alignment approaches", "category": "alignment"},
    {"query": "AI governance frameworks 2024", "category": "governance"}
]
EOF

# Run with custom output
python -m core.batch_dual_provider_websearch \
  --queries-file research_queries.json \
  --output ai_safety_research.csv \
  --delay 2.0
```

### Workflow 3: Interactive Exploration
```bash
# Start interactive session
python -m core.simulate_desktop_conversation --interactive

# Commands during session:
# - Type queries naturally
# - "history" to view conversation
# - "save" to preserve session
# - "quit" to exit
```

## Output Analysis

After running comparisons, CSV files contain:
- Timestamp of each query
- Original query text
- Responses from each provider
- Extracted citations (URLs)
- Success/failure indicators

### Quick Analysis Commands

```bash
# Count total queries processed
wc -l output.csv

# View specific columns
cut -d',' -f1,3,5 output.csv | head -20

# Extract all citations
grep -o 'https://[^|,]*' output.csv | sort | uniq

# Find queries with most citations
awk -F'|' 'NF > 5 {print NR, NF-1 " citations"}' output.csv
```

## Tips and Tricks

### Rate Limiting
```bash
# For large batches, increase delay to avoid rate limits
python -m core.batch_dual_provider_websearch \
  --queries-file large_batch.txt \
  --delay 3.0
```

### Error Recovery
```bash
# If batch processing fails midway:
# 1. CSV is written incrementally (completed queries are saved)
# 2. Find the last processed query in the CSV
# 3. Remove processed queries from input file
# 4. Re-run with remaining queries
```

### Quiet Mode
```bash
# Suppress progress output for cleaner logs
python -m core.batch_dual_provider_websearch \
  --queries-file queries.txt \
  --quiet > run.log 2>&1
```

## Next Steps

1. **Try sample queries**: Run the provided examples to understand output format
2. **Create custom queries**: Build domain-specific query sets
3. **Analyze results**: Use CSV analysis tools to compare provider performance
4. **Iterate and refine**: Adjust queries based on citation quality and relevance

For more detailed documentation, see:
- `/README.md` - Quick start and usage guide
- `/CLAUDE.md` - Comprehensive developer documentation
