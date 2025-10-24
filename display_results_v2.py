import os
from datetime import datetime

def generate_summary_html_page(summary_data, scan_run_date=None):
    """
    Generate HTML summary page for multiple scanners.

    Args:
        summary_data: List of scanner results (successful, failed, no_data)
        scan_run_date: Date/time when scan was run
    """
    from datetime import datetime
    if scan_run_date is None:
        scan_run_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')

    html = f"""
    <html>
    <head>
    <title>Multi Scanner Summary Report</title>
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
    .header h2 {{
        margin: 0 0 10px 0;
    }}
    .info {{
        font-size: 14px;
        opacity: 0.9;
    }}
    table {{
        border-collapse: collapse;
        width: 100%;
        background: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-radius: 8px;
        overflow: hidden;
    }}
    th, td {{
        border: 1px solid #ddd;
        padding: 12px 8px;
        text-align: left;
    }}
    tr:hover {{
        background-color: #f1f1f1;
    }}
    th {{
        background-color: #34495e;
        color: white;
        cursor: pointer;
        font-weight: 600;
    }}
    th:hover {{
        background-color: #2c3e50;
    }}
    .positive {{
        color: #27ae60;
        font-weight: 600;
    }}
    .negative {{
        color: #e74c3c;
        font-weight: 600;
    }}
    .status-error {{
        color: #e74c3c;
        font-style: italic;
    }}
    .status-no-data {{
        color: #f39c12;
        font-style: italic;
    }}
    a {{
        color: #3498db;
        text-decoration: none;
    }}
    a:hover {{
        text-decoration: underline;
    }}
    </style>
    <script>
    function sortTable(n) {{
      var table, rows, switching, i, x, y, shouldSwitch, dir, switchcount = 0;
      table = document.getElementById("summaryTable");
      switching = true;
      dir = "asc";
      while (switching) {{
        switching = false;
        rows = table.rows;
        for (i = 1; i < (rows.length - 1); i++) {{
          shouldSwitch = false;
          x = rows[i].getElementsByTagName("TD")[n];
          y = rows[i + 1].getElementsByTagName("TD")[n];

          var xVal = x.getAttribute('data-value') || x.textContent;
          var yVal = y.getAttribute('data-value') || y.textContent;

          // Try numeric comparison
          var xNum = parseFloat(xVal);
          var yNum = parseFloat(yVal);

          if (!isNaN(xNum) && !isNaN(yNum)) {{
            if (dir == "asc") {{
              if (xNum > yNum) {{
                shouldSwitch = true;
                break;
              }}
            }} else {{
              if (xNum < yNum) {{
                shouldSwitch = true;
                break;
              }}
            }}
          }} else {{
            if (dir == "asc") {{
              if (xVal.toLowerCase() > yVal.toLowerCase()) {{
                shouldSwitch = true;
                break;
              }}
            }} else {{
              if (xVal.toLowerCase() < yVal.toLowerCase()) {{
                shouldSwitch = true;
                break;
              }}
            }}
          }}
        }}
        if (shouldSwitch) {{
          rows[i].parentNode.insertBefore(rows[i + 1], rows[i]);
          switching = true;
          switchcount ++;
        }} else {{
          if (switchcount == 0 && dir == "asc") {{
            dir = "desc";
            switching = true;
          }}
        }}
      }}
    }}
    </script>
    </head>
    <body>
    <div class="header">
        <h2>📊 Multi Scanner Summary Report</h2>
        <div class="info">
            <strong>Scan Run Date:</strong> {scan_run_date}<br>
            <strong>Total Scanners:</strong> {len(summary_data)}<br>
            <strong>Click column headers to sort</strong>
        </div>
    </div>
    <table id="summaryTable">
    <thead>
      <tr>
        <th onclick="sortTable(0)">Scanner Name</th>
        <th onclick="sortTable(1)">Description</th>
        <th onclick="sortTable(2)">Status</th>
        <th onclick="sortTable(3)">Total Symbols</th>
        <th onclick="sortTable(4)">Overall Cumulative %</th>
      </tr>
    </thead>
    <tbody>
    """

    for scanner in summary_data:
        status = scanner.get("status", "success")
        html += f'<tr>'

        # Scanner name (with link if successful)
        if status == "success" and "html_file" in scanner:
            html += f'<td><a href="{scanner["html_file"]}">{scanner["name"]}</a></td>'
        else:
            html += f'<td>{scanner["name"]}</td>'

        # Description
        html += f'<td>{scanner.get("description", "")}</td>'

        # Status
        if status == "success":
            html += '<td style="color: #27ae60;">✓ Success</td>'
        elif status == "no_results":
            html += '<td class="status-no-data">⚠ No Data</td>'
        else:  # error/failed
            html += '<td class="status-error">✗ Failed</td>'

        # Total symbols
        total_symbols = scanner.get("total_symbols", 0)
        html += f'<td data-value="{total_symbols}">{total_symbols if total_symbols > 0 else "-"}</td>'

        # Overall cumulative %
        if status == "success" and scanner.get("overall_cum_pct") is not None:
            cum_pct = scanner["overall_cum_pct"]
            color_class = "positive" if cum_pct >= 0 else "negative"
            html += f'<td class="{color_class}" data-value="{cum_pct}">{cum_pct:+.2f}%</td>'
        else:
            error_msg = scanner.get("error", "N/A")
            html += f'<td data-value="0" title="{error_msg}">-</td>'

        html += '</tr>'

    html += """
      </tbody>
      </table>
      </body>
      </html>
    """
    return html

