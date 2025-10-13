# AI Comparison Tool - Web Interface

Minimal web interface for viewing and comparing AI API responses from CSV files.

## Features

- **Comparison List View**: Browse all CSV comparison files
- **Split-Screen Detail View**: Side-by-side comparison of OpenAI vs Gemini responses
- **Citation Extraction**: View and analyze sources with domain highlighting
- **Download Functionality**: Download full CSV files or individual comparisons as JSON
- **Navigation**: Browse through comparisons with previous/next buttons
- **Search**: Filter CSV files by filename

## Quick Start

### 1. Install Dependencies

```bash
# Activate virtual environment
source venv/bin/activate

# Install Flask (if not already installed)
pip install Flask>=3.0.0
```

### 2. Run the Web Server

```bash
# From project root directory
python web/app.py
```

Or:

```bash
# Alternative command
python -m web.app
```

### 3. Access the Interface

Open your browser and navigate to:

```
http://localhost:5000
```

### 4. Stop the Server

Press `Ctrl+C` in the terminal where the server is running.

## Usage

### Home Page (Comparison List)

- **View all CSV files**: Automatically detects all `.csv` files in project root
- **File metadata**: Shows filename, row count, date created, file size
- **Actions**:
  - Click "View" to see comparisons in that file
  - Click "Download CSV" to download the file
- **Search**: Use search bar to filter files by name

### Detail View (Split-Screen Comparison)

- **Layout**:
  - Top: Query/prompt that was asked
  - Left column: OpenAI response + citations
  - Right column: Gemini response + citations
- **Citations**:
  - Numbered list with URLs
  - Domain name displayed in brackets: `[reddit.com]`, `[apartmentlist.com]`
  - Clickable links to sources
- **Navigation**:
  - "Previous" / "Next" buttons to browse through comparisons in the same CSV
  - Shows current position: "Row 1 of 40"
- **Download**:
  - "Download CSV" - downloads the full CSV file
  - "Download JSON" - downloads this specific comparison as JSON

## CSV Format Requirements

The web interface expects CSV files with these columns:

### Required Columns
- `prompt` - The query/question asked
- `timestamp` - When the comparison was run

### OpenAI Columns
- `openai_response` - Full response text
- `openai_citation_urls` - Pipe-separated URLs (`url1|url2|url3`)
- `openai_citation_titles` - Pipe-separated titles (optional)
- `openai_success` - Success status (true/false)
- `openai_error` - Error message if failed (optional)

### Gemini Columns
- `gemini_response` - Full response text
- `gemini_citation_urls` - Pipe-separated URLs
- `gemini_citation_titles` - Pipe-separated titles (optional)
- `gemini_success` - Success status (true/false)
- `gemini_error` - Error message if failed (optional)

### Optional Columns
- `query_number` - Sequential query number
- `model_openai` - OpenAI model used
- `model_gemini` - Gemini model used

## File Structure

```
web/
├── app.py                      # Flask application (main entry point)
├── utils.py                    # CSV parsing utilities
├── README_WEB.md              # This file
├── templates/
│   ├── base.html              # Base template with navigation
│   ├── comparison_list.html   # Home page - list all comparisons
│   ├── comparison_detail.html # Detail view - split-screen comparison
│   └── error.html             # Error page
└── static/
    └── style.css              # Minimal CSS styling
```

## API Endpoints

The web interface also provides JSON API endpoints:

### List CSV Files
```
GET /api/search?q=atlanta
```

Returns JSON with all CSV files matching the search query.

### Download Comparison as JSON
```
GET /download/<filename>/<row_number>
```

Returns single comparison row as JSON.

Example:
```
GET /download/atlanta_apartments.csv/0
```

## Configuration

### Change Port

Edit `web/app.py` and modify:

```python
app.run(debug=True, host='127.0.0.1', port=5000)
```

Change `port=5000` to your desired port number.

### Change CSV Directory

By default, the web app looks for CSV files in the project root directory. To change this, edit `web/app.py`:

```python
CSV_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
```

### Debug Mode

For production deployment, set `debug=False` in `web/app.py`:

```python
app.run(debug=False, host='127.0.0.1', port=5000)
```

## Troubleshooting

### "No CSV files found"

**Problem**: Home page shows no CSV files.

**Solution**:
- Ensure CSV files exist in the project root directory
- Check that CSV files have `.csv` extension
- Verify file permissions (readable by web server)

### "Row not found" Error

**Problem**: Clicking "View" or navigating shows row not found.

**Solution**:
- CSV file may be empty or have only headers
- Try downloading the CSV and checking its contents
- Ensure CSV is properly formatted

### Port Already in Use

**Problem**: Error starting server: "Address already in use"

**Solution**:
```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>

# Or change port in app.py
```

### Flask Not Installed

**Problem**: `ImportError: No module named 'flask'`

**Solution**:
```bash
source venv/bin/activate
pip install Flask>=3.0.0
```

### Templates Not Found

**Problem**: `TemplateNotFound` error

**Solution**:
- Ensure you're running `python web/app.py` from the project root
- Or run `python -m web.app` from project root
- Check that `web/templates/` directory exists

## Design Philosophy

This web interface follows a **minimalist, functional design**:

- **No unnecessary frameworks**: Simple Flask + Jinja2 templates
- **No JavaScript required**: Works without JS (search uses page reload)
- **Fast and lightweight**: Server-side rendering, no complex frontend build
- **Crude form acceptable**: Designed for internal research team use
- **CSV-based**: No database required, reads directly from CSV files

## Future Enhancements (Optional)

Possible improvements if needed:

- [ ] Real-time search without page reload (add JavaScript)
- [ ] Pagination for large CSV files
- [ ] Comparison analytics (charts, metrics)
- [ ] Ability to run new comparisons from web UI
- [ ] Export to PDF or other formats
- [ ] Syntax highlighting for response text
- [ ] Diff view to highlight differences between responses

## Technical Notes

### Security

- **Filename validation**: Prevents directory traversal attacks
- **Input sanitization**: All filenames sanitized before file operations
- **Error handling**: Graceful error pages for invalid requests
- **Local-only**: Binds to `127.0.0.1` (localhost only)

### Performance

- **Streaming**: Large CSV files read on-demand (not loaded into memory)
- **No caching**: Always reads fresh data from CSV files
- **Simple queries**: No complex database operations

### Python Version

Requires Python 3.8 or higher.

## Support

For issues or questions:
1. Check CSV format matches expected columns
2. Verify Flask is installed in virtual environment
3. Check console output for error messages
4. Review this README for common troubleshooting steps

---

**Last Updated**: October 8, 2025
