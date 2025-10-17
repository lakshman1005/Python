import pandas as pd

# Load the CSV file from Chartink backtest download
df = pd.read_csv('Backtest-ICT-PO3-Bullish-DTH-Technical-Analysis-Scanner-2.csv')

# Set your target date (format: DD-MM-YYYY)
TARGET_DATE = "15-10-2025"

# Filter for that specific date
filtered = df[df['date'].str.startswith(TARGET_DATE)]

# Get unique stock symbols
symbols = sorted(filtered['symbol'].unique())

# Print results
print(f"Found {len(symbols)} stocks for {TARGET_DATE}:")
for symbol in symbols:
    print(symbol)

# Optional: Save to a text file
with open(f'stocks_{TARGET_DATE.replace("-", "_")}.txt', 'w') as f:
    f.write('\n'.join(symbols))
print(f"\nSaved to stocks_{TARGET_DATE.replace('-', '_')}.txt")
