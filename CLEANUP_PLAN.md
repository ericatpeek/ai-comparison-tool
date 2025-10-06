# Repository Cleanup Plan

## Executive Summary

**Current State:**
- 58 total files in repository
- 4 legacy Python scripts superseded by newer implementations
- 33 temporary/output files cluttering the workspace
- 610+ lines of duplicate code across modules
- Flat directory structure mixing core code, utilities, examples, and outputs

**Target State:**
- ~25 essential files
- Clean directory structure (core/utils/examples/tests)
- No code duplication through shared utilities
- Professional appearance ready for engineer handoff

**Benefits:**
- Easy navigation and code discovery
- Clear separation of concerns
- Reduced maintenance burden
- Professional first impression for new engineers

**Estimated Time:** 4.5-6 hours total across 4 phases (can be done incrementally)

---

## Quick Reference

| Phase | Duration | File Impact | Complexity |
|-------|----------|-------------|------------|
| Phase 1: Critical Cleanup | 30 min | 58 → 38 files | Low (deletion only) |
| Phase 2: Structural Organization | 1 hour | Reorganize into directories | Medium (file moves) |
| Phase 3: Code Consolidation | 2-3 hours | Extract utilities | High (refactoring) |
| Phase 4: Documentation Polish | 1-2 hours | Update docs | Medium (writing) |

---

## Safety First: Backup Procedure

**⚠️ CRITICAL: Run this command BEFORE starting any phase:**

```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
tar -czf ~/ai-comparison-tool-backup-$(date +%Y%m%d-%H%M%S).tar.gz .
```

**Backup location:** Your home directory (`~`)

**To restore if needed:**
```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
tar -xzf ~/ai-comparison-tool-backup-YYYYMMDD-HHMMSS.tar.gz
```

---

## Phase 1: Critical Cleanup (30 minutes)

**Goal:** Remove temporary files, legacy scripts, and outdated documentation

**File count impact:** 58 → 38 files

### Step 1.1: Delete CSV Output Files (15 files)

```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
rm -f ai_comparison_results.csv
rm -f apartment_comparison.csv
rm -f batch_comparison_results.csv
rm -f batch_test_output.csv
rm -f comparison.csv
rm -f comparison_results.csv
rm -f comparison_test.csv
rm -f output.csv
rm -f results.csv
rm -f single_query_comparison.csv
rm -f test_comparison.csv
rm -f test_comparison_20*.csv  # Matches timestamped test files
rm -f test_output.csv
```

### Step 1.2: Delete Legacy Python Scripts (4 files)

**⚠️ WARNING: These scripts are superseded by `batch_compare_with_ai_overview.py`**

```bash
rm -f ai_api_comparison.py
rm -f ai_batch_compare.py
rm -f ai_batch_compare_with_sources.py
rm -f ai_compare.py
```

### Step 1.3: Delete Temporary/Test Files (5 files)

```bash
rm -f batch_run.log
rm -f check_batch_status.sh
rm -f test_queries.txt
rm -f test_queries_dual.txt
rm -f test_api_keys.json
```

### Step 1.4: Delete Outdated Documentation (3 files)

**Note:** Content will be consolidated into updated README.md and CLAUDE.md

```bash
rm -f TECHNICAL_ARCHITECTURE.md
rm -f USER_GUIDE.md
rm -f QUICK_REFERENCE.md
```

### Phase 1 Verification

✅ Run this command and verify file count is ~38:
```bash
find . -type f ! -path './.git/*' | wc -l
```

✅ Verify no accidental deletions:
```bash
ls -la *.py
```

**Expected remaining Python files:**
- batch_compare_with_ai_overview.py
- test_ai_api_comparison.py
- check_openai_models.py
- (Any other non-legacy scripts)

---

## Phase 2: Structural Organization (1 hour)

**Goal:** Create logical directory structure and move files appropriately

### Step 2.1: Create Directory Structure

```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
mkdir -p core
mkdir -p utils
mkdir -p examples
mkdir -p examples/atlanta_apartments
mkdir -p tests
```

### Step 2.2: Move Core Scripts

```bash
# Main comparison tool (keep original name for now)
mv batch_compare_with_ai_overview.py core/

# Model checking utility
mv check_openai_models.py utils/
```

### Step 2.3: Move Test Files

```bash
mv test_ai_api_comparison.py tests/
```

### Step 2.4: Move Example Data

```bash
# Sample query files
mv sample_queries.json examples/
mv sample_queries.txt examples/

# Atlanta apartments example (if exists)
mv atlanta_mid_rise_apartments.json examples/atlanta_apartments/ 2>/dev/null || true
mv atlanta_mid_rise_apartments.txt examples/atlanta_apartments/ 2>/dev/null || true
```

### Step 2.5: Organize Configuration Files

**Keep at root level:**
- api_keys.json (gitignored)
- api_keys.json.template
- requirements.txt
- README.md
- CLAUDE.md
- CLEANUP_PLAN.md (this file)
- .gitignore

### Step 2.6: Update Import Paths

**⚠️ IMPORTANT: After moving files, you'll need to update imports**

Create `core/__init__.py`:
```bash
touch core/__init__.py
```

Create `utils/__init__.py`:
```bash
touch utils/__init__.py
```

Create `tests/__init__.py`:
```bash
touch tests/__init__.py
```

### Phase 2 Verification

✅ Verify directory structure:
```bash
tree -L 2 -I '.git'
```

**Expected output:**
```
.
├── core/
│   └── batch_compare_with_ai_overview.py
├── utils/
│   ├── check_openai_models.py
│   └── __init__.py
├── examples/
│   ├── atlanta_apartments/
│   ├── sample_queries.json
│   └── sample_queries.txt
├── tests/
│   ├── test_ai_api_comparison.py
│   └── __init__.py
├── api_keys.json.template
├── requirements.txt
├── README.md
├── CLAUDE.md
└── CLEANUP_PLAN.md
```

✅ Test that scripts still run:
```bash
# This will fail until Phase 3 - that's expected
python -m core.batch_compare_with_ai_overview --help
```

---

## Phase 3: Code Consolidation (2-3 hours)

**Goal:** Extract duplicate code into reusable utilities

**⚠️ COMPLEXITY WARNING: This phase requires programming work. Consider delegating to `programmer` agent.**

### Step 3.1: Create Utility Modules

**Create `utils/file_utils.py`:**
Extract these functions from core scripts:
- `load_api_keys(config_file)` - API key loading with fallbacks
- `load_queries_from_file(file_path)` - JSON/text query file loading
- `validate_file_path(path)` - File existence validation
- `ensure_directory_exists(path)` - Directory creation helper

**Create `utils/citation_utils.py`:**
Extract these functions:
- `extract_urls_from_text(text)` - Regex-based URL extraction
- `extract_domains_from_text(text)` - Domain pattern matching
- `deduplicate_sources(sources)` - Source list deduplication
- `format_sources_for_csv(sources)` - Pipe-separated formatting

**Create `utils/api_clients.py`:**
Extract standardized API client functions:
- `call_openai_api(prompt, api_key, model)` - OpenAI client
- `call_gemini_api(prompt, api_key, model)` - Gemini client
- `call_perplexity_api(prompt, api_key)` - Perplexity client
- `call_anthropic_api(prompt, api_key, model)` - Anthropic client

### Step 3.2: Update Core Scripts

**Files requiring import updates:**

`core/batch_compare_with_ai_overview.py`:
```python
# Add these imports at the top
from utils.file_utils import load_api_keys, load_queries_from_file
from utils.citation_utils import extract_urls_from_text, format_sources_for_csv
from utils.api_clients import call_openai_api, call_gemini_api
```

**Remove duplicate function definitions** and replace with imported versions.

### Step 3.3: Update Test Files

`tests/test_ai_api_comparison.py`:
```python
# Update imports to use new module structure
from core.batch_compare_with_ai_overview import main
from utils.api_clients import call_openai_api
```

### Step 3.4: Create Package Initialization Files

**Update `utils/__init__.py`:**
```python
"""Shared utility functions for AI API comparison tool."""

from .file_utils import load_api_keys, load_queries_from_file
from .citation_utils import extract_urls_from_text, format_sources_for_csv
from .api_clients import call_openai_api, call_gemini_api

__all__ = [
    'load_api_keys',
    'load_queries_from_file',
    'extract_urls_from_text',
    'format_sources_for_csv',
    'call_openai_api',
    'call_gemini_api',
]
```

### Phase 3 Verification

✅ Run tests to verify no import errors:
```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
python -m pytest tests/ -v
```

✅ Run the main script:
```bash
python -m core.batch_compare_with_ai_overview --prompt "Test query" --output /tmp/test.csv
```

✅ Check for duplicate code:
```bash
# Should find minimal duplication now
grep -r "def load_api_keys" --include="*.py"
```

**Expected:** Only one definition in `utils/file_utils.py`

---

## Phase 4: Documentation Polish (1-2 hours)

