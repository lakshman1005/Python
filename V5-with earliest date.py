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

# Convert timestamps to IST dates
IST = pytz.timezone('Asia/Kolkata')
datestr_list = []
for ts in trade_times:
    dt_utc = datetime.fromtimestamp(ts / 1000, tz=pytz.utc)
    dt_ist = dt_utc.astimezone(IST)
    datestr_list.append(dt_ist.strftime('%Y-%m-%d'))

# Build a map: date → set of symbols
date_to_symbols = {}

if 'groupData' in resp:
    for group in resp['groupData']:
        if isinstance(group, dict) and 'name' in group and 'results' in group:
            sector = group['name']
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

# Find the earliest date at least 5 days before TODAY IN IST with stocks present
today_ist = datetime.now(IST)
min_days_back = 5
found = False
for days_back in range(min_days_back, len(trade_times)):
    target_date = (today_ist - timedelta(days=days_back)).strftime('%Y-%m-%d')
    if target_date in date_to_symbols and date_to_symbols[target_date]:
        print(f"Found stocks for {target_date} (IST):")
        for s in sorted(date_to_symbols[target_date]):
            print(s)
        found = True
        break

if not found:
    print("No stocks found for any qualifying date at least 5 days before today (IST).")
