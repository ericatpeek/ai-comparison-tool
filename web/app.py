"""Flask web application for AI Comparison Tool.

Minimal web interface for viewing and comparing AI API responses from CSV files.
Provides split-screen comparison view with citation extraction.
"""

import os
import json
from flask import Flask, render_template, abort, send_file, jsonify, request
from werkzeug.exceptions import HTTPException

from utils import (
    get_all_csv_files,
    parse_csv_file,
    get_csv_row,
    get_csv_metadata,
    sanitize_filename,
    validate_row_number,
    extract_provider_data
)
from analytics import (
    get_summary_stats,
    get_top_cited_domains,
    get_response_length_comparison,
    get_citation_comparison,
    get_common_vs_unique_domains,
    get_success_failure_breakdown,
    get_apartment_community_analysis,
    get_url_source_analysis,
    get_executive_summary
)


# Initialize Flask app
app = Flask(__name__)

# Configuration
CSV_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
app.config.from_mapping(
    CSV_BASE_DIR=CSV_BASE_DIR,
    DEBUG=True,
    SECRET_KEY='dev-key-change-in-production'
)


@app.route('/')
def index():
    """Home page - list all CSV files."""
    csv_files = get_all_csv_files(app.config['CSV_BASE_DIR'])

    return render_template(
        'comparison_list.html',
        csv_files=csv_files
    )


@app.route('/comparison/<filename>')
def comparison_redirect(filename):
    """Redirect to first row of CSV file."""
    # Validate and sanitize filename
    filename = sanitize_filename(filename)
    if not filename:
        abort(400, description='Invalid filename')

    filepath = os.path.join(app.config['CSV_BASE_DIR'], filename)

    # Check file exists
    if not os.path.isfile(filepath):
        abort(404, description=f'CSV file not found: {filename}')

    # Redirect to first row (row 0)
    from flask import redirect, url_for
    return redirect(url_for('comparison_detail', filename=filename, row_num=0))


@app.route('/comparison/<filename>/<int:row_num>')
def comparison_detail(filename, row_num):
    """Detail view - show specific row with split-screen comparison."""
    # Validate and sanitize filename
    filename = sanitize_filename(filename)
    if not filename:
        abort(400, description='Invalid filename')

    filepath = os.path.join(app.config['CSV_BASE_DIR'], filename)

    # Check file exists
    if not os.path.isfile(filepath):
        abort(404, description=f'CSV file not found: {filename}')

    # Get metadata
    metadata = get_csv_metadata(filepath)
    total_rows = metadata['row_count']

    # Validate row number
    if not validate_row_number(row_num, total_rows):
        abort(404, description=f'Row {row_num} not found (total rows: {total_rows})')

    # Get the specific row
    row = get_csv_row(filepath, row_num)
    if not row:
        abort(404, description=f'Row {row_num} not found')

    # Extract data for each provider
    openai_data = extract_provider_data(row, 'openai')
    gemini_data = extract_provider_data(row, 'gemini')

    # Get query/prompt
    prompt = row.get('prompt', 'N/A')
    timestamp = row.get('timestamp', 'N/A')
    query_number = row.get('query_number', '')

    # Navigation
    has_previous = row_num > 0
    has_next = row_num < (total_rows - 1)

    return render_template(
        'comparison_detail.html',
        filename=filename,
        row_num=row_num,
        total_rows=total_rows,
        prompt=prompt,
        timestamp=timestamp,
        query_number=query_number,
        openai=openai_data,
        gemini=gemini_data,
        has_previous=has_previous,
        has_next=has_next
    )


@app.route('/download/<filename>')
def download_csv(filename):
    """Download full CSV file."""
    # Validate and sanitize filename
    filename = sanitize_filename(filename)
    if not filename:
        abort(400, description='Invalid filename')

    filepath = os.path.join(app.config['CSV_BASE_DIR'], filename)

    # Check file exists
    if not os.path.isfile(filepath):
        abort(404, description=f'CSV file not found: {filename}')

    return send_file(
        filepath,
        as_attachment=True,
        download_name=filename,
        mimetype='text/csv'
    )


@app.route('/download/<filename>/<int:row_num>')
def download_row_json(filename, row_num):
    """Download single row as JSON."""
    # Validate and sanitize filename
    filename = sanitize_filename(filename)
    if not filename:
        abort(400, description='Invalid filename')

    filepath = os.path.join(app.config['CSV_BASE_DIR'], filename)

    # Check file exists
    if not os.path.isfile(filepath):
        abort(404, description=f'CSV file not found: {filename}')

    # Get metadata
    metadata = get_csv_metadata(filepath)
    total_rows = metadata['row_count']

    # Validate row number
    if not validate_row_number(row_num, total_rows):
        abort(404, description=f'Row {row_num} not found')

    # Get the specific row
    row = get_csv_row(filepath, row_num)
    if not row:
        abort(404, description=f'Row {row_num} not found')

    # Add metadata
    row['_metadata'] = {
        'filename': filename,
        'row_number': row_num,
        'total_rows': total_rows
    }

    return jsonify(row)


@app.route('/api/search')
def search_csv_files():
    """Search CSV files by filename (JSON API)."""
    query = request.args.get('q', '').lower()

    if not query:
        csv_files = get_all_csv_files(app.config['CSV_BASE_DIR'])
    else:
        all_files = get_all_csv_files(app.config['CSV_BASE_DIR'])
        csv_files = [f for f in all_files if query in f['filename'].lower()]

    # Convert datetime objects to strings for JSON serialization
    for csv_file in csv_files:
        csv_file['created_date'] = csv_file['created_date'].strftime('%Y-%m-%d %H:%M:%S')

    return jsonify({
        'query': query,
        'count': len(csv_files),
        'results': csv_files
    })


@app.route('/reports')
def reports_list():
    """Reports list page - show all CSV files available for analysis."""
    csv_files = get_all_csv_files(app.config['CSV_BASE_DIR'])

    return render_template(
        'reports_list.html',
        csv_files=csv_files
    )


@app.route('/reports/<filename>')
def reports_detail(filename):
    """Reports detail page - show analytics for specific CSV file."""
    # Validate and sanitize filename
    filename = sanitize_filename(filename)
    if not filename:
        abort(400, description='Invalid filename')

    filepath = os.path.join(app.config['CSV_BASE_DIR'], filename)

    # Check file exists
    if not os.path.isfile(filepath):
        abort(404, description=f'CSV file not found: {filename}')

    # Parse CSV data
    csv_data = parse_csv_file(filepath)

    if not csv_data:
        abort(500, description='Failed to parse CSV file or file is empty')

    # Generate analytics
    executive_summary = get_executive_summary(csv_data)
    summary = get_summary_stats(csv_data)
    top_domains_openai = get_top_cited_domains(csv_data, 'openai', limit=20)
    top_domains_gemini = get_top_cited_domains(csv_data, 'gemini', limit=20)
    domain_analysis = get_common_vs_unique_domains(csv_data)
    response_lengths = get_response_length_comparison(csv_data)
    citation_comparison = get_citation_comparison(csv_data)
    success_breakdown = get_success_failure_breakdown(csv_data)
    apartment_analysis = get_apartment_community_analysis(csv_data)
    url_analysis = get_url_source_analysis(csv_data)

    return render_template(
        'reports_detail.html',
        filename=filename,
        executive_summary=executive_summary,
        summary=summary,
        top_domains_openai=top_domains_openai,
        top_domains_gemini=top_domains_gemini,
        domain_analysis=domain_analysis,
        response_lengths=response_lengths,
        citation_comparison=citation_comparison,
        success_breakdown=success_breakdown,
        apartment_analysis=apartment_analysis,
        url_analysis=url_analysis
    )


@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors."""
    description = error.description if hasattr(error, 'description') else 'Page not found'
    return render_template(
        'error.html',
        error_code=404,
        error_title='Not Found',
        error_description=description
    ), 404


@app.errorhandler(400)
def bad_request_error(error):
    """Handle 400 errors."""
    description = error.description if hasattr(error, 'description') else 'Bad request'
    return render_template(
        'error.html',
        error_code=400,
        error_title='Bad Request',
        error_description=description
    ), 400


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return render_template(
        'error.html',
        error_code=500,
        error_title='Internal Server Error',
        error_description='An unexpected error occurred. Please try again.'
    ), 500


@app.errorhandler(Exception)
def handle_exception(error):
    """Handle all other exceptions."""
    # Pass through HTTP errors
    if isinstance(error, HTTPException):
        return error

    # Log the error
    app.logger.error(f'Unhandled exception: {error}', exc_info=True)

    # Return 500 error page
    return render_template(
        'error.html',
        error_code=500,
        error_title='Internal Server Error',
        error_description='An unexpected error occurred. Please try again.'
    ), 500


if __name__ == '__main__':
    print(f"Starting AI Comparison Tool web interface...")
    print(f"CSV Base Directory: {CSV_BASE_DIR}")
    print(f"Navigate to: http://localhost:5001")
    print(f"\nPress Ctrl+C to stop the server")

    app.run(debug=True, host='127.0.0.1', port=5001)
