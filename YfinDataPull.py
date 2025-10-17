try:
    import yfinance as yf
except ImportError:
    print("Error: yfinance is not installed. Install it with: pip install yfinance")
    exit(1)
import pandas as pd
from datetime import datetime
try:
    import pytz
except ImportError:
    print("Error: pytz is not installed. Install it with: pip install pytz")
    exit(1)

scan_date = "2025-10-13"  # IST trading date
symbols = ["ADVENZYMES", "LUMAXTECH", "SAREGAMA", "TATACHEM"]
suffix = ".NS"

def get_close(symbol, scan_date):
    ticker = yf.Ticker(symbol + suffix)
    # Get only 1 month of data
    hist = ticker.history(period="1mo")
    if hist.empty:
        print(f"Error for {symbol}: No data returned.")
        return None, None, None
    # Convert all price dates to IST and date-only string
    hist.index = hist.index.tz_convert("Asia/Kolkata") if hist.index.tz is not None else hist.index.tz_localize("Asia/Kolkata")
    hist['date_str'] = hist.index.strftime('%Y-%m-%d')
    # Find price for scan date (which is always a trading date in IST from Chartink)
    match = hist[hist['date_str'] == scan_date]
    if match.empty:
        # Use closest previous trading day in IST if exact date not present
        matches = hist[hist['date_str'] < scan_date]
        if matches.empty:
            row = hist.iloc[0]
        else:
            row = matches.iloc[-1]
        scan_used = row['date_str']
        scan_close = row['Close']
    else:
        row = match.iloc[0]
        scan_used = row['date_str']
        scan_close = row['Close']
    # Latest available close (last row)
    latest_close = hist['Close'].iloc[-1]
    return scan_close, latest_close, scan_used

results = []
for sym in symbols:
    scan_close, latest_close, used_date = get_close(sym, scan_date)
    if scan_close is not None and latest_close is not None and scan_close > 0:
        pct_change = ((latest_close - scan_close) / scan_close) * 100
        results.append({
            "symbol": sym,
            "scan_close": scan_close,
            "scan_date": used_date,
            "latest_close": latest_close,
            "pct_change": pct_change
        })

results = sorted(results, key=lambda x: -x["pct_change"])

print(f"Results from scan date {scan_date} to today (using IST trading date):")
for r in results:
    print(f"{r['symbol']}: Scan {r['scan_date']} Close={r['scan_close']:.2f}, Latest={r['latest_close']:.2f}, Change={r['pct_change']:.2f}%")

if results:
    avg_change = sum(r["pct_change"] for r in results) / len(results)
    print(f"\nAverage % change for all stocks: {avg_change:.2f}%")
else:
    print("No valid result stocks!")
