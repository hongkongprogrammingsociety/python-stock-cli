#!/usr/bin/env python3
"""
Example usage of Stock Data CLI for backtesting
"""

import pandas as pd
import numpy as np
from stockCli import StockDataClient

def main():
    # Initialize client
    client = StockDataClient('https://stock.hkprog.org/api')

    # Get OHLC data for a stock
    print("Fetching OHLC data...")
    ohlc_df = client.get_ohlc("0005", date_from="2025-01-01")

    if ohlc_df.empty:
        print("No data found")
        return

    print(f"Got {len(ohlc_df)} records")
    print(ohlc_df.head())

    # Basic analysis
    print("\nBasic Statistics:")
    print(ohlc_df.describe())

    # Calculate simple moving averages
    ohlc_df['SMA_20'] = ohlc_df['close'].rolling(window=20).mean()
    ohlc_df['SMA_50'] = ohlc_df['close'].rolling(window=50).mean()

    print("\nWith Moving Averages:")
    print(ohlc_df[['close', 'SMA_20', 'SMA_50']].tail())

    # Save to CSV
    ohlc_df.to_csv('stock_data.csv')
    print("\nData saved to stock_data.csv")

if __name__ == '__main__':
    main()
