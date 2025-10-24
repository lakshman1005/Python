# Quick Start Guide

Get up and running with Chartink Scanner Analyzer in 5 minutes!

## ⚡ 5-Minute Setup

### Step 1: Install (2 minutes)

```bash
# Navigate to project directory
cd /path/to/Python

# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Get Your Scan Clause (1 minute)

1. Open your scanner on [Chartink](https://chartink.com/)
2. Press **F12** → **Network** tab
3. Click **Backtest** button
4. Find POST to `/backtest/process`
5. Copy the `scan_clause` value

### Step 3: Create Config (1 minute)

Create `my_scanner.json`:

```json
{
  "scan_url": "https://chartink.com/screener/YOUR-SCANNER-NAME",
  "scan_condition": {
    "scan_clause": "PASTE_YOUR_SCAN_CLAUSE_HERE"
  },
  "min_days_back": 5
}
```

### Step 4: Run It (30 seconds)

```bash
python display_results.py --config my_scanner.json
```

### Step 5: View Results (30 seconds)

```bash
open ~/Downloads/scanner_report.html
```

Done! 🎉

---

## 📊 Multi-Scanner Quick Start

Want to analyze multiple scanners at once? Use `scan_config-multi.json`:

```json
{
  "scans": [
    {
      "name": "My First Scanner",
      "description": "Description here",
      "url": "https://chartink.com/screener/scanner-1",
      "scan_clause": "YOUR_CLAUSE_HERE"
    },
    {
      "name": "My Second Scanner",
      "description": "Description here",
      "url": "https://chartink.com/screener/scanner-2",
      "scan_clause": "YOUR_CLAUSE_HERE"
    }
  ],
  "settings": {
    "min_days_back": 5
  }
}
```

Run all scanners:

```bash
python multi_scanner_runner.py --config scan_config-multi.json
```

View summary:

```bash
open ~/Downloads/multi_scanner_summary.html
```

---

## 💡 Key Features at a Glance

### In Scanner Reports:

✅ **Click symbols** → Opens TradingView chart
✅ **Select checkboxes** → Copy symbols for watchlist
✅ **Click column headers** → Sort data
✅ **Daily % changes** → See day-by-day performance
✅ **Cumulative %** → Overall return from scan date

### In Summary Dashboard:

✅ **Scan run date** → When analysis was performed
✅ **Status for each scanner** → Success/No Data/Failed
✅ **Click scanner names** → Opens detailed report
✅ **Sort by performance** → Find best scanners

---

## 🎯 Common Commands

```bash
# Run with different lookback period
python display_results.py --config my_scanner.json --min-days-back 10

# Run specific scanners only
python multi_scanner_runner.py --config scan_config-multi.json \
  --scanners "Scanner 1" "Scanner 2"

# List available scanners
python multi_scanner_runner.py --config scan_config-multi.json --list

# Debug mode
python display_results.py --config my_scanner.json --verbose
```

---

## 🐛 Quick Troubleshooting

**Q: Scanner returns 0 symbols?**
```bash
# Try increasing min_days_back
python display_results.py --config my_scanner.json --min-days-back 15
```

**Q: Module not found errors?**
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

**Q: Want to see what's happening?**
```bash
python display_results.py --config my_scanner.json --verbose
```

---

## 📚 Next Steps

- Read [README.md](README.md) for complete documentation
- Check [USAGE_GUIDE.md](USAGE_GUIDE.md) for detailed examples
- Review [CHANGELOG.md](CHANGELOG.md) for recent changes

---

**Ready to analyze? Happy trading! 📈**
