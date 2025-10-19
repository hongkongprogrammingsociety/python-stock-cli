# Stock Data CLI

A standalone Python script to fetch stock data from a Laravel API and load it into pandas DataFrames for backtesting and stock trading analysis.

## Installation

First, ensure you have Python 3.8+ installed and install the required dependencies:

```bash
cd python_lib
pip install requests pandas numpy
```

Or install from requirements.txt:

```bash
pip install -r requirements.txt
```

## Usage

### Command Line

```bash
# Get data for a specific stock
python stockCli.py --stock-no 0005 --date-from 2025-01-01 --date-to 2025-12-31 -o data.csv

# Get OHLC data
python stockCli.py --stock-no 0005 --ohlc -o ohlc.csv

# Use custom API endpoint
python stockCli.py --base-url https://stock.hkprog.org/api --stock-no 0005

# Get all data (no filters)
python stockCli.py -o all_data.csv

# Get help
python stockCli.py --help
```

### As a Python Module

You can also import the `StockDataClient` class directly:

```python
from stockCli import StockDataClient
import pandas as pd

# Initialize client
client = StockDataClient(base_url="https://stock.hkprog.org/api")

# Get all records for a stock
df = client.get_records(stock_no="0005", date_from="2025-01-01", date_to="2025-12-31")

# Get OHLC data
ohlc_df = client.get_ohlc("0005")

# Work with pandas
print(df.head())
print(ohlc_df.describe())
```

## API Endpoints

The script expects the following API endpoints from your Laravel app:

-   `GET /api/stocks` - Get stock records with filtering

## Data Format

The DataFrame includes columns like:

-   `stockNo`: Stock number
-   `date`: Date (set as index)
-   `price`: Current price
-   `openPrice`: Opening price
-   `highestPrice`: Highest price
-   `lowestPrice`: Lowest price
-   `volumeInPrice`: Volume
-   And other fields from the Record model

## For Backtesting

Use the OHLC data for technical analysis:

```python
from stockCli import StockDataClient
import talib
import numpy as np

# Initialize client
client = StockDataClient("https://stock.hkprog.org/api")

# Get OHLC data
ohlc = client.get_ohlc("0005", date_from="2025-01-01")

# Calculate RSI
rsi = talib.RSI(ohlc['close'].values, timeperiod=14)

# Add to dataframe
ohlc['rsi'] = rsi

# Calculate moving averages
ohlc['SMA_20'] = ohlc['close'].rolling(window=20).mean()
ohlc['SMA_50'] = ohlc['close'].rolling(window=50).mean()

print(ohlc.tail())
```

## Example Script

See `example.py` for a complete example of using the StockDataClient for data analysis and backtesting.
