from scanner_analyzer import ScannerAnalyzer
from datetime import datetime
try:
    import pytz
except ImportError:
    print("Error: pytz is not installed. Install it with: pip install pytz")
    exit(1)
import os


def generate_html_report(analyzer):
    """Generate beautiful HTML report with color coding and sortable columns"""

    table_data = analyzer.get_table_data()
    day_names = analyzer.get_trading_day_names()
    trading_dates_display = [dt for dt in analyzer.trading_dates if dt != analyzer.scan_date]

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
            <div class="info">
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


# Main execution
if __name__ == "__main__":
    condition = {
        "scan_clause": "( {cash} ( daily {custom_indicator_185590_start}\"1 candle ago low - 2 candles ago low\"{custom_indicator_185590_end} < 0 and daily {custom_indicator_185592_start}\"1 candle ago low -  low\"{custom_indicator_185592_end} < 0 and daily sma( daily volume , 20 ) > 50000 and daily close > 50 and daily {custom_indicator_185594_start}\"min( 10 ,  low ) - 1 candle ago low\"{custom_indicator_185594_end} = 0 and quarterly non promoter institution percentage > 19.99 and daily \"close - 1 candle ago close / 1 candle ago close * 100\" > 0 and daily avg true range( 1 ) + 1 day ago avg true range( 1 ) > 2 days ago avg true range( 1 ) * 1.5 ) ) "
    }

    analyzer = ScannerAnalyzer(
        scan_condition=condition,
        scan_url="https://chartink.com/screener/original-volume-spike",
        min_days_back=5
    )

    print("Extracting scan results...")
    if analyzer.extract_scan_results():
        print(f"Found scan date: {analyzer.scan_date}")
        print(f"Symbols: {len(analyzer.symbols)}")

        print("\nFetching price data...")
        analyzer.fetch_price_data()

        print("\nGenerating HTML report...")
        html_report = generate_html_report(analyzer)

        # Save to Downloads directory
        downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        output_path = os.path.join(downloads_dir, "scanner_report.html")

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_report)

        print(f"\n✅ Report saved to: {output_path}")
        print("Open this file in your browser to view the results!")
    else:
        print("No scan results found.")
