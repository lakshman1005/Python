import pandas as pd
from datetime import datetime

# Load the CSV that Chartink provides
df = pd.read_csv('Backtest-ICT-PO3-Bullish-DTH-Technical-Analysis-Scanner-2.csv')

# Set your target date
TARGET_DATE = "15-10-2025"

# Filter for that date
filtered = df[df['date'].str.startswith(TARGET_DATE)]

# Get unique symbols
symbols = sorted(filtered['symbol'].unique())

print(f"Found {len(symbols)} stocks for {TARGET_DATE}:")
for symbol in symbols:
    print(symbol)