**Goal:** Update all documentation to reflect new structure

### Step 4.1: Rewrite README.md

**Current content:** Basic overview
**New content needed:**

```markdown
# AI API Comparison Tool

Professional tool for comparing responses across multiple AI providers.

## Quick Start

### Installation
```bash
pip install -r requirements.txt
cp api_keys.json.template api_keys.json
# Edit api_keys.json with your API keys
```

### Basic Usage
```bash
python -m core.batch_compare_with_ai_overview \
  --prompt "Your question here" \
  --output results.csv
```

### Batch Processing
```bash
python -m core.batch_compare_with_ai_overview \
  --queries-file examples/sample_queries.json \
  --output batch_results.csv
```

## Project Structure
- `core/` - Main comparison scripts
- `utils/` - Shared utilities (API clients, file handling, citation extraction)
- `examples/` - Sample query files and example projects
- `tests/` - Test suite

## Documentation
- [CLAUDE.md](CLAUDE.md) - Comprehensive developer guide
- [examples/README.md](examples/README.md) - Example usage scenarios

## Supported APIs
- OpenAI GPT (gpt-4o, gpt-4o-mini)
- Google Gemini (gemini-1.5-pro, gemini-1.5-flash)
- Perplexity (sonar-pro)
- Anthropic Claude (claude-3-5-sonnet)
```

### Step 4.2: Update CLAUDE.md

**Changes needed:**
- Remove all references to deleted legacy scripts
- Update directory structure section
- Update script paths in examples
- Add new utilities documentation

**Find and replace:**
```bash
# In CLAUDE.md, replace old script names with new paths
ai_api_comparison.py → core/batch_compare_with_ai_overview.py
ai_batch_compare.py → (removed, see core/batch_compare_with_ai_overview.py)
```

### Step 4.3: Enhance .gitignore

Add these rules:

```bash
cat >> .gitignore << 'EOF'

# Output files
*.csv
!examples/**/*.csv

# Backup files
*backup*.tar.gz

# Python cache
__pycache__/
*.pyc
*.pyo
.pytest_cache/

# IDE
.vscode/
.idea/

# Environment
.env
venv/
EOF
```

### Step 4.4: Create examples/README.md

```bash
cat > examples/README.md << 'EOF'
# Example Queries and Use Cases

## Sample Files

### sample_queries.json
Basic example queries demonstrating various question types.

**Usage:**
```bash
python -m core.batch_compare_with_ai_overview \
  --queries-file examples/sample_queries.json \
  --output results.csv
```

### atlanta_apartments/
Real-world example: Comparing AI responses about Atlanta mid-rise apartments.

**Files:**
- `atlanta_mid_rise_apartments.json` - Structured queries
- `atlanta_mid_rise_apartments.txt` - Text format queries

**Usage:**
```bash
python -m core.batch_compare_with_ai_overview \
  --queries-file examples/atlanta_apartments/atlanta_mid_rise_apartments.json \
  --output atlanta_results.csv
```

## Creating Your Own Examples

### JSON Format
```json
[
  "Your first question",
  "Your second question"
]
```

### Text Format
One question per line:
```
What is machine learning?
Explain quantum computing
```
EOF
```

### Phase 4 Verification

✅ Check documentation accuracy:
```bash
# Verify all referenced files exist
grep -o 'core/[a-zA-Z_]*.py' README.md | xargs ls -l
```

✅ Test example commands from README:
```bash
# Copy-paste commands from README.md and verify they work
```

✅ Verify .gitignore rules:
```bash
git status
# Should not show .csv files, __pycache__, etc.
```

---

## Success Checklist

### Phase 1: Critical Cleanup
- [ ] CSV output files deleted (15 files)
- [ ] Legacy scripts removed (4 files)
- [ ] Temporary files removed (5 files)
- [ ] Outdated documentation removed (3 files)
- [ ] File count reduced to ~38

### Phase 2: Structural Organization
- [ ] Directory structure created (core/, utils/, examples/, tests/)
- [ ] Core scripts moved to core/
- [ ] Test files moved to tests/
- [ ] Example files moved to examples/
- [ ] `__init__.py` files created

### Phase 3: Code Consolidation
- [ ] `utils/file_utils.py` created
- [ ] `utils/citation_utils.py` created
- [ ] `utils/api_clients.py` created
- [ ] Core scripts updated with new imports
- [ ] Tests pass without errors
- [ ] No code duplication remains

### Phase 4: Documentation Polish
- [ ] README.md rewritten
- [ ] CLAUDE.md updated (no legacy script references)
- [ ] .gitignore enhanced
- [ ] examples/README.md created
- [ ] All example commands tested

