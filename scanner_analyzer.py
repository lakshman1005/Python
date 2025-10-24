import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import pytz
import yfinance as yf
import logging
import time
from typing import Dict, List, Optional, Set

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ScannerAnalyzerError(Exception):
    """Base exception for ScannerAnalyzer errors"""
    pass


class APIError(ScannerAnalyzerError):
    """Raised when API calls fail"""
    pass


class DataValidationError(ScannerAnalyzerError):
    """Raised when data validation fails"""
    pass


class ScannerAnalyzer:
    """
    Analyzes scanner performance by backtesting Chartink scans on historical data.

    Attributes:
        scan_condition: Dictionary containing the scan clause for Chartink API
        scan_url: URL of the Chartink scanner
        min_days_back: Minimum number of calendar days to look back for scan results
        max_retries: Maximum number of retry attempts for API calls
        retry_delay: Delay in seconds between retry attempts
    """

    def __init__(self, scan_condition: Dict, scan_url: str, min_days_back: int = 5,
                 max_retries: int = 3, retry_delay: float = 2.0):
        """
        Initialize the ScannerAnalyzer.

        Args:
            scan_condition: Dictionary with 'scan_clause' key containing the scan criteria
            scan_url: URL of the scanner on Chartink
            min_days_back: Minimum calendar days to look back (default: 5)
            max_retries: Maximum retry attempts for API calls (default: 3)
            retry_delay: Delay between retries in seconds (default: 2.0)

        Raises:
            DataValidationError: If inputs are invalid
        """
        # Validate inputs
        if not isinstance(scan_condition, dict) or 'scan_clause' not in scan_condition:
            raise DataValidationError("scan_condition must be a dict with 'scan_clause' key")
        if not isinstance(scan_url, str) or not scan_url.startswith('http'):
            raise DataValidationError("scan_url must be a valid HTTP URL")
        if not isinstance(min_days_back, int) or min_days_back < 1:
            raise DataValidationError("min_days_back must be a positive integer")
        if min_days_back > 365:
            logger.warning(f"min_days_back={min_days_back} is very large, this may take a long time")

        self.scan_condition = scan_condition
        self.scan_url = scan_url
        self.min_days_back = min_days_back
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.IST = pytz.timezone('Asia/Kolkata')
        self.scan_date: Optional[str] = None
        self.symbols: List[str] = []
        self.all_data: Dict = {}
        self.trading_dates: List[str] = []

        logger.info(f"Initialized ScannerAnalyzer with min_days_back={min_days_back}")

    def _make_request_with_retry(self, method: str, url: str, **kwargs) -> requests.Response:
        """
        Make HTTP request with retry logic.

        Args:
            method: HTTP method ('get' or 'post')
            url: URL to request
            **kwargs: Additional arguments to pass to requests

        Returns:
            Response object

        Raises:
            APIError: If all retry attempts fail
        """
        for attempt in range(self.max_retries):
            try:
                if method.lower() == 'get':
                    response = requests.get(url, timeout=30, **kwargs)
                else:
                    response = requests.post(url, timeout=30, **kwargs)

                response.raise_for_status()
                return response

            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    raise APIError(f"Failed to fetch data after {self.max_retries} attempts: {e}")

    def extract_scan_results(self) -> bool:
        """
        Extract symbols and scan date from Chartink backtest.

        Returns:
            True if scan results found, False otherwise

        Raises:
            APIError: If API calls fail
            DataValidationError: If response data is invalid
        """
        logger.info(f"Extracting scan results from {self.scan_url}")

        # Create a session to maintain cookies
        session = requests.Session()

        # Set headers to mimic a real browser (requests will auto-handle gzip/deflate)
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        })

        # Get CSRF token - use session to maintain cookies
        try:
            page = session.get(self.scan_url, timeout=30)
            page.raise_for_status()

            # Debug: Check if response is compressed
            if page.headers.get('Content-Encoding'):
                logger.debug(f"Response encoding: {page.headers.get('Content-Encoding')}")

        except requests.exceptions.RequestException as e:
            raise APIError(f"Failed to fetch scan page: {e}")

        soup = BeautifulSoup(page.text, 'lxml')
        csrf_meta = soup.find('meta', {'name': 'csrf-token'})

        # If not found with lxml, try html.parser
        if not csrf_meta:
            logger.debug("CSRF token not found with lxml, trying html.parser")
            soup = BeautifulSoup(page.text, 'html.parser')
            csrf_meta = soup.find('meta', {'name': 'csrf-token'})

        if not csrf_meta or 'content' not in csrf_meta.attrs:
            # Debug: Save HTML to file for inspection
            debug_file = '/tmp/chartink_error.html'
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(page.text)
            logger.error(f"CSRF token not found. HTML saved to {debug_file} for inspection")
            logger.error(f"Response status: {page.status_code}, length: {len(page.text)} bytes")

            # Check if it's an error page
            if 'error' in page.text.lower() or page.status_code != 200:
                logger.error("Received error page from Chartink")

            raise DataValidationError(f"CSRF token not found in page. Status: {page.status_code}. Check {debug_file} for details.")

        csrf_token = csrf_meta['content']
        logger.debug(f"Retrieved CSRF token: {csrf_token[:10]}...")

        # Make backtest API call with session (maintains cookies)
        headers = {
            'x-csrf-token': csrf_token,
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'X-Requested-With': 'XMLHttpRequest',
            'Origin': 'https://chartink.com',
            'Referer': self.scan_url
        }

        # Retry logic for POST request
        for attempt in range(self.max_retries):
            try:
                result = session.post(
                    "https://chartink.com/backtest/process",
                    data=self.scan_condition,
                    headers=headers,
                    timeout=30
                )
                result.raise_for_status()
                break  # Success, exit retry loop
            except requests.exceptions.RequestException as e:
                logger.warning(f"Backtest request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    raise APIError(f"Failed to fetch backtest data after {self.max_retries} attempts: {e}")

        try:
            resp = result.json()
        except ValueError as e:
            raise DataValidationError(f"Invalid JSON response from API: {e}")

        # Validate response structure
        if not isinstance(resp, dict):
            raise DataValidationError("API response is not a dictionary")
        if 'metaData' not in resp or not resp['metaData']:
            raise DataValidationError("No metaData in API response")

        meta = resp['metaData'][0]
        if 'tradeTimes' not in meta:
            raise DataValidationError("No tradeTimes in metaData")

        trade_times = meta['tradeTimes']
        logger.info(f"Found {len(trade_times)} trading dates in response")

        # Convert to IST dates
        datestr_list = []
        for ts in trade_times:
            try:
                dt_utc = datetime.fromtimestamp(ts / 1000, tz=pytz.utc)
                dt_ist = dt_utc.astimezone(self.IST)
                datestr_list.append(dt_ist.strftime('%Y-%m-%d'))
            except (ValueError, OSError) as e:
                logger.warning(f"Invalid timestamp {ts}: {e}")
                continue

        if not datestr_list:
            logger.error("No valid dates found in tradeTimes")
            return False

        logger.debug(f"Converted {len(datestr_list)} timestamps to IST dates")
        logger.debug(f"Date range: {datestr_list[0]} to {datestr_list[-1]}")

        # Build date to symbols map
        date_to_symbols: Dict[str, Set[str]] = {}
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
                                    if idx < len(datestr_list):
                                        dt = datestr_list[idx]
                                        date_to_symbols.setdefault(dt, set()).add(symbol)

        if not date_to_symbols:
            logger.warning("No symbols found in scan results")
            return False

        total_symbols = sum(len(syms) for syms in date_to_symbols.values())
        logger.info(f"Found {total_symbols} symbol occurrences across {len(date_to_symbols)} dates")

        # Find the date closest to min_days_back ago
        today_ist = datetime.now(self.IST).replace(hour=0, minute=0, second=0, microsecond=0)

        # Calculate target date
        target_date = today_ist - timedelta(days=self.min_days_back)

        # Find the date in our data that is closest to (but not after) target_date
        available_dates = sorted(date_to_symbols.keys(), reverse=True)

        best_match = None
        best_match_diff = None

        for scan_date_str in available_dates:
            scan_date_dt = datetime.strptime(scan_date_str, '%Y-%m-%d')
            scan_date_dt = self.IST.localize(scan_date_dt)

            # Only consider dates on or before target date
            if scan_date_dt <= target_date:
                days_diff = (today_ist - scan_date_dt).days
                target_diff = abs(days_diff - self.min_days_back)

                # Keep this date if it has symbols and is closer to our target
                if date_to_symbols[scan_date_str]:
                    if best_match is None or target_diff < best_match_diff:
                        best_match = scan_date_str
                        best_match_diff = target_diff

        if best_match:
            self.scan_date = best_match
            self.symbols = sorted(date_to_symbols[best_match])
            scan_date_dt = datetime.strptime(best_match, '%Y-%m-%d')
            scan_date_dt = self.IST.localize(scan_date_dt)
            days_ago = (today_ist - scan_date_dt).days
            logger.info(f"Selected scan date: {self.scan_date} ({days_ago} days ago)")
            logger.info(f"Found {len(self.symbols)} symbols for this date")
            return True

        logger.warning(f"No scan results found around {self.min_days_back} days back")
        return False

    def fetch_price_data(self) -> bool:
        """
        Fetch historical prices for all symbols from scan date to today.

        Returns:
            True if price data fetched successfully, False otherwise

        Raises:
            DataValidationError: If scan_date is not set
        """
        if not self.scan_date:
            raise DataValidationError("scan_date must be set before fetching price data")

        if not self.symbols:
            logger.warning("No symbols to fetch price data for")
            return False

        logger.info(f"Fetching price data for {len(self.symbols)} symbols from {self.scan_date}")

        suffix = ".NS"
        all_trading_dates: Set[str] = set()
        today_ist = datetime.now(self.IST)
        failed_symbols = []
        successful_count = 0

        for idx, sym in enumerate(self.symbols, 1):
            if idx % 10 == 0:
                logger.info(f"Progress: {idx}/{len(self.symbols)} symbols processed")

            try:
                ticker = yf.Ticker(sym + suffix)
                hist = ticker.history(start=self.scan_date,
                                      end=today_ist.strftime('%Y-%m-%d'),
                                      interval='1d')

                if hist.empty:
                    logger.debug(f"No data available for {sym}")
                    failed_symbols.append(sym)
                    continue

                # Ensure timezone consistency
                if hist.index.tz is None:
                    hist.index = hist.index.tz_localize('Asia/Kolkata')
                else:
                    hist.index = hist.index.tz_convert('Asia/Kolkata')

                hist['date_str'] = hist.index.strftime('%Y-%m-%d')

                # Find scan close price
                match = hist[hist['date_str'] == self.scan_date]
                if not match.empty:
                    scan_close = match.iloc[0]['Close']
                else:
                    # Look for the most recent close before scan date
                    matches = hist[hist['date_str'] < self.scan_date]
                    if not matches.empty:
                        scan_close = matches.iloc[-1]['Close']
                        logger.debug(f"{sym}: Using prior close (scan date has no data)")
                    else:
                        logger.debug(f"{sym}: No price data before or on scan date")
                        failed_symbols.append(sym)
                        continue

                # Validate scan_close
                if scan_close <= 0 or not isinstance(scan_close, (int, float)):
                    logger.warning(f"{sym}: Invalid scan_close value: {scan_close}")
                    failed_symbols.append(sym)
                    continue

                sym_data = {'scan_close': float(scan_close), 'prices': {}}
                prev_close = scan_close
                for _, row in hist.iterrows():
                    date = row['date_str']
                    close = row['Close']

                    if close <= 0:
                        logger.warning(f"{sym}: Invalid close price {close} on {date}")
                        continue

                    # Calculate daily % change (from previous close)
                    daily_pct = ((close - prev_close) / prev_close) * 100
                    # Calculate cumulative % change (from scan close)
                    cum_pct = ((close - scan_close) / scan_close) * 100

                    sym_data['prices'][date] = {
                        'close': float(close),
                        'daily_pct': float(daily_pct),
                        'cum_pct': float(cum_pct)
                    }
                    all_trading_dates.add(date)
                    prev_close = close

                self.all_data[sym] = sym_data
                successful_count += 1

            except Exception as e:
                logger.error(f"Error fetching data for {sym}: {e}")
                failed_symbols.append(sym)
                continue

        self.trading_dates = sorted(all_trading_dates)

        logger.info(f"Successfully fetched data for {successful_count}/{len(self.symbols)} symbols")
        if failed_symbols:
            logger.warning(f"Failed symbols ({len(failed_symbols)}): {', '.join(failed_symbols[:10])}"
                           f"{'...' if len(failed_symbols) > 10 else ''}")

        if not self.all_data:
            logger.error("No price data fetched for any symbol")
            return False

        logger.info(f"Total trading dates in dataset: {len(self.trading_dates)}")
        logger.info(f"Date range: {self.trading_dates[0]} to {self.trading_dates[-1]}")
        return True

    def get_table_data(self) -> List[Dict]:
        """
        Generate table data structure for HTML report.

        Returns:
            List of dictionaries containing symbol data and consolidated averages

        Raises:
            DataValidationError: If required data is missing
        """
        if not self.trading_dates:
            raise DataValidationError("No trading dates available")
        if not self.all_data:
            raise DataValidationError("No price data available")

        logger.info("Generating table data for report")

        table_data = []
        for sym in self.symbols:
            if sym not in self.all_data:
                logger.debug(f"Skipping {sym} - no price data")
                continue

            row = {
                'symbol': sym,
                'scan_close': self.all_data[sym]['scan_close'],
                'daily_pct': [],
                'latest_close': None,
                'cum_pct': None
            }

            # Build daily percentage changes (excluding scan date)
            for dt in self.trading_dates:
                if dt == self.scan_date:
                    continue
                if dt in self.all_data[sym]['prices']:
                    row['daily_pct'].append(self.all_data[sym]['prices'][dt]['daily_pct'])
                else:
                    row['daily_pct'].append(None)

            # Latest close and cumulative percentage
            latest_date = self.trading_dates[-1]
            if latest_date in self.all_data[sym]['prices']:
                row['latest_close'] = self.all_data[sym]['prices'][latest_date]['close']
                row['cum_pct'] = self.all_data[sym]['prices'][latest_date]['cum_pct']
            else:
                logger.warning(f"{sym}: No data for latest date {latest_date}")

            table_data.append(row)

        # Calculate consolidated averages
        if table_data:
            avg_daily_pct = []
            num_dates_excluding_scan = len([d for d in self.trading_dates if d != self.scan_date])

            for i in range(num_dates_excluding_scan):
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

            logger.info(f"Generated table data for {len(table_data) - 1} symbols plus consolidated row")
            if avg_cum is not None:
                logger.info(f"Consolidated average return: {avg_cum:+.2f}%")

        return table_data

    def get_trading_day_names(self) -> List[str]:
        """
        Get day names (Monday, Tuesday, etc.) for each trading date excluding scan date.

        Returns:
            List of day names
        """
        day_names = []
        for dt_str in self.trading_dates:
            if dt_str == self.scan_date:
                continue
            dt = datetime.strptime(dt_str, '%Y-%m-%d')
            day_names.append(dt.strftime('%A'))
        return day_names

    def get_consolidated_cum_pct(self) -> float:
        """
        Calculate and return the consolidated (average) cumulative percentage change.

        Returns:
            Average cumulative percentage change across all symbols, rounded to 2 decimals
        """
        if not self.all_data:
            return 0.0

        # Get cumulative % for each symbol from all_data
        cum_pcts = []
        for sym_data in self.all_data.values():
            if 'cum_pct' in sym_data and sym_data['cum_pct'] is not None:
                cum_pcts.append(sym_data['cum_pct'])

        if not cum_pcts:
            return 0.0

        avg = sum(cum_pcts) / len(cum_pcts)
        return round(avg, 2)
