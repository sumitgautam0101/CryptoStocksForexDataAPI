# Market Data API

A Python library providing a unified interface for fetching historical market data from cryptocurrency exchanges, stock markets, and forex markets with automatic caching.

## Three Core Functions

Every data class (`CryptoData`, `StocksData`, `ForexData`) provides the same simple interface:

```python
# 1. Discover what symbols are available
symbols = data_source.exchange_symbols

# 2. Check what timeframes are supported  
timeframes = data_source.exchange_timeframes

# 3. Fetch historical OHLCV data
df = data_source.get_data(symbol, timeframe, start_date, end_date)
```

That's it! Same API across all asset classes.

## Features

- 📊 **Multi-Asset Support**: Fetch data for cryptocurrencies, stocks, and forex pairs
- 🚀 **Multiple Data Sources**: 
  - Cryptocurrency via [CCXT](https://github.com/ccxt/ccxt) (100+ exchanges)
  - Stocks & Forex via [Polygon.io](https://polygon.io/)
- 💾 **Automatic Caching**: Downloaded data is cached locally to minimize API calls
- ⏱️ **Multiple Timeframes**: Support for 1m, 5m, 15m, 30m, 1h, 2h, 4h, 1d, 1w, 1M
- 🐼 **Pandas Integration**: Returns data as pandas DataFrames for easy analysis
- 🔄 **Rate Limiting**: Built-in rate limiting and pagination handling
- 📈 **OHLCV Data**: Returns Open, High, Low, Close, Volume data

## Installation

### 1. Clone the repository
```bash
git clone [https://github.com/yourusername/market_data.git](https://github.com/sumitgautam0101/CryptoStocksForexDataAPI)
cd market_data
```

### 2. Create a virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```



## Quick Start

All three data classes share the same simple API with three core functions:

### Cryptocurrency Data

```python
from data_api import CryptoData

# Initialize with default exchange (Binance)
crypto = CryptoData()

# 1. Check available symbols
print(f"Total symbols: {len(crypto.exchange_symbols)}")
print(f"First 5 symbols: {crypto.exchange_symbols[:5]}")

# 2. Check available timeframes
print(f"Supported timeframes: {crypto.exchange_timeframes}")

# 3. Get historical data
data = crypto.get_data(
    symbol="BTC/USDT",
    timeframe="1h",
    start_date="2024-01-01",
    end_date="2024-01-31"
)

print(data.head())
#                          open     high      low    close      volume
# timestamp                                                              
# 2024-01-01 00:00:00  42258.00  42300.00  42150.00  42180.00  1234.56
# 2024-01-01 01:00:00  42180.00  42400.00  42170.00  42350.00  2345.67
```

### Stock Data

```python
from data_api import StocksData

# Initialize with Polygon API key
stocks = StocksData(api_key="your_polygon_api_key")

# 1. Check available symbols
print(stocks.exchange_symbols)  # ['AAPL', 'GOOGL', 'MSFT', ...]

# 2. Check available timeframes
print(stocks.exchange_timeframes)  # ['1m', '5m', '15m', ...]

# 3. Get historical data
data = stocks.get_data(
    symbol="AAPL",
    timeframe="1d",
    start_date="2024-01-01",
    end_date="2024-01-31"
)

print(data.head())
```

### Forex Data

```python
from data_api import ForexData

# Initialize with Polygon API key
forex = ForexData(api_key="your_polygon_api_key")

# 1. Check available symbols
print(forex.exchange_symbols)  # ['EUR/USD', 'GBP/USD', ...]

# 2. Check available timeframes
print(forex.exchange_timeframes)  # ['1m', '5m', '15m', ...]

# 3. Get historical data
data = forex.get_data(
    symbol="EUR/USD",
    timeframe="1h",
    start_date="2024-01-01",
    end_date="2024-01-31"
)

print(data.head())
```

## Core API Functions

All three data classes (`CryptoData`, `StocksData`, `ForexData`) share the same unified API with three main functions:

### 1. `exchange_symbols` (Property)

Returns a list of all available symbols/tickers from the exchange.

**Usage:**
```python
# Cryptocurrency
crypto = CryptoData()
symbols = crypto.exchange_symbols
print(f"Available symbols: {len(symbols)}")  # ['BTC/USDT', 'ETH/USDT', ...]

# Stocks
stocks = StocksData(api_key="your_key")
symbols = stocks.exchange_symbols
print(symbols)  # ['AAPL', 'GOOGL', 'MSFT', ...]

# Forex
forex = ForexData(api_key="your_key")
symbols = forex.exchange_symbols
print(symbols)  # ['EUR/USD', 'GBP/USD', 'USD/JPY', ...]
```

**Returns:** `list` - List of available trading symbols

**Note:** For stocks and forex, this property is limited to the first 100 symbols due to API rate limiting.

---

### 2. `exchange_timeframes` (Property)

Returns a list of all supported timeframes for the data source.

**Usage:**
```python
# Works the same for all three data classes
crypto = CryptoData()
timeframes = crypto.exchange_timeframes
print(timeframes)  # ['1m', '5m', '15m', '30m', '1h', '2h', '4h', '1d', '1w', '1M']

stocks = StocksData(api_key="your_key")
print(stocks.exchange_timeframes)  # Same list

forex = ForexData(api_key="your_key")
print(forex.exchange_timeframes)  # Same list
```

**Returns:** `list` - List of supported timeframe strings

**Common Timeframes:**
- `1m`, `5m`, `15m`, `30m` - Minute intervals
- `1h`, `2h`, `4h` - Hourly intervals
- `1d` - Daily
- `1w` - Weekly
- `1M` - Monthly

---

### 3. `get_data()` (Method)

The primary method to fetch historical OHLCV (Open, High, Low, Close, Volume) data.

**Signature:**
```python
get_data(symbol, timeframe="1h", start_date="2024-01-01", end_date="2024-01-02")
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `symbol` | str | Yes | Trading symbol/pair (e.g., "BTC/USDT", "AAPL", "EUR/USD") |
| `timeframe` | str | No | Data granularity (default: "1h"). Must be from `exchange_timeframes` |
| `start_date` | str | No | Start date in "YYYY-MM-DD" format (default: "2024-01-01") |
| `end_date` | str | No | End date in "YYYY-MM-DD" format (default: "2024-01-02") |

**Returns:** `pandas.DataFrame` with the following structure:

| Column | Type | Description |
|--------|------|-------------|
| `timestamp` (index) | datetime | Timestamp of the candle/bar |
| `open` | float | Opening price |
| `high` | float | Highest price |
| `low` | float | Lowest price |
| `close` | float | Closing price |
| `volume` | float | Trading volume |

**Usage Examples:**

```python
# Cryptocurrency
crypto = CryptoData(exchange="binance")
df = crypto.get_data("BTC/USDT", "1h", "2024-01-01", "2024-01-31")

# Stocks
stocks = StocksData(api_key="your_key")
df = stocks.get_data("AAPL", "1d", "2024-01-01", "2024-12-31")

# Forex
forex = ForexData(api_key="your_key")
df = forex.get_data("EUR/USD", "5m", "2024-01-01", "2024-01-02")

# Access the data
print(df.head())
#                          open     high      low    close      volume
# timestamp                                                              
# 2024-01-01 00:00:00  42258.00  42300.00  42150.00  42180.00  1234.56
# 2024-01-01 01:00:00  42180.00  42400.00  42170.00  42350.00  2345.67
```

## Caching

The library automatically caches downloaded data in the `cache/` directory with the following structure:

```
cache/
├── crypto/
│   └── binance_BTCUSDT_1h_20240101_20240102.csv
├── stocks/
│   └── XNYS_AAPL_1h_20240101_20240102.csv
└── forex/
    └── XNYS_EURUSD_1h_20240101_20240102.csv
```

Cached files are automatically used on subsequent requests for the same parameters, reducing API calls and improving performance.

## Acknowledgments

- [CCXT](https://github.com/ccxt/ccxt) - Cryptocurrency exchange library
- [Polygon.io](https://polygon.io/) - Stock and forex data API
- [Pandas](https://pandas.pydata.org/) - Data analysis library

## Support

If you encounter any issues or have questions, please open an issue on GitHub.

---

**Note**: This library is for educational and research purposes. Always verify data accuracy before using it for trading decisions.

