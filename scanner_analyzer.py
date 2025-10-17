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


class ScannerAnalyzer:
    def __init__(self, scan_condition, scan_url, min_days_back=5):
        self.scan_condition = scan_condition
        self.scan_url = scan_url
        self.min_days_back = min_days_back
        self.IST = pytz.timezone('Asia/Kolkata')
        self.scan_date = None
        self.symbols = []
        self.all_data = {}
        self.trading_dates = []

    def extract_scan_results(self):
        """Extract symbols and scan date from Chartink backtest"""
        session = requests.Session()
        page = session.get(self.scan_url)
        soup = BeautifulSoup(page.text, 'html.parser')
        csrf_token = soup.find('meta', {'name': 'csrf-token'})['content']

        headers = {'x-csrf-token': csrf_token}
        result = session.post("https://chartink.com/backtest/process",
                              data=self.scan_condition, headers=headers)
        resp = result.json()

        meta = resp['metaData'][0]
        trade_times = meta['tradeTimes']

        # Convert to IST dates
        datestr_list = []
        for ts in trade_times:
            dt_utc = datetime.fromtimestamp(ts / 1000, tz=pytz.utc)
            dt_ist = dt_utc.astimezone(self.IST)
            datestr_list.append(dt_ist.strftime('%Y-%m-%d'))

        # Build date to symbols map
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

        # Find earliest qualifying date
        today_ist = datetime.now(self.IST)
        for days_back in range(self.min_days_back, len(trade_times)):
            target_date = (today_ist - timedelta(days=days_back)).strftime('%Y-%m-%d')
            if target_date in date_to_symbols and date_to_symbols[target_date]:
                self.scan_date = target_date
                self.symbols = sorted(date_to_symbols[target_date])
                break

        return self.scan_date is not None

    def fetch_price_data(self):
        """Fetch historical prices for all symbols"""
        if not self.scan_date:
            return False

        suffix = ".NS"
        all_trading_dates = set()
        today_ist = datetime.now(self.IST)

        for sym in self.symbols:
            ticker = yf.Ticker(sym + suffix)
            hist = ticker.history(start=self.scan_date,
                                  end=today_ist.strftime('%Y-%m-%d'), interval='1d')
            if hist.empty:
                continue

            if hist.index.tz is None:
                hist.index = hist.index.tz_localize('Asia/Kolkata')
            else:
                hist.index = hist.index.tz_convert('Asia/Kolkata')

            hist['date_str'] = hist.index.strftime('%Y-%m-%d')

            # Find scan close
            match = hist[hist['date_str'] == self.scan_date]
            if not match.empty:
                scan_close = match.iloc[0]['Close']
            else:
                matches = hist[hist['date_str'] < self.scan_date]
                if not matches.empty:
                    scan_close = matches.iloc[-1]['Close']
                else:
                    continue

            sym_data = {'scan_close': scan_close, 'prices': {}}
            prev_close = scan_close

            for idx, row in hist.iterrows():
                date = row['date_str']
                close = row['Close']

                # Day-to-day % change
                daily_pct = ((close - prev_close) / prev_close) * 100 if prev_close > 0 else 0

                # Cumulative % change from scan date
                cum_pct = ((close - scan_close) / scan_close) * 100 if scan_close > 0 else 0

                sym_data['prices'][date] = {
                    'close': close,
                    'daily_pct': daily_pct,
                    'cum_pct': cum_pct
                }
                prev_close = close
                all_trading_dates.add(date)

            self.all_data[sym] = sym_data

        self.trading_dates = sorted(all_trading_dates)
        return True

    def get_table_data(self):
        """Generate table data structure"""
        table_data = []
        for sym in self.symbols:
            if sym not in self.all_data:
                continue
            row = {
                'symbol': sym,
                'scan_close': self.all_data[sym]['scan_close'],
                'daily_pct': [],
                'latest_close': None,
                'cum_pct': None
            }

            for dt in self.trading_dates:
                if dt == self.scan_date:
                    continue  # Skip scan date in daily % columns
                if dt in self.all_data[sym]['prices']:
                    row['daily_pct'].append(self.all_data[sym]['prices'][dt]['daily_pct'])
                else:
                    row['daily_pct'].append(None)

            # Latest close and cumulative
            latest_date = self.trading_dates[-1]
            row['latest_close'] = self.all_data[sym]['prices'][latest_date]['close']
            row['cum_pct'] = self.all_data[sym]['prices'][latest_date]['cum_pct']

            table_data.append(row)

        # Calculate consolidated averages
        if table_data:
            avg_daily_pct = []
            for i in range(len(self.trading_dates) - 1):
                col_values = [r['daily_pct'][i] for r in table_data
                              if i < len(r['daily_pct']) and r['daily_pct'][i] is not None]
                avg = sum(col_values) / len(col_values) if col_values else None
                avg_daily_pct.append(avg)

            cum_values = [r['cum_pct'] for r in table_data if r['cum_pct'] is not None]
            avg_cum = sum(cum_values) / len(cum_values) if cum_values else None

            consolidated = {
                'symbol': 'Consolidated',
                'scan_close': None,
                'daily_pct': avg_daily_pct,
                'latest_close': None,
                'cum_pct': avg_cum
            }
            table_data.append(consolidated)

        return table_data

    def get_trading_day_names(self):
        """Get day names for each trading date"""
        day_names = []
        for dt_str in self.trading_dates:
            if dt_str == self.scan_date:
                continue
            dt = datetime.strptime(dt_str, '%Y-%m-%d')
            day_names.append(dt.strftime('%A'))
        return day_names

