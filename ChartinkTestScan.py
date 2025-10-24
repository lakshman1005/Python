import requests
try:
    from bs4 import BeautifulSoup as bs
except ImportError:
    print("Error: beautifulsoup4 is not installed. Install it with: pip install beautifulsoup4")
    exit(1)
import pandas as pd
url= "https://chartink.com/screener/process"
#url = "https://chartink.com/backtest/process"
#condition={"scan_clause": "( {cash}  ( latest ema( latest close , 21 ) > latest ema( latest close , 50 ) and 1 day ago ema( latest close , 21 )<= 1 day ago ema( latest close , 50 ) and latest ema( latest close , 9 ) > latest ema( latest close , 50 ) ) ) or( cash ( latest ema( latest close , 21 ) > latest ema( latest close , 50 ) and latest ema( latest close , 9 ) > latest ema( latest close , 50 ) and 1 day ago ema( latest close , 9 )<= 1 day ago ema( latest close , 50 ) ) ) ) ) and quarterly gross sales > 0 and latest sma( latest volume , 20 ) > 5000 and market cap > 2000 ) )"

condition = {"scan_clause": "( {cash} ( daily {custom_indicator_185590_start}\"1 candle ago low - 2 candles ago low\"{custom_indicator_185590_end} < 0 and daily {custom_indicator_185592_start}\"1 candle ago low -  low\"{custom_indicator_185592_end} < 0 and daily sma( daily volume , 20 ) > 50000 and daily close > 50 and daily {custom_indicator_185594_start}\"min( 10 ,  low ) - 1 candle ago low\"{custom_indicator_185594_end} = 0 and quarterly non promoter institution percentage > 19.99 and daily \"close - 1 candle ago close / 1 candle ago close * 100\" > 0 and daily avg true range( 1 ) + 1 day ago avg true range( 1 ) > 2 days ago avg true range( 1 ) * 1.5 ) ) "}
with requests.Session() as s:
  r_data = s.get(url)
  #  print(r_data.text)
soup = bs(r_data.text, "html.parser")
meta = soup.find("meta", attrs={"name": "csrf-token"})["content"]
headers = {"X-CSRF-TOKEN": meta}
data = s.post(url, headers=headers, data=condition).json()
stock_list=pd.DataFrame(data["data"])
print(stock_list)
#soup = bs(data.text, "html.parser")