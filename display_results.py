from scanner_analyzer import ScannerAnalyzer, ScannerAnalyzerError, logger
from datetime import datetime
import argparse
import json
import sys
try:
    import pytz
except ImportError:
    print("Error: pytz is not installed. Install it with: pip install pytz")
    sys.exit(1)
import os


def generate_html_report(analyzer, scanner_name=None):
    """
    Generate beautiful HTML report with color coding and sortable columns.

    Args:
        analyzer: ScannerAnalyzer instance with data
        scanner_name: Optional name of the scanner to display in report
    """

    table_data = analyzer.get_table_data()
    day_names = analyzer.get_trading_day_names()
    trading_dates_display = [dt for dt in analyzer.trading_dates if dt != analyzer.scan_date]

    # Extract scanner name from URL if not provided
    if scanner_name is None:
        # Try to extract from URL: https://chartink.com/screener/scanner-name
        url_parts = analyzer.scan_url.rstrip('/').split('/')
        if len(url_parts) > 0:
            scanner_name = url_parts[-1].replace('-', ' ').title()
        else:
            scanner_name = "Unknown Scanner"

    # Sort by cumulative % change (highest first), but keep Consolidated at the end
    consolidated_row = None
    data_rows = []
    for row in table_data:
        if row['symbol'] == 'Consolidated':
            consolidated_row = row
        else:
            data_rows.append(row)

    # Calculate overall scan performance
    overall_cum_pct = consolidated_row['cum_pct'] if consolidated_row and consolidated_row['cum_pct'] is not None else 0
    overall_color = '#27ae60' if overall_cum_pct >= 0 else '#e74c3c'

    # Sort data rows by cum_pct descending
    data_rows.sort(key=lambda x: x['cum_pct'] if x['cum_pct'] is not None else float('-inf'), reverse=True)

    # Rebuild table_data with sorted order
    table_data = data_rows
    if consolidated_row:
        table_data.append(consolidated_row)

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: 'Segoe UI', Arial, sans-serif;
                margin: 20px;
                background: #f5f5f5;
            }}
            .header {{
                background: #2c3e50;
                color: white;
                padding: 20px;
                border-radius: 8px;
                margin-bottom: 20px;
            }}
            .header h1 {{
                margin: 0 0 10px 0;
            }}
            .info {{
                font-size: 14px;
                opacity: 0.9;
            }}
            .overall-performance {{
                font-size: 16px;
                font-weight: bold;
                margin-top: 10px;
                padding: 10px;
                background: rgba(255,255,255,0.1);
                border-radius: 5px;
                display: inline-block;
            }}
            .perf-value {{
                font-size: 20px;
                color: {overall_color};
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                background: white;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                border-radius: 8px;
                overflow: hidden;
            }}
            th {{
                background: #34495e;
                color: white;
                padding: 12px 8px;
                text-align: center;
                font-weight: 600;
                font-size: 13px;
                cursor: pointer;
                user-select: none;
            }}
            th:hover {{
                background: #2c3e50;
            }}
            th.symbol {{
                text-align: left;
                padding-left: 15px;
            }}
            td {{
                padding: 10px 8px;
                text-align: right;
                border-bottom: 1px solid #ecf0f1;
                font-size: 13px;
            }}
            td.symbol {{
                text-align: left;
                font-weight: 600;
                padding-left: 15px;
                color: #2c3e50;
            }}
            .positive {{
                color: #27ae60;
                font-weight: 600;
            }}
            .negative {{
                color: #e74c3c;
                font-weight: 600;
            }}
            .consolidated {{
                background: #ecf0f1;
                font-weight: 700;
                border-top: 2px solid #34495e;
            }}
            .day-name {{
                font-size: 11px;
                color: #7f8c8d;
                display: block;
            }}
            .sort-arrow {{
                font-size: 10px;
                margin-left: 5px;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 Scanner Performance Analysis</h1>
            <h2 style="margin: 10px 0; color: #ecf0f1; font-size: 20px; font-weight: 500;">🔍 {scanner_name}</h2>
            <div class="info">
                <strong>Scanner URL:</strong> <a href="{analyzer.scan_url}" target="_blank" style="color: #3498db; text-decoration: none;">{analyzer.scan_url}</a><br>
                <strong>Scan Date (IST):</strong> {analyzer.scan_date}<br>
                <strong>Total Symbols:</strong> {len(analyzer.symbols)}<br>
                <strong>Analysis Period:</strong> {analyzer.scan_date} to {analyzer.trading_dates[-1]}<br>
                <strong>Click column headers to sort</strong>
            </div>
            <div class="overall-performance">
                📈 Overall Scan Performance: <span class="perf-value">{overall_cum_pct:+.2f}%</span>
            </div>
        </div>

        <table id="dataTable">
            <thead>
                <tr>
                    <th class="symbol" onclick="sortTable(0)">Symbol <span class="sort-arrow">↕</span></th>
                    <th onclick="sortTable(1)">{analyzer.scan_date}<br><span class="day-name">Closing Price</span> <span class="sort-arrow">↕</span></th>
    """

    col_index = 2
    for i, dt in enumerate(trading_dates_display):
        day_name = day_names[i] if i < len(day_names) else ''
        html += f'<th onclick="sortTable({col_index})">{dt}<br><span class="day-name">{day_name} (Daily %)</span> <span class="sort-arrow">↕</span></th>'
        col_index += 1

    html += f"""
                    <th onclick="sortTable({col_index})">{analyzer.trading_dates[-1]}<br><span class="day-name">Latest Close</span> <span class="sort-arrow">↕</span></th>
                    <th onclick="sortTable({col_index + 1})">Cumulative<br><span class="day-name">% Change</span> <span class="sort-arrow">↕</span></th>
                </tr>
            </thead>
            <tbody>
    """

    for row in table_data:
        is_consolidated = row['symbol'] == 'Consolidated'
        row_class = ' class="consolidated"' if is_consolidated else ''

        html += f'<tr{row_class}>'
        html += f'<td class="symbol">{row["symbol"]}</td>'

        # Scan close
        if row['scan_close'] is not None:
            html += f'<td data-value="{row["scan_close"]}">{row["scan_close"]:.2f}</td>'
        else:
            html += '<td data-value="0">-</td>'

        # Daily % changes
        for pct in row['daily_pct']:
            if pct is not None:
                color_class = 'positive' if pct >= 0 else 'negative'
                html += f'<td class="{color_class}" data-value="{pct}">{pct:+.2f}%</td>'
            else:
                html += '<td data-value="0">-</td>'

        # Latest close
        if row['latest_close'] is not None:
            html += f'<td data-value="{row["latest_close"]}">{row["latest_close"]:.2f}</td>'
        else:
            html += '<td data-value="0">-</td>'

        # Cumulative %
        if row['cum_pct'] is not None:
            color_class = 'positive' if row['cum_pct'] >= 0 else 'negative'
            html += f'<td class="{color_class}" data-value="{row["cum_pct"]}">{row["cum_pct"]:+.2f}%</td>'
        else:
            html += '<td data-value="0">-</td>'

        html += '</tr>'

    html += """
            </tbody>
        </table>

        <script>
        function sortTable(columnIndex) {
            const table = document.getElementById("dataTable");
            const tbody = table.tBodies[0];
            const rows = Array.from(tbody.querySelectorAll("tr:not(.consolidated)"));
            const consolidatedRow = tbody.querySelector("tr.consolidated");

            // Determine current sort direction
            const currentDir = table.getAttribute('data-sort-dir-' + columnIndex) || 'asc';
            const newDir = currentDir === 'asc' ? 'desc' : 'asc';
            table.setAttribute('data-sort-dir-' + columnIndex, newDir);

            rows.sort((a, b) => {
                let aVal, bVal;

                if (columnIndex === 0) {
                    // Symbol column - text sort
                    aVal = a.cells[columnIndex].textContent.trim();
                    bVal = b.cells[columnIndex].textContent.trim();
                    return newDir === 'asc' ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal);
                } else {
                    // Numeric columns
                    aVal = parseFloat(a.cells[columnIndex].getAttribute('data-value')) || 0;
                    bVal = parseFloat(b.cells[columnIndex].getAttribute('data-value')) || 0;
                    return newDir === 'asc' ? aVal - bVal : bVal - aVal;
                }
            });

            // Re-append sorted rows
            rows.forEach(row => tbody.appendChild(row));

            // Keep consolidated at bottom
            if (consolidatedRow) {
                tbody.appendChild(consolidatedRow);
            }
        }
        </script>
    </body>
    </html>
    """

    return html


def load_config(config_path: str) -> dict:
    """
    Load configuration from JSON file.

    Args:
        config_path: Path to JSON config file

    Returns:
        Dictionary with configuration

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config file is invalid
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in config file: {e}")

    # Validate required fields
    required_fields = ['scan_condition', 'scan_url']
    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing required field in config: {field}")

    if 'scan_clause' not in config['scan_condition']:
        raise ValueError("scan_condition must contain 'scan_clause' key")

    return config


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Analyze Chartink scanner performance with historical backtesting',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use config file with default min_days_back
  python display_results.py --config scan_config.json

  # Override min_days_back from command line
  python display_results.py --config scan_config.json --min-days-back 10

  # Specify custom output path
  python display_results.py --config scan_config.json --output /path/to/report.html

  # Use inline configuration (for backward compatibility)
  python display_results.py --scan-url "https://chartink.com/screener/..." --scan-clause "..." --min-days-back 5
        """
    )

    parser.add_argument(
        '--config', '-c',
        type=str,
        help='Path to JSON configuration file'
    )

    parser.add_argument(
        '--min-days-back', '-d',
        type=int,
        help='Minimum number of calendar days to look back (overrides config)'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output HTML file path (default: ~/Downloads/scanner_report.html)'
    )

    parser.add_argument(
        '--scan-url',
        type=str,
        help='Chartink scanner URL (alternative to --config)'
    )

    parser.add_argument(
        '--scan-clause',
        type=str,
        help='Scan clause string (alternative to --config)'
    )

    parser.add_argument(
        '--scanner-name', '-n',
        type=str,
        help='Friendly name for the scanner (overrides config)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    return parser.parse_args()


# Main execution
if __name__ == "__main__":
    args = parse_arguments()

    # Configure logging level
    if args.verbose:
        logger.setLevel('DEBUG')

    try:
        # Load configuration
        if args.config:
            logger.info(f"Loading configuration from {args.config}")
            config = load_config(args.config)
            scan_condition = config['scan_condition']
            scan_url = config['scan_url']
            min_days_back = config.get('min_days_back', 5)
            scanner_name = config.get('scanner_name', None)
        elif args.scan_url and args.scan_clause:
            logger.info("Using inline configuration from command line")
            scan_condition = {'scan_clause': args.scan_clause}
            scan_url = args.scan_url
            min_days_back = 5
            scanner_name = None
        else:
            print("Error: Either --config or both --scan-url and --scan-clause must be provided")
            print("Run with --help for usage information")
            sys.exit(1)

        # Override min_days_back if provided via CLI
        if args.min_days_back is not None:
            min_days_back = args.min_days_back
            logger.info(f"Overriding min_days_back to {min_days_back} from command line")

        # Override scanner_name if provided via CLI
        if args.scanner_name is not None:
            scanner_name = args.scanner_name
            logger.info(f"Overriding scanner_name to '{scanner_name}' from command line")

        # Determine output path
        if args.output:
            output_path = args.output
        else:
            downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
            os.makedirs(downloads_dir, exist_ok=True)
            output_path = os.path.join(downloads_dir, "scanner_report.html")

        # Create analyzer
        analyzer = ScannerAnalyzer(
            scan_condition=scan_condition,
            scan_url=scan_url,
            min_days_back=min_days_back
        )

        print(f"\n{'='*60}")
        print(f"  Scanner Performance Analyzer")
        print(f"{'='*60}")
        print(f"Scanner URL: {scan_url}")
        print(f"Min days back: {min_days_back}")
        print(f"{'='*60}\n")

        print("⏳ Extracting scan results...")
        if analyzer.extract_scan_results():
            print(f"✓ Found scan date: {analyzer.scan_date}")
            print(f"✓ Symbols found: {len(analyzer.symbols)}")

            print("\n⏳ Fetching price data...")
            if analyzer.fetch_price_data():
                print(f"✓ Price data fetched successfully")

                print("\n⏳ Generating HTML report...")
                html_report = generate_html_report(analyzer, scanner_name=scanner_name)

                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(html_report)

                print(f"\n{'='*60}")
                print(f"✅ SUCCESS!")
                print(f"{'='*60}")
                print(f"Report saved to: {output_path}")
                print(f"Open this file in your browser to view the results!")
                print(f"{'='*60}\n")
            else:
                print("\n❌ Failed to fetch price data")
                sys.exit(1)
        else:
            print(f"\n❌ No scan results found at least {min_days_back} days back")
            sys.exit(1)

    except ScannerAnalyzerError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"\n❌ File not found: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        logger.exception("Unexpected error occurred")
        sys.exit(1)
