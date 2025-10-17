import requests
try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: beautifulsoup4 is not installed. Install it with: pip install beautifulsoup4")
    exit(1)
from datetime import datetime, timedelta
try:
    import pytz
except ImportError:
    print("Error: pytz is not installed. Install it with: pip install pytz")
    exit(1)
try:
    import yfinance as yf
except ImportError:
    print("Error: yfinance is not installed. Install it with: pip install yfinance")
    exit(1)
import pandas as pd

# ------ Chartink Scan Extraction ------

condition = {
    "scan_clause": "( {cash} ( daily {custom_indicator_185590_start}\"1 candle ago low - 2 candles ago low\"{custom_indicator_185590_end} < 0 and daily {custom_indicator_185592_start}\"1 candle ago low -  low\"{custom_indicator_185592_end} < 0 and daily sma( daily volume , 20 ) > 50000 and daily close > 50 and daily {custom_indicator_185594_start}\"min( 10 ,  low ) - 1 candle ago low\"{custom_indicator_185594_end} = 0 and quarterly non promoter institution percentage > 19.99 and daily \"close - 1 candle ago close / 1 candle ago close * 100\" > 0 and daily avg true range( 1 ) + 1 day ago avg true range( 1 ) > 2 days ago avg true range( 1 ) * 1.5 ) ) "
}

session = requests.Session()
scan_url = "https://chartink.com/screener/original-volume-spike"
page = session.get(scan_url)
soup = BeautifulSoup(page.text, 'html.parser')
csrf_token = soup.find('meta', {'name': 'csrf-token'})['content']
headers = {'x-csrf-token': csrf_token}
result = session.post("https://chartink.com/backtest/process", data=condition, headers=headers)
resp = result.json()

meta = resp['metaData'][0]
trade_times = meta['tradeTimes']
IST = pytz.timezone('Asia/Kolkata')

datestr_list = []
for ts in trade_times:
    dt_utc = datetime.fromtimestamp(ts / 1000, tz=pytz.utc)
    dt_ist = dt_utc.astimezone(IST)
    datestr_list.append(dt_ist.strftime('%Y-%m-%d'))

date_to_symbols = {}
if 'groupData' in resp:
    for group in resp['groupData']:
        if isinstance(group, dict) and 'name' in group and 'results' in group:
            results = group['results']
            if isinstance(results, list) and len(results) > 0:
                results_dict = results[0]
                counts = list(results_dict.values())[0]
                agg_lists = resp.get('aggregatedStockList', [])
                for idx, count in enumerate(counts):
                    if count > 0 and idx < len(agg_lists):
                        sector_stocks = agg_lists[idx]
                        for i in range(0, len(sector_stocks), 3):
                            symbol = sector_stocks[i].strip()
                            dt = datestr_list[idx]
                            date_to_symbols.setdefault(dt, set()).add(symbol)

today_ist = datetime.now(IST)
min_days_back = 5
scan_date = None
symbols = []
for days_back in range(min_days_back, len(trade_times)):
    target_date = (today_ist - timedelta(days=days_back)).strftime('%Y-%m-%d')
    if target_date in date_to_symbols and date_to_symbols[target_date]:
        scan_date = target_date
        symbols = sorted(date_to_symbols[target_date])
        break

if not scan_date:
    print("No stocks found for any qualifying date.")
    exit()

print(f"\nScan date (IST): {scan_date}")
print(f"Total symbols: {len(symbols)}\n")

# ------ Yahoo Finance Data Extraction ------

suffix = ".NS"
all_data = {}
all_trading_dates = set()

for sym in symbols:
    ticker = yf.Ticker(sym + suffix)
    hist = ticker.history(start=scan_date, end=today_ist.strftime('%Y-%m-%d'), interval='1d')
    if hist.empty:
        continue

    if hist.index.tz is None:
        hist.index = hist.index.tz_localize('Asia/Kolkata')
    else:
        hist.index = hist.index.tz_convert('Asia/Kolkata')

    hist['date_str'] = hist.index.strftime('%Y-%m-%d')

    # Find scan close
    match = hist[hist['date_str'] == scan_date]
    if not match.empty:
        scan_close = match.iloc[0]['Close']
    else:
        matches = hist[hist['date_str'] < scan_date]
        if not matches.empty:
            scan_close = matches.iloc[-1]['Close']
        else:
            continue

    sym_data = {'scan_close': scan_close, 'prices': {}}
    for idx, row in hist.iterrows():
        date = row['date_str']
        close = row['Close']
        pct = ((close - scan_close) / scan_close) * 100
        sym_data['prices'][date] = {'close': close, 'pct': pct}
        all_trading_dates.add(date)

    all_data[sym] = sym_data

# Sort trading dates
trading_dates = sorted(all_trading_dates)

# Build table
table_data = []
for sym in symbols:
    if sym not in all_data:
        continue
    row = [sym, all_data[sym]['scan_close']]
    for dt in trading_dates:
        if dt == scan_date:
            continue  # Skip scan date itself in % columns
        if dt in all_data[sym]['prices']:
            row.append(all_data[sym]['prices'][dt]['pct'])
        else:
            row.append(None)
    # Add latest close and cumulative change
    latest_date = trading_dates[-1]
    latest_close = all_data[sym]['prices'][latest_date]['close']
    cum_change = all_data[sym]['prices'][latest_date]['pct']
    row.extend([latest_close, cum_change])
    table_data.append(row)

# Calculate consolidated averages
if table_data:
    avg_row = ['Consolidated', '-']
    for i in range(len(trading_dates) - 1):  # Exclude scan date
        col_values = [r[i + 2] for r in table_data if r[i + 2] is not None]
        avg = sum(col_values) / len(col_values) if col_values else None
        avg_row.append(avg)
    # Average cumulative change
    cum_values = [r[-1] for r in table_data if r[-1] is not None]
    avg_cum = sum(cum_values) / len(cum_values) if cum_values else None
    avg_row.extend(['-', avg_cum])
    table_data.append(avg_row)

# Print table
header_dates = [scan_date] + [dt for dt in trading_dates if dt != scan_date] + [trading_dates[-1], 'Cum Change']
header_labels = ['Symbol', 'Closing price'] + ['% change'] * (len(trading_dates) - 1) + ['Closing price',
                                                                                         'Cumulative change']

print(f"{'Symbol':<15}", end='')
for dt in header_dates:
    print(f"{dt:<15}", end='')
print()

print(f"{'=' * 15}", end='')
for _ in header_dates:
    print(f"{'=' * 15}", end='')
print()

print(f"{'':<15}", end='')
for label in header_labels[1:]:
    print(f"{label:<15}", end='')
print()

for row in table_data:
    print(f"{row[0]:<15}", end='')
    for val in row[1:]:
        if val is None:
            print(f"{'-':<15}", end='')
        elif isinstance(val, str):
            print(f"{val:<15}", end='')
        elif isinstance(val, (int, float)):
            print(f"{val:>14.2f} ", end='')
    print()

print("\nTable complete!")
