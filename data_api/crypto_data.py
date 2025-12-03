import os
import sys 
import time 
import ccxt
import pandas as pd
from datetime import datetime, timedelta, timezone


"""
1. Initialized exchange by checking if the crypto exchange is supported by the ccxt library
2. load markets
3. check if the symbol is supported by the exchange
4. Check if the data already exists in the cache
5. If not, fetch the data from the exchange
6. Process the data and save in the cache
    If data can't be fetched from exchnage because it doesnt exist then return error with status
7. Return the data

"""


# CryptoData class - responsible for fetching and processing crypto data
class CryptoData:
    def __init__(self, exchange="binance", **kwargs):
        try:        
            self.exchange_id = exchange.lower()
            # Check if the exchange is supported by the ccxt library
            if self.exchange_id not in ccxt.exchanges:
                raise ValueError(f"Exchange '{exchange}' is not supported by ccxt")
            
            # Set the exchnage class (equivalent to "ccxt.binance()" for example)
            exchange_class = getattr(ccxt, self.exchange_id)
            self.exchange : ccxt.Exchange = exchange_class(**kwargs)

            # Load markets
            self.markets = self.exchange.load_markets()
            
            self.cache_folder = "crypto"
        
        except Exception as e:
            print(f"Error initializing CryptoData: {e}")
            sys.exit(1)

    @property
    def exchange_symbols(self):
        return self.exchange.symbols
    
    @property
    def exchange_timeframes(self):
        return self.exchange.timeframes
    
    def get_data(self, symbol, timeframe="1h", start_date="2024-01-01", end_date="2024-01-02"):
        """Check the cache folder for the data otherwise fetch it from the exchange and save it in the cache"""
        # Validate parameters
        if symbol not in self.exchange.symbols:
            raise ValueError(f"Symbol '{symbol}' is not supported by {self.exchange_id}")
        
        if timeframe not in self.exchange.timeframes:
            raise ValueError(f"Timeframe '{timeframe}' is not supported by {self.exchange_id}")
        
        # Set instance variables for this request
        self.symbol = symbol
        self.timeframe = timeframe
        self.start_date = start_date
        self.end_date = end_date
        self.data_file = f"{self.exchange_id}_{self.symbol.replace('/', '')}_{self.timeframe}_{self.start_date.replace('-', '')}_{self.end_date.replace('-', '')}.csv"
        
        cache_dir = os.path.join("cache", self.cache_folder)
        cache_path = os.path.join(cache_dir, self.data_file)
        
        if os.path.exists(cache_path):
            data: pd.DataFrame = self.fetch_data_from_cache()
        else:
            data: pd.DataFrame = self.fetch_data_from_exchange()
            self.save_data_to_cache(data)

        return data

    def fetch_data_from_exchange(self):
        """
        Recursively fetch the data from the exchange until the data is complete
        """
        start_date_timestamp = int(pd.to_datetime(self.start_date).timestamp() * 1000) # Convert to milliseconds
        end_date_timestamp = int(pd.to_datetime(self.end_date).timestamp() * 1000) # Convert to milliseconds

        print(f"Fetching data for {self.symbol} from {self.start_date} to {self.end_date}")

        all_ohlcv_data = []
        current_timestamp = start_date_timestamp
        
        # Get the timeframe in milliseconds for pagination
        timeframe_ms = self._get_timeframe_ms(self.timeframe)
        
        # Fetch data in chunks (most exchanges limit to 500-1000 candles per request)
        limit = 1000  # Maximum number of candles per request
        
        while current_timestamp < end_date_timestamp:
            try:
                print(f"Fetching data from {datetime.fromtimestamp(current_timestamp/1000)} to {datetime.fromtimestamp(min(current_timestamp + (limit * timeframe_ms), end_date_timestamp)/1000)}")
                
                # Fetch OHLCV data from the exchange
                ohlcv = self.exchange.fetch_ohlcv(
                    symbol=self.symbol,
                    timeframe=self.timeframe,
                    since=current_timestamp,
                    limit=limit
                )
                
                if not ohlcv:
                    print("No more data available")
                    break
                
                # Filter data to not exceed end_date
                filtered_ohlcv = [candle for candle in ohlcv if candle[0] <= end_date_timestamp]
                all_ohlcv_data.extend(filtered_ohlcv)
                
                # Update current timestamp for next iteration
                if len(ohlcv) < limit:
                    # We've reached the end of available data
                    break
                else:
                    # Move to the next batch (add 1ms to avoid duplicate data)
                    current_timestamp = ohlcv[-1][0] + timeframe_ms
                
                # Rate limiting to avoid hitting exchange limits
                time.sleep(self.exchange.rateLimit / 1000)
                
            except ccxt.BaseError as e:
                print(f"Error fetching data: {e}")
                # Exponential backoff on error
                time.sleep(2)
                continue
            except Exception as e:
                print(f"Unexpected error: {e}")
                break
        
        if not all_ohlcv_data:
            raise ValueError(f"No data found for {self.symbol} in the specified date range")
        
        # Convert to DataFrame
        data = pd.DataFrame(all_ohlcv_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # Convert timestamp to datetime
        data['timestamp'] = pd.to_datetime(data['timestamp'], unit='ms')
        
        # Set datetime as index
        data.set_index('timestamp', inplace=True)
        
        # Remove duplicate timestamps (just in case)
        data = data[~data.index.duplicated(keep='first')]
        
        # Sort by datetime
        data.sort_index(inplace=True)
        
        print(f"Successfully fetched {len(data)} candles")
        
        return data
    
    def _get_timeframe_ms(self, timeframe):
        """Convert timeframe string to milliseconds"""
        timeframe_map = {
            '1m': 60 * 1000,
            '3m': 3 * 60 * 1000,
            '5m': 5 * 60 * 1000,
            '15m': 15 * 60 * 1000,
            '30m': 30 * 60 * 1000,
            '1h': 60 * 60 * 1000,
            '2h': 2 * 60 * 60 * 1000,
            '4h': 4 * 60 * 60 * 1000,
            '6h': 6 * 60 * 60 * 1000,
            '8h': 8 * 60 * 60 * 1000,
            '12h': 12 * 60 * 60 * 1000,
            '1d': 24 * 60 * 60 * 1000,
            '3d': 3 * 24 * 60 * 60 * 1000,
            '1w': 7 * 24 * 60 * 60 * 1000,
            '1M': 30 * 24 * 60 * 60 * 1000,
        }
        return timeframe_map.get(timeframe, 60 * 60 * 1000)  # Default to 1 hour

    def fetch_data_from_cache(self):
        """Load data from cache file"""
        cache_dir = os.path.join("cache", self.cache_folder)
        cache_path = os.path.join(cache_dir, self.data_file)
        
        if not os.path.exists(cache_path):
            raise FileNotFoundError(f"Cache file {cache_path} not found")
        
        print(f"Loading data from cache: {cache_path}")
        data = pd.read_csv(cache_path, index_col='timestamp', parse_dates=True)
        
        return data

    def save_data_to_cache(self, data: pd.DataFrame):
        """Save data to cache file"""
        # Create cache directory if it doesn't exist
        cache_dir = os.path.join("cache", self.cache_folder)
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir, exist_ok=True)
        
        cache_path = os.path.join(cache_dir, self.data_file)
        
        print(f"Saving data to cache: {cache_path}")
        data.to_csv(cache_path)
        
        print(f"Data saved successfully to {cache_path}")



    



        
