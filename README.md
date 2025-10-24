# Chartink Scanner Analyzer

A comprehensive Python tool for backtesting Chartink stock scanners on historical data with IST timezone support. Analyze scanner performance by tracking stock price changes from the scan date to present with beautiful, interactive HTML reports.

## 🎯 Key Features

### Core Functionality
- ✅ **Backtest Chartink Scanners** - Test scanner performance on historical data
- ✅ **Multi-Scanner Support** - Analyze multiple scanners in a single run
- ✅ **IST Timezone Handling** - Strict IST timezone management to avoid date/time mismatches
- ✅ **Configurable Lookback** - Flexible `min_days_back` parameter
- ✅ **Daily & Cumulative Returns** - Track both day-to-day and overall performance

### Interactive HTML Reports
- 📊 **Beautiful Design** - Modern, responsive HTML reports with professional styling
- 📈 **Daily % Changes** - See each day's percentage change clearly
- 📉 **Cumulative Performance** - Overall return from scan date to present
- 🔗 **TradingView Integration** - Click symbols to open charts in TradingView
- ☑️ **Symbol Selection** - Select multiple symbols and copy to clipboard for watchlists
- 🎨 **Color-Coded Returns** - Green for gains, red for losses
- 🔄 **Sortable Columns** - Click any column header to sort
- 📑 **Multi-Scanner Summary** - Dashboard showing all scanner results with status

### Advanced Features
- 🔄 **Retry Logic** - Automatic retries for API failures
- ⚠️ **Error Handling** - Comprehensive error handling with detailed messages
- 📝 **Detailed Logging** - Extensive logging for debugging
- ✅ **Data Validation** - Validates all inputs and API responses
- 🎯 **Consistent Filenames** - No timestamp clutter in output directory

## 📦 Installation

### 1. Clone or Download Repository

```bash
git clone <repository-url>
cd Python
```

### 2. Create Virtual Environment (Recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required packages:**
- `requests>=2.31.0` - HTTP requests
- `beautifulsoup4>=4.12.0` - HTML parsing
- `pytz>=2023.3` - Timezone handling
- `yfinance>=0.2.28` - Yahoo Finance data
- `lxml>=4.9.3` - XML/HTML parsing

## 🚀 Quick Start

### Single Scanner Analysis

1. **Create Configuration File**

Create `my_scanner_config.json`:

```json
{
  "scan_url": "https://chartink.com/screener/your-scanner-name",
  "scan_condition": {
    "scan_clause": "YOUR_SCAN_CLAUSE_HERE"
  },
  "min_days_back": 5,
  "scanner_name": "My Scanner"
}
```

2. **Run Analysis**

```bash
python display_results.py --config my_scanner_config.json
```

3. **View Report**

Open `~/Downloads/scanner_report.html` in your browser.

### Multi-Scanner Analysis

1. **Create Multi-Scanner Configuration**

Create or edit `scan_config-multi.json`:

```json
{
  "scans": [
    {
      "name": "Scanner 1",
      "description": "First scanner description",
      "url": "https://chartink.com/screener/scanner-1",
      "scan_clause": "( {cash} ( ... ) )"
    },
    {
      "name": "Scanner 2",
      "description": "Second scanner description",
      "url": "https://chartink.com/screener/scanner-2",
      "scan_clause": "( {cash} ( ... ) )"
    }
  ],
  "settings": {
    "min_days_back": 5,
    "output_directory": "Downloads"
  }
}
```

2. **Run All Scanners**

```bash
python multi_scanner_runner.py --config scan_config-multi.json
```

3. **View Results**

- Summary: `~/Downloads/multi_scanner_summary.html`
- Individual reports: `~/Downloads/scanner_report_<scanner_name>.html`

## 📖 How to Get Your Scan Clause

1. Open your scanner on Chartink website
2. Open browser Developer Tools (F12)
3. Go to the **Network** tab
4. Click **"Backtest"** button on Chartink
5. Find the POST request to `backtest/process`
6. In the request payload, copy the `scan_clause` value
7. Paste it into your configuration file

**Important:** For custom indicators, make sure to include the full clause with `{custom_indicator_XXXXX_start}` markers.

## 🎮 Usage Examples

### Single Scanner

```bash
# Basic usage
python display_results.py --config scan_config.json

# Override min_days_back
python display_results.py --config scan_config.json --min-days-back 10

# Specify output location
python display_results.py --config scan_config.json --output custom_report.html

# Enable verbose logging
python display_results.py --config scan_config.json --verbose

# Using inline configuration (without config file)
python display_results.py \
  --scan-url "https://chartink.com/screener/my-scanner" \
  --scan-clause "( {cash} ( latest close > 100 ) )" \
  --min-days-back 5
```

### Multi-Scanner

```bash
# Run all scanners
python multi_scanner_runner.py --config scan_config-multi.json

# Run specific scanners only
python multi_scanner_runner.py --config scan_config-multi.json \
  --scanners "ICT PO3 Bullish-DTH" "UAT BOT by AI"

# Override min_days_back for all scanners
python multi_scanner_runner.py --config scan_config-multi.json --min-days-back 10

# Custom output directory
python multi_scanner_runner.py --config scan_config-multi.json \
  --output-dir ./my_reports

# List available scanners
python multi_scanner_runner.py --config scan_config-multi.json --list

# Verbose mode for debugging
python multi_scanner_runner.py --config scan_config-multi.json --verbose
```

## 📊 HTML Report Features

### Individual Scanner Reports

Each scanner report includes:

1. **Header Section**
   - Scanner name and URL
   - Scan date (IST)
   - Total symbols found
   - Analysis period
   - Overall performance metric

2. **Symbol Selection**
   - Checkbox for each symbol
   - "Select All" checkbox in header
   - Copy button to get comma-separated list for TradingView watchlists

3. **Data Table**
   - Symbol names with TradingView links
   - Scan date closing price
   - **Daily % changes** for each trading day
   - Latest closing price
   - **Cumulative % change** (final column)
   - Consolidated row with averages
   - Click any column header to sort

4. **Color Coding**
   - 🟢 Green for positive returns
   - 🔴 Red for negative returns

### Multi-Scanner Summary

The summary dashboard shows:

1. **Overview**
   - Scan run date and time (IST)
   - Total scanners processed
   - Status for each scanner

2. **Scanner Table**
   - Scanner name (clickable to detailed report)
   - Description
   - Status: ✓ Success, ⚠ No Data, or ✗ Failed
   - Total symbols found
   - Overall cumulative % return
   - Failed/no data scanners shown with error messages

3. **Interactive Features**
   - Sortable by any column
   - Color-coded returns
   - Hover tooltips for errors

## ⚙️ Configuration Reference

### Single Scanner Configuration

```json
{
  "scan_url": "https://chartink.com/screener/scanner-name",
  "scan_condition": {
    "scan_clause": "( {cash} ( ... ) )"
  },
  "min_days_back": 5,
  "scanner_name": "Optional Scanner Display Name"
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `scan_url` | string | Yes | URL of your Chartink scanner |
| `scan_condition` | object | Yes | Object containing `scan_clause` |
| `scan_clause` | string | Yes | Chartink scan criteria from Network tab |
| `min_days_back` | integer | No | Minimum calendar days to look back (default: 5) |
| `scanner_name` | string | No | Display name for the scanner |

### Multi-Scanner Configuration

```json
{
  "scans": [
    {
      "name": "Scanner Name",
      "description": "Scanner description",
      "url": "https://chartink.com/screener/scanner-name",
      "scan_clause": "( {cash} ( ... ) )",
      "min_days_back": 5
    }
  ],
  "settings": {
    "min_days_back": 5,
    "output_directory": "Downloads"
  }
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `scans` | array | Yes | Array of scanner configurations |
| `name` | string | Yes | Scanner display name |
| `description` | string | No | Scanner description |
| `url` | string | Yes | Chartink scanner URL |
| `scan_clause` | string | Yes | Scan criteria from Network tab |
| `min_days_back` | integer | No | Override global setting per scanner |
| `settings.min_days_back` | integer | No | Default min_days_back (default: 5) |
| `settings.output_directory` | string | No | Output folder name (default: "Downloads") |

## 🏗️ Architecture

### Core Components

1. **`scanner_analyzer.py`** - Main analyzer class
   - Extracts scan results from Chartink API with CSRF handling
   - Fetches historical price data from Yahoo Finance
   - Calculates daily and cumulative returns
   - Handles IST timezone conversions
   - Implements retry logic and error handling
   - Progress tracking for long operations

2. **`display_results.py`** - Single scanner CLI
   - Command-line interface for single scanner
   - JSON configuration loading
   - HTML report generation
   - Error handling and user feedback

3. **`multi_scanner_runner.py`** - Multi-scanner CLI
   - Process multiple scanners from single config
   - Generate summary dashboard
   - Scanner filtering and selection
   - Parallel-friendly execution
   - Comprehensive error reporting

4. **`display_results_v2.py`** - HTML generation
   - Scanner report HTML generation
   - Summary page HTML generation
   - Interactive features (sorting, selection, copy)
   - TradingView integration
   - Beautiful styling with color coding

### File Structure

```
.
├── scanner_analyzer.py          # Core analyzer logic
├── display_results.py            # Single scanner CLI
├── multi_scanner_runner.py       # Multi-scanner CLI
├── display_results_v2.py         # HTML generation
├── scan_config-multi.json        # Multi-scanner configuration
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── USAGE_GUIDE.md               # Detailed usage guide
├── CHANGELOG.md                 # Change history
└── Downloads/                    # Default output directory
    ├── multi_scanner_summary.html
    ├── scanner_report_*.html
    └── multi_scanner_summary.json
```

## 🔍 Understanding min_days_back

`min_days_back` specifies the **minimum number of calendar days** to look back:

- `min_days_back=5`: Looks for scan results from 5 calendar days ago
- The tool finds the **closest trading date** to that target date
- Trading days exclude weekends and market holidays

**Example:**
- Today: October 24, 2025 (Friday)
- `min_days_back=5`: Target is October 19, 2025 (Sunday)
- Result: Uses October 20, 2025 (Monday) - the closest trading day

**Why this matters:**
- Allows you to backtest scanner performance over specific periods
- Ensures consistent historical analysis
- Accounts for market closures automatically

## 🕐 Timezone Handling

The tool strictly uses **IST (Asia/Kolkata)** timezone:

- ✅ Chartink timestamps converted from UTC to IST
- ✅ All date comparisons done in IST
- ✅ Yahoo Finance data normalized to IST
- ✅ Date calculations respect IST boundaries

This ensures consistency between Chartink data (IST) and Yahoo Finance data.

## 🐛 Troubleshooting

### Common Issues

1. **"No scan results found at least X days back"**
   - Solution: Increase `min_days_back` value
   - Check if scanner has historical data on Chartink
   - Verify `scan_clause` is correct (check Network tab)

2. **"419 CSRF Error"**
   - Solution: This should be handled automatically
   - If persistent, check if Chartink website structure changed
   - Verify scanner URL is accessible in browser

3. **"No data available for symbol XXX"**
   - Symbol may be delisted, suspended, or new listing
   - Yahoo Finance may not have data for that symbol
   - Check symbol format (should be NSE symbol without .NS suffix)

4. **Module Import Errors**
   - Solution: Activate virtual environment: `source .venv/bin/activate`
   - Reinstall requirements: `pip install -r requirements.txt`
   - Check Python version: `python --version` (should be 3.7+)

5. **Scanner Shows 0 Symbols**
   - Scanner may not have triggered on that date
   - Try increasing `min_days_back` to find earlier results
   - Verify scan clause is correctly formatted

### Debug Mode

Enable verbose logging to see detailed information:

```bash
python multi_scanner_runner.py --config scan_config-multi.json --verbose
```

This shows:
- API requests and responses
- Date/time conversions and calculations
- Price data fetching progress
- Symbol-by-symbol processing
- Detailed error messages and stack traces

## 📈 Performance Tips

- **Batch Processing**: Use multi-scanner runner instead of running single scanner multiple times
- **Network**: Fetching price data for many symbols can take time due to Yahoo Finance rate limits
- **Min Days Back**: Larger `min_days_back` values don't significantly impact performance
- **Parallel Processing**: Multi-scanner runner processes scanners sequentially but efficiently

## 🔮 Future Enhancements

Potential improvements:
1. ✅ ~~Multi-scanner support~~ (Completed)
2. ✅ ~~TradingView integration~~ (Completed)
3. ✅ ~~Symbol selection and clipboard copy~~ (Completed)
4. ⏳ Export to CSV/Excel formats
5. ⏳ Support for BSE and other exchanges
6. ⏳ Caching layer for API responses
7. ⏳ Email/notification system for scheduled runs
8. ⏳ Database storage for historical results

## 📄 License

This is a personal project for analyzing Chartink scanners. Use at your own risk.

**Important:** This tool uses:
- Chartink backtest API
- Yahoo Finance data via yfinance library

Ensure you comply with their respective terms of service.

## 🤝 Support

For help:
1. Check this README and USAGE_GUIDE.md
2. Review the troubleshooting section above
3. Enable verbose mode (`--verbose`) for detailed logs
4. Check CHANGELOG.md for recent changes
5. Review generated HTML reports for data quality

## 📝 Credits

- **Chartink** - Scanner platform and backtest API
- **Yahoo Finance** - Historical stock price data
- **yfinance** - Python library for Yahoo Finance access
- **TradingView** - Charting integration

---

**Happy Trading! Remember:** Past performance does not guarantee future results. Always do your own research before making investment decisions.
