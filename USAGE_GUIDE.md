# Chartink Scanner Analyzer - Usage Guide

Comprehensive guide for using the Chartink Scanner Analyzer tool.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Single Scanner Analysis](#single-scanner-analysis)
3. [Multi-Scanner Analysis](#multi-scanner-analysis)
4. [HTML Report Features](#html-report-features)
5. [Configuration Guide](#configuration-guide)
6. [Command-Line Reference](#command-line-reference)
7. [Tips & Best Practices](#tips--best-practices)
8. [Common Workflows](#common-workflows)

---

## Getting Started

### Prerequisites

- Python 3.7 or higher
- Internet connection for API access
- Web browser to view HTML reports

### Installation

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Verify Installation

```bash
# Check if all modules are importable
python3 -c "import scanner_analyzer; print('✓ Installation successful!')"
```

---

## Single Scanner Analysis

### Basic Usage

```bash
python display_results.py --config my_scanner.json
```

### Creating a Scanner Configuration

**Step 1:** Create `my_scanner.json`:

```json
{
  "scan_url": "https://chartink.com/screener/my-awesome-scanner",
  "scan_condition": {
    "scan_clause": "( {cash} ( latest close > latest sma( latest close , 20 ) ) )"
  },
  "min_days_back": 5,
  "scanner_name": "My Awesome Scanner"
}
```

**Step 2:** Get your scan clause from Chartink:

1. Open your scanner on Chartink
2. Press F12 to open Developer Tools
3. Go to **Network** tab
4. Click **Backtest** button on Chartink
5. Find the POST request to `/backtest/process`
6. Copy the `scan_clause` from the request payload
7. Paste into your JSON config

**Step 3:** Run the analyzer:

```bash
python display_results.py --config my_scanner.json
```

**Step 4:** Open the report:

```bash
# On macOS
open ~/Downloads/scanner_report.html

# On Linux
xdg-open ~/Downloads/scanner_report.html

# On Windows
start %USERPROFILE%\Downloads\scanner_report.html
```

### Command-Line Options

```bash
# Override min_days_back
python display_results.py --config my_scanner.json --min-days-back 10

# Custom output location
python display_results.py --config my_scanner.json --output ~/Desktop/report.html

# Verbose logging for debugging
python display_results.py --config my_scanner.json --verbose

# Specify scanner name
python display_results.py --config my_scanner.json --scanner-name "My Custom Name"
```

### Without Configuration File

```bash
python display_results.py \
  --scan-url "https://chartink.com/screener/my-scanner" \
  --scan-clause "( {cash} ( latest close > 100 ) )" \
  --min-days-back 5 \
  --scanner-name "Quick Test"
```

---

## Multi-Scanner Analysis

### Basic Multi-Scanner Usage

```bash
python multi_scanner_runner.py --config scan_config-multi.json
```

### Creating Multi-Scanner Configuration

Create `scan_config-multi.json`:

```json
{
  "scans": [
    {
      "name": "Bullish Momentum",
      "description": "Stocks with strong bullish momentum",
      "url": "https://chartink.com/screener/bullish-momentum",
      "scan_clause": "( {cash} ( latest close > latest sma( latest close , 20 ) and latest rsi( 14 ) > 60 ) )"
    },
    {
      "name": "Breakout Candidates",
      "description": "Stocks near 52-week high",
      "url": "https://chartink.com/screener/breakout-candidates",
      "scan_clause": "( {cash} ( latest close > latest max( 52 week, latest high ) * 0.95 ) )",
      "min_days_back": 7
    },
    {
      "name": "Value Picks",
      "description": "Undervalued stocks with good fundamentals",
      "url": "https://chartink.com/screener/value-picks",
      "scan_clause": "( {cash} ( market cap > 1000 and latest close < latest sma( latest close , 200 ) ) )"
    }
  ],
  "settings": {
    "min_days_back": 5,
    "output_directory": "Downloads"
  }
}
```

### Multi-Scanner Commands

```bash
# Run all scanners
python multi_scanner_runner.py --config scan_config-multi.json

# List available scanners
python multi_scanner_runner.py --config scan_config-multi.json --list

# Run specific scanners only
python multi_scanner_runner.py --config scan_config-multi.json \
  --scanners "Bullish Momentum" "Breakout Candidates"

# Override min_days_back for all
python multi_scanner_runner.py --config scan_config-multi.json --min-days-back 10

# Custom output directory
python multi_scanner_runner.py --config scan_config-multi.json \
  --output-dir ~/scanner_results

# Verbose mode
python multi_scanner_runner.py --config scan_config-multi.json --verbose
```

### Output Files

Multi-scanner run creates:

```
~/Downloads/
├── multi_scanner_summary.html        # Dashboard with all scanners
├── multi_scanner_summary.json        # JSON data
├── scanner_report_bullish_momentum.html
├── scanner_report_breakout_candidates.html
└── scanner_report_value_picks.html
```

---

## HTML Report Features

### Individual Scanner Reports

#### 1. Symbol Selection & TradingView Integration

**Select Symbols:**
- Click checkboxes next to symbols you're interested in
- Click checkbox in header to select all symbols
- Click "📋 Copy Selected Symbols" button
- Paste into TradingView watchlist (comma-separated format)

**Open Charts:**
- Click any symbol name to open its chart in TradingView
- Opens in new tab showing NSE:SYMBOL

#### 2. Sorting Data

- Click any column header to sort
- Click again to reverse sort order
- Symbol column sorts alphabetically
- All other columns sort numerically
- Consolidated row always stays at bottom

#### 3. Understanding the Columns

| Column | Description |
|--------|-------------|
| **Checkbox** | Select symbol for copying to clipboard |
| **Symbol** | Stock symbol (clickable TradingView link) |
| **Scan Date Close** | Closing price on scan date |
| **Daily % Columns** | Day-over-day percentage change for each trading day |
| **Latest Close** | Most recent closing price |
| **Cumulative %** | Total percentage change from scan date to latest |

#### 4. Color Coding

- 🟢 **Green**: Positive returns (gains)
- 🔴 **Red**: Negative returns (losses)
- **Bold**: Consolidated (average) row

### Multi-Scanner Summary Dashboard

#### What It Shows

- **Scan Run Date**: When the analysis was performed (IST)
- **Total Scanners**: Number of scanners processed
- **Scanner Table**: All scanners with their performance

#### Status Indicators

- ✓ **Success**: Scanner ran successfully with results
- ⚠ **No Data**: Scanner didn't find any stocks on that date
- ✗ **Failed**: Scanner encountered an error

#### Interactive Features

- Click scanner name to open detailed report
- Click column headers to sort
- Hover over failed scanners to see error message
- Color-coded performance (green/red)

---

## Configuration Guide

### Single Scanner Configuration

```json
{
  "scan_url": "string (required)",
  "scan_condition": {
    "scan_clause": "string (required)"
  },
  "min_days_back": "integer (optional, default: 5)",
  "scanner_name": "string (optional)"
}
```

**Parameters:**

- **scan_url**: Full URL to your Chartink scanner
- **scan_clause**: Scan criteria from Network tab (include custom indicators!)
- **min_days_back**: How many calendar days back to look for scan results
- **scanner_name**: Friendly name shown in report (auto-detected from URL if not provided)

### Multi-Scanner Configuration

```json
{
  "scans": [
    {
      "name": "string (required)",
      "description": "string (optional)",
      "url": "string (required)",
      "scan_clause": "string (required)",
      "min_days_back": "integer (optional)"
    }
  ],
  "settings": {
    "min_days_back": "integer (optional, default: 5)",
    "output_directory": "string (optional, default: Downloads)"
  }
}
```

**Parameters:**

- **scans**: Array of scanner configurations
  - **name**: Display name (used in reports and filenames)
  - **description**: Brief description (shown in summary)
  - **url**: Chartink scanner URL
  - **scan_clause**: Scan criteria from Network tab
  - **min_days_back**: Override global setting for this scanner

- **settings**: Global settings
  - **min_days_back**: Default lookback period for all scanners
  - **output_directory**: Folder name under home directory (e.g., "Downloads", "Documents/Scanners")

### Custom Indicators in Scan Clauses

If your scanner uses custom indicators, ensure the scan clause includes the full marker format:

```json
"scan_clause": "( {cash} ( daily {custom_indicator_185590_start}\"1 candle ago low - 2 candles ago low\"{custom_indicator_185590_end} < 0 ) )"
```

**Important**: Don't simplify custom indicator markers - copy them exactly from the Network tab!

---

## Command-Line Reference

### display_results.py

```bash
python display_results.py [OPTIONS]

Options:
  -c, --config PATH         Path to JSON configuration file
  -d, --min-days-back INT   Override min_days_back from config
  -o, --output PATH         Output HTML file path
  -n, --scanner-name TEXT   Friendly name for the scanner
  -v, --verbose             Enable verbose logging
  --scan-url TEXT           Chartink scanner URL (alternative to --config)
  --scan-clause TEXT        Scan clause (alternative to --config)
  --help                    Show help message
```

### multi_scanner_runner.py

```bash
python multi_scanner_runner.py [OPTIONS]

Options:
  -c, --config PATH         Path to multi-scanner config (default: scan_config-multi.json)
  -s, --scanners TEXT...    Run only specific scanners by name
  -d, --min-days-back INT   Override min_days_back for all scanners
  -o, --output-dir PATH     Output directory for reports
  -v, --verbose             Enable verbose logging
  --list                    List all available scanners and exit
  --help                    Show help message
```

---

## Tips & Best Practices

### 1. Choosing min_days_back

- **min_days_back=1**: Yesterday's scan (quick test)
- **min_days_back=5**: About 1 week (recommended for weekly analysis)
- **min_days_back=10**: About 2 weeks
- **min_days_back=20**: About 1 month (good for monthly review)

### 2. Organizing Scanners

**Group by strategy:**

```json
{
  "scans": [
    {"name": "Momentum - Short Term", ...},
    {"name": "Momentum - Medium Term", ...},
    {"name": "Breakout - New Highs", ...},
    {"name": "Breakout - Base Breakout", ...},
    {"name": "Value - Oversold", ...}
  ]
}
```

### 3. File Management

**Consistent filenames mean:**
- ✅ Same file updated each run
- ✅ Bookmarks stay valid
- ✅ No clutter in Downloads folder
- ✅ Easy to find latest results

### 4. Debugging Issues

```bash
# Step 1: Test with verbose mode
python multi_scanner_runner.py --config scan_config-multi.json --verbose

# Step 2: Test single scanner first
python display_results.py --config single_scanner.json --verbose

# Step 3: Try different min_days_back
python display_results.py --config single_scanner.json --min-days-back 10

# Step 4: Check configuration syntax
python -c "import json; print(json.load(open('scan_config-multi.json')))"
```

### 5. Performance Optimization

- Run during off-market hours for faster API response
- Use multi-scanner runner instead of running scanners separately
- Group similar scanners in one config file
- Consider different min_days_back for different scanner types

---

## Common Workflows

### Workflow 1: Daily Scanner Review

```bash
# Morning routine - check yesterday's scans
python multi_scanner_runner.py --config daily_scans.json --min-days-back 1

# Review summary
open ~/Downloads/multi_scanner_summary.html

# Select interesting stocks and copy to TradingView
# Click through to detailed reports as needed
```

### Workflow 2: Weekend Analysis

```bash
# Saturday morning - review week's performance
python multi_scanner_runner.py --config weekly_scans.json --min-days-back 7

# Compare results across different timeframes
python multi_scanner_runner.py --config weekly_scans.json --min-days-back 14

# Export selections to TradingView for next week's watchlist
```

### Workflow 3: New Scanner Testing

```bash
# Step 1: Create test config
cat > test_scanner.json << EOF
{
  "scan_url": "https://chartink.com/screener/new-scanner",
  "scan_condition": {
    "scan_clause": "..."
  },
  "min_days_back": 5
}
EOF

# Step 2: Test with verbose output
python display_results.py --config test_scanner.json --verbose

# Step 3: If good, add to multi-scanner config
# Edit scan_config-multi.json and add new scanner

# Step 4: Run all scanners together
python multi_scanner_runner.py --config scan_config-multi.json
```

### Workflow 4: Monthly Performance Review

```bash
# Run all scanners with 20-day lookback
python multi_scanner_runner.py --config scan_config-multi.json --min-days-back 20

# Review which scanners performed best
# Adjust scanner settings based on results
# Archive results for future reference

# Save monthly snapshot
cp ~/Downloads/multi_scanner_summary.html ~/scanner_archives/$(date +%Y-%m)_summary.html
```

### Workflow 5: Quick Symbol Lookup

```bash
# Test a specific scanner quickly
python display_results.py \
  --scan-url "https://chartink.com/screener/my-scanner" \
  --scan-clause "( {cash} ( latest close > 100 ) )" \
  --min-days-back 3 \
  --output ~/Desktop/quick_scan.html

# Open immediately
open ~/Desktop/quick_scan.html
```

---

## Advanced Usage

### Scheduling with Cron (Linux/macOS)

```bash
# Edit crontab
crontab -e

# Add line to run daily at 6 PM
0 18 * * * cd /path/to/Python && /path/to/Python/.venv/bin/python multi_scanner_runner.py --config scan_config-multi.json
```

### Scheduling with Task Scheduler (Windows)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., daily at 6 PM)
4. Action: Start a program
5. Program: `C:\path\to\Python\.venv\Scripts\python.exe`
6. Arguments: `multi_scanner_runner.py --config scan_config-multi.json`
7. Start in: `C:\path\to\Python`

### Custom Output Locations

```bash
# Organize by date
python multi_scanner_runner.py \
  --config scan_config-multi.json \
  --output-dir ~/scanner_results/$(date +%Y-%m-%d)

# Organize by strategy
python multi_scanner_runner.py \
  --config momentum_scans.json \
  --output-dir ~/scanner_results/momentum

python multi_scanner_runner.py \
  --config breakout_scans.json \
  --output-dir ~/scanner_results/breakouts
```

---

## Troubleshooting

### Issue: Scanner returns 0 symbols

**Solution:**
```bash
# Try increasing min_days_back
python display_results.py --config my_scanner.json --min-days-back 15

# Check if scanner has historical data on Chartink website
# Verify scan_clause is correct in Network tab
```

### Issue: Some symbols have no data

**Possible causes:**
- Symbol delisted or suspended
- New listing (not enough history)
- Yahoo Finance doesn't have data

**Solution**: This is normal - report will show "-" for missing data.

### Issue: Module not found errors

**Solution:**
```bash
# Activate virtual environment
source .venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

### Issue: Report not opening

**Solution:**
```bash
# Check file was created
ls -lh ~/Downloads/multi_scanner_summary.html

# Open manually
open ~/Downloads/multi_scanner_summary.html  # macOS
xdg-open ~/Downloads/multi_scanner_summary.html  # Linux
start %USERPROFILE%\Downloads\multi_scanner_summary.html  # Windows
```

---

## Getting Help

1. **Check README.md** for overview and installation
2. **Check CHANGELOG.md** for recent changes
3. **Use --verbose flag** for detailed logging
4. **Review generated reports** for data quality issues
5. **Test with single scanner first** before using multi-scanner

---

**Happy Analyzing! May your scanners find profitable opportunities! 📈**