### Final Verification
- [ ] All scripts run successfully from new locations
- [ ] Test suite passes: `python -m pytest tests/ -v`
- [ ] Documentation is accurate and professional
- [ ] File count is ~25
- [ ] Repository is ready for engineer handoff

---

## Quick Commands Reference

### Backup
```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
tar -czf ~/ai-comparison-tool-backup-$(date +%Y%m%d-%H%M%S).tar.gz .
```

### Phase 1 - Single Cleanup Command
```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
rm -f ai_comparison_results.csv apartment_comparison.csv batch_comparison_results.csv \
  batch_test_output.csv comparison.csv comparison_results.csv comparison_test.csv \
  output.csv results.csv single_query_comparison.csv test_comparison.csv \
  test_comparison_20*.csv test_output.csv \
  ai_api_comparison.py ai_batch_compare.py ai_batch_compare_with_sources.py ai_compare.py \
  batch_run.log check_batch_status.sh test_queries.txt test_queries_dual.txt test_api_keys.json \
  TECHNICAL_ARCHITECTURE.md USER_GUIDE.md QUICK_REFERENCE.md
```

### Phase 2 - Directory Setup
```bash
mkdir -p core utils examples examples/atlanta_apartments tests
touch core/__init__.py utils/__init__.py tests/__init__.py
```

### Verification Commands
```bash
# File count
find . -type f ! -path './.git/*' | wc -l

# Directory structure
tree -L 2 -I '.git'

# Test suite
python -m pytest tests/ -v

# Main script test
python -m core.batch_compare_with_ai_overview --help
```

---

## Troubleshooting

### Issue: Import Errors After Phase 2

**Problem:** `ModuleNotFoundError: No module named 'core'`

**Solution:** Run Python from project root and use module syntax:
```bash
cd /Users/ericmckenna/Projects/ai-comparison-tool
python -m core.batch_compare_with_ai_overview --help
```

### Issue: Missing Files After Deletion

**Problem:** Accidentally deleted needed file

**Solution:** Restore from backup:
```bash
# List backups
ls -lh ~/ai-comparison-tool-backup-*.tar.gz

# Extract specific file
tar -xzf ~/ai-comparison-tool-backup-YYYYMMDD-HHMMSS.tar.gz path/to/file
```

### Issue: Git Tracking Warnings

**Problem:** Git shows moved files as deletions

**Solution:** Use `git mv` instead (or just commit the changes):
```bash
git add -A
git commit -m "Reorganize repository structure"
```

### Issue: Tests Fail After Phase 3

**Problem:** Import paths broken in tests

**Solution:** Update test imports to match new structure:
```python
# Old
from ai_api_comparison import call_openai_api

# New
from utils.api_clients import call_openai_api
```

---

## Time-Saving Tips

### Quick Win Strategy
**Do Phase 1 alone (30 minutes)** for immediate clutter reduction. Stop there if time is limited.

### Full Cleanup Session
**Combine Phases 2-4 (4-5 hours)** in one sitting for complete reorganization.

### Delegate Phase 3
**Most complex phase** - consider using `programmer` agent with this prompt:
```
Extract duplicate utility functions from core/batch_compare_with_ai_overview.py into:
- utils/file_utils.py (API key loading, file loading)
- utils/citation_utils.py (URL extraction, source formatting)
- utils/api_clients.py (all call_*_api functions)

Update imports in core scripts and tests. Ensure all tests pass.
```

### Incremental Approach
Each phase is independent. Complete verification steps before moving to next phase.

---

## Post-Cleanup Benefits

After completing all phases:

✅ **Clear navigation** - Engineers can find code in seconds
✅ **No duplication** - Single source of truth for all utilities
✅ **Professional appearance** - Ready for team collaboration
✅ **Easy testing** - Clear separation enables better test coverage
✅ **Maintainable** - Changes in one place propagate everywhere
✅ **Scalable** - Easy to add new providers or utilities

**Estimated time to onboard new engineer:** Reduced from 2-3 hours to 30 minutes

---

## Next Steps After Cleanup

Once cleanup is complete:

1. **Share with engineer** - Repository is now professional and navigable
2. **Set up CI/CD** - Tests are organized for automation
3. **Add features** - Clean structure makes extensions easier
4. **Improve documentation** - Can add API provider guides, tutorials
5. **Performance optimization** - Can profile with clear module boundaries

**Ready to proceed?** Start with Phase 1 backup command above.