def generate_scanner_html_page(analyzer, scanner_name):
    table_data = analyzer.get_table_data()
    day_names = analyzer.get_trading_day_names()
    trading_dates_display = [dt for dt in analyzer.trading_dates if dt != analyzer.scan_date]

    # Sort table data by cumulative % descending, keep Consolidated at end
    consolidated_row = None
    data_rows = []
    for row in table_data:
        if row['symbol'] == 'Consolidated':
            consolidated_row = row
        else:
            data_rows.append(row)
    data_rows.sort(key=lambda x: x['cum_pct'] if x['cum_pct'] is not None else float('-inf'), reverse=True)
    table_data = data_rows
    if consolidated_row:
        table_data.append(consolidated_row)

    # Calculate overall performance
    overall_cum_pct = consolidated_row['cum_pct'] if consolidated_row and consolidated_row['cum_pct'] is not None else 0
    overall_color = '#27ae60' if overall_cum_pct >= 0 else '#e74c3c'

    html = f"""
    <html>
    <head>
    <title>Scanner Report - {scanner_name}</title>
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
    .controls {{
        margin: 15px 0;
        padding: 15px;
        background: white;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    .controls button {{
        padding: 8px 16px;
        margin-right: 10px;
        background: #3498db;
        color: white;
        border: none;
        border-radius: 5px;
        cursor: pointer;
        font-size: 14px;
    }}
    .controls button:hover {{
        background: #2980b9;
    }}
    table {{
        border-collapse: collapse;
        width: 100%;
        background: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-radius: 8px;
        overflow: hidden;
    }}
    th, td {{
        border: 1px solid #ddd;
        padding: 10px 8px;
        text-align: center;
    }}
    th {{
        background-color: #34495e;
        color: white;
        cursor: pointer;
        font-weight: 600;
        font-size: 13px;
    }}
    th:hover {{
        background-color: #2c3e50;
    }}
    th.symbol, td.symbol {{
        text-align: left;
        padding-left: 15px;
    }}
    tr:hover {{
        background-color: #f1f1f1;
    }}
    .positive {{ color: #27ae60; font-weight: 600; }}
    .negative {{ color: #e74c3c; font-weight: 600; }}
    .consolidated {{
        background: #ecf0f1;
        font-weight: 700;
        border-top: 2px solid #34495e;
    }}
    .day-name {{
        font-size: 11px;
        color: #ecf0f1;
        display: block;
        font-weight: 400;
    }}
    .symbol-link {{
        color: #2c3e50;
        text-decoration: none;
        font-weight: 600;
    }}
    .symbol-link:hover {{
        color: #3498db;
        text-decoration: underline;
    }}
    .checkbox-col {{
        width: 40px;
        text-align: center;
    }}
    input[type="checkbox"] {{
        cursor: pointer;
        width: 16px;
        height: 16px;
    }}
    </style>
    <script>
    function sortTable(n) {{
      var table, rows, switching, i, x, y, shouldSwitch, dir, switchcount = 0;
      table = document.getElementById("scannerTable");
      switching = true;
      dir = "asc";
      while (switching) {{
        switching = false;
        rows = table.rows;
        var consolidatedRow = null;
        var regularRows = [];

        // Separate consolidated row
        for (i = 1; i < rows.length; i++) {{
          if (rows[i].classList.contains('consolidated')) {{
            consolidatedRow = rows[i];
          }} else {{
            regularRows.push(rows[i]);
          }}
        }}

        for (i = 0; i < (regularRows.length - 1); i++) {{
          shouldSwitch = false;
          x = regularRows[i].getElementsByTagName("TD")[n];
          y = regularRows[i + 1].getElementsByTagName("TD")[n];

          var xVal = x.getAttribute('data-value') || x.innerHTML;
          var yVal = y.getAttribute('data-value') || y.innerHTML;

          // Try numeric comparison first
          var xNum = parseFloat(xVal);
          var yNum = parseFloat(yVal);

          if (!isNaN(xNum) && !isNaN(yNum)) {{
            if (dir == "asc") {{
              if (xNum > yNum) {{
                shouldSwitch = true;
                break;
              }}
            }} else {{
              if (xNum < yNum) {{
                shouldSwitch = true;
                break;
              }}
            }}
          }} else {{
            // String comparison
            if (dir == "asc") {{
              if (xVal.toLowerCase() > yVal.toLowerCase()) {{
                shouldSwitch = true;
                break;
              }}
            }} else {{
              if (xVal.toLowerCase() < yVal.toLowerCase()) {{
                shouldSwitch = true;
                break;
              }}
            }}
          }}
        }}

        if (shouldSwitch) {{
          var temp = regularRows[i];
          regularRows[i] = regularRows[i + 1];
          regularRows[i + 1] = temp;
          switching = true;
          switchcount ++;
        }} else {{
          if (switchcount == 0 && dir == "asc") {{
            dir = "desc";
            switching = true;
          }}
        }}
      }}

      // Rebuild table body
      var tbody = table.getElementsByTagName('tbody')[0];
      tbody.innerHTML = '';
      for (i = 0; i < regularRows.length; i++) {{
        tbody.appendChild(regularRows[i]);
      }}
      if (consolidatedRow) {{
        tbody.appendChild(consolidatedRow);
      }}
    }}

    function toggleSelectAll() {{
      var checkboxes = document.querySelectorAll('input[name="symbolCheck"]:not([disabled])');
      var selectAllCheckbox = document.getElementById('selectAll');
      checkboxes.forEach(function(checkbox) {{
        checkbox.checked = selectAllCheckbox.checked;
      }});
    }}

    function copySelectedSymbols() {{
      var checkboxes = document.querySelectorAll('input[name="symbolCheck"]:checked');
      var symbols = [];
      checkboxes.forEach(function(checkbox) {{
        var symbol = checkbox.getAttribute('data-symbol');
        if (symbol) {{
          symbols.push(symbol);
        }}
      }});

      if (symbols.length === 0) {{
        alert('No symbols selected!');
        return;
      }}

      var symbolsText = symbols.join(',');

      // Copy to clipboard
      navigator.clipboard.writeText(symbolsText).then(function() {{
        alert('Copied ' + symbols.length + ' symbols to clipboard!\\n\\n' + symbolsText);
      }}, function(err) {{
        // Fallback for older browsers
        var textArea = document.createElement("textarea");
        textArea.value = symbolsText;
        textArea.style.position = "fixed";
        textArea.style.top = 0;
        textArea.style.left = 0;
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        try {{
          document.execCommand('copy');
          alert('Copied ' + symbols.length + ' symbols to clipboard!\\n\\n' + symbolsText);
        }} catch (err) {{
          alert('Failed to copy: ' + err);
        }}
        document.body.removeChild(textArea);
      }});
    }}
    </script>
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

    <div class="controls">
        <button onclick="copySelectedSymbols()">📋 Copy Selected Symbols</button>
        <span style="color: #7f8c8d; font-size: 13px;">Select symbols below and click to copy comma-separated list for TradingView</span>
    </div>

    <table id="scannerTable">
    <thead>
      <tr>
        <th class="checkbox-col"><input type="checkbox" id="selectAll" onclick="toggleSelectAll()" title="Select All"></th>
        <th class="symbol" onclick="sortTable(1)">Symbol</th>
        <th onclick="sortTable(2)">{analyzer.scan_date}<br><span class="day-name">Closing Price</span></th>
    """

    col_index = 3
    for i, dt in enumerate(trading_dates_display):
        day_name = day_names[i] if i < len(day_names) else ''
        html += f'<th onclick="sortTable({col_index})">{dt}<br><span class="day-name">{day_name}</span></th>'
        col_index += 1

    html += f"""
        <th onclick="sortTable({col_index})">{analyzer.trading_dates[-1]}<br><span class="day-name">Latest Close</span></th>
        <th onclick="sortTable({col_index + 1})">Cumulative<br><span class="day-name">% Change</span></th>
      </tr>
    </thead>
    <tbody>
    """

    for row in table_data:
        is_consolidated = row['symbol'] == 'Consolidated'
        row_class = ' class="consolidated"' if is_consolidated else ''
        symbol = row['symbol']

        html += f'<tr{row_class}>'

        # Checkbox column
        if is_consolidated:
            html += '<td class="checkbox-col"></td>'
        else:
            html += f'<td class="checkbox-col"><input type="checkbox" name="symbolCheck" data-symbol="{symbol}"></td>'

        # Symbol column with TradingView link
        if is_consolidated:
            html += f'<td class="symbol"><b>{symbol}</b></td>'
        else:
            tv_url = f"https://www.tradingview.com/chart/?symbol=NSE%3A{symbol}"
            html += f'<td class="symbol"><a href="{tv_url}" target="_blank" class="symbol-link">{symbol}</a></td>'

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
      </body>
      </html>
    """
    return html