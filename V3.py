import pandas as pd
from datetime import datetime
import os

# Load the CSV that Chartink provides
csv_file = 'Backtest-ICT-PO3-Bullish-DTH-Technical-Analysis-Scanner-2.csv'

if not os.path.exists(csv_file):
    print(f"Error: CSV file '{csv_file}' not found. Please place the file in the current directory.")
    exit(1)

df = pd.read_csv(csv_file)

# Set your target date
TARGET_DATE = "15-10-2025"

# Filter for that date
filtered = df[df['date'].str.startswith(TARGET_DATE)]

# Get unique symbols
symbols = sorted(filtered['symbol'].unique())

print(f"Found {len(symbols)} stocks for {TARGET_DATE}:")
for symbol in symbols:
    print(symbol)
