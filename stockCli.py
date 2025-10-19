#!/usr/bin/env python3
"""
Stock Data CLI - Standalone command line interface for fetching stock data

A Python script to fetch stock data from a Laravel API and load it into pandas DataFrames
for backtesting and stock trading analysis.

Usage:
    python stockCli.py --stock-no 0005 --date-from 2025-01-01 -o data.csv
    python stockCli.py --stock-no 0005 --ohlc -o ohlc.csv
    python stockCli.py --base-url https://stock.hkprog.org/api --stock-no 0005
"""

import argparse
import sys
import requests
import pandas as pd
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class StockDataClient:
    """
    Client to fetch stock data from the Laravel API.
    """

    def __init__(self, base_url: str = "https://stock.hkprog.org/api"):
        """
        Initialize the client.

        Args:
            base_url: Base URL of the API (default: https://stock.hkprog.org/api)
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()

    def get_records(
        self,
        stock_no: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        per_page: int = 1000
    ) -> pd.DataFrame:
        """
        Fetch stock records from the API.

        Args:
            stock_no: Stock number to filter by
            date_from: Start date (YYYY-MM-DD)
            date_to: End date (YYYY-MM-DD)
            per_page: Number of records per page

        Returns:
            pandas DataFrame with stock data
        """
        params = {
            'per_page': per_page
        }

        if stock_no:
            params['stockNo'] = stock_no
        if date_from:
            params['date_from'] = date_from
        if date_to:
            params['date_to'] = date_to

        all_data = []
        page = 1

        while True:
            params['page'] = page
            response = self.session.get(f"{self.base_url}/stocks", params=params)
            response.raise_for_status()

            data = response.json()
            records = data.get('data', [])

            if not records:
                break

            all_data.extend(records)
            page += 1

            # Check if there are more pages
            if 'next_page_url' not in data or data['next_page_url'] is None:
                break

        df = pd.DataFrame(all_data)

        # Convert date column to datetime
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])

        # Set date as index for time series analysis
        if 'date' in df.columns:
            df = df.set_index('date').sort_index()

        return df

    def get_ohlc(
        self,
        stock_no: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Get OHLC (Open, High, Low, Close) data for a stock.

        Args:
            stock_no: Stock number
            date_from: Start date
            date_to: End date

        Returns:
            DataFrame with OHLC data
        """
        df = self.get_records(stock_no=stock_no, date_from=date_from, date_to=date_to)

        if df.empty:
            return pd.DataFrame(columns=['open', 'high', 'low', 'close', 'volume'])

        # Assuming the columns are named as in the model
        ohlc_df = df[['openPrice', 'highestPrice', 'lowestPrice', 'price', 'volumeInPrice']].copy()
        ohlc_df.columns = ['open', 'high', 'low', 'close', 'volume']

        return ohlc_df

    def get_stocks_list(self) -> pd.DataFrame:
        """
        Get list of available stocks.

        Returns:
            DataFrame with stock information
        """
        response = self.session.get(f"{self.base_url}/stocks")
        response.raise_for_status()

        data = response.json()
        return pd.DataFrame(data.get('data', []))


def main():
    """
    Main CLI entry point
    """
    parser = argparse.ArgumentParser(
        description="Fetch stock data from API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Get data for a specific stock
  python stockCli.py --stock-no 0005 --date-from 2025-01-01 --date-to 2025-12-31 -o data.csv
  
  # Get OHLC data
  python stockCli.py --stock-no 0005 --ohlc -o ohlc.csv
  
  # Use custom API endpoint
  python stockCli.py --base-url https://stock.hkprog.org/api --stock-no 0005
        """
    )
    
    parser.add_argument(
        '--base-url',
        default='https://stock.hkprog.org/api',
        help='Base URL of the API (default: https://stock.hkprog.org/api)'
    )
    parser.add_argument(
        '--stock-no',
        help='Stock number to filter'
    )
    parser.add_argument(
        '--date-from',
        help='Start date (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--date-to',
        help='End date (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output file (CSV or JSON format)'
    )
    parser.add_argument(
        '--format',
        choices=['csv', 'json'],
        default='csv',
        help='Output format (default: csv)'
    )
    parser.add_argument(
        '--ohlc',
        action='store_true',
        help='Get OHLC data only'
    )

    args = parser.parse_args()

    try:
        client = StockDataClient(args.base_url)

        if args.ohlc:
            df = client.get_ohlc(args.stock_no, args.date_from, args.date_to)
        else:
            df = client.get_records(args.stock_no, args.date_from, args.date_to)

        if df.empty:
            print("No data found")
            return

        if args.output:
            if args.format == 'csv':
                df.to_csv(args.output)
                print(f"Data saved to {args.output}")
            else:
                df.to_json(args.output, orient='records', date_format='iso')
                print(f"Data saved to {args.output}")
        else:
            print(df.head())
            print(f"\nTotal records: {len(df)}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
