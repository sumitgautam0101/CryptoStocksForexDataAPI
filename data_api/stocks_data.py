import os
import sys 
import time 
import pandas as pd
from datetime import datetime, timedelta, timezone
from massive import RESTClient

"""
1. Initialize Polygon client with API key
2. Check if the symbol is supported
3. Check if the data already exists in the cache
4. If not, fetch the data from Polygon API
5. Process the data and save in the cache
    If data can't be fetched from API then return error with status
6. Return the data
"""

# StocksData class - responsible for fetching and processing stock data using Polygon API
class StocksData:
    def __init__(self, exchange="XNYS", **kwargs):
        try:        
            # Initialize Polygon client
            if kwargs.get("api_key") is None:
                raise ValueError("API key(api_key='xxxx') is required for Polygon API")
            
            self.client = RESTClient(**kwargs)
            
            # Map timeframes to Polygon API format
            self.__timeframe_map = {
                '1m': {'multiplier': 1, 'timespan': 'minute'},
                '5m': {'multiplier': 5, 'timespan': 'minute'},
                '15m': {'multiplier': 15, 'timespan': 'minute'},
                '30m': {'multiplier': 30, 'timespan': 'minute'},
                '1h': {'multiplier': 1, 'timespan': 'hour'},
                '2h': {'multiplier': 2, 'timespan': 'hour'},
                '4h': {'multiplier': 4, 'timespan': 'hour'},
                '1d': {'multiplier': 1, 'timespan': 'day'},
                '1w': {'multiplier': 1, 'timespan': 'week'},
                '1M': {'multiplier': 1, 'timespan': 'month'},
            }
            
            self.exchange = exchange
            self.cache_folder = "stocks"
            
        except Exception as e:
            print(f"Error initializing StocksData: {e}")
            sys.exit(1)

    @property
    def exchange_symbols(self):
        """Return a list of available symbols from Polygon API"""
        try:
            # Fetch all tickers from Polygon API
            tickers = []
            
            # Get active tickers (stocks)
            ticker_response = self.client.list_tickers(
                market="stocks",
                exchange=self.exchange,
                type="CS",
                active=True,
                limit=1000  # Limit to avoid overwhelming response
            )
            flag = 1            
            for ticker in ticker_response:
                tickers.append(ticker.ticker)
                if flag < 100:
                    flag += 1
                    time.sleep(0.1)
                else:
                    break
            
            return tickers
            
        except Exception as e:
            print(f"Error fetching symbols from Polygon API: {e}")
    
    @property
    def exchange_timeframes(self):
        """Return available timeframes"""
        return list(self.__timeframe_map.keys())
    
    def get_data(self, symbol, timeframe="1h", start_date="2024-01-01", end_date="2024-01-02"):
        """Check the cache folder for the data otherwise fetch it from the API and save it in the cache"""

        try:
            # Validate symbol format (remove any exchange prefix if present)
            self.symbol = symbol.upper().replace('.', '')
            
            # Validate timeframe
            if timeframe not in self.__timeframe_map:
                raise ValueError(f"Timeframe '{timeframe}' is not supported. Available: {list(self.__timeframe_map.keys())}")
            
            # Set instance variables for this request
            self.timeframe = timeframe
            self.start_date = start_date
            self.end_date = end_date
            self.data_file = f"{self.exchange}_{self.symbol}_{self.timeframe}_{self.start_date.replace('-', '')}_{self.end_date.replace('-', '')}.csv"
            
            cache_dir = os.path.join("cache", self.cache_folder)
            cache_path = os.path.join(cache_dir, self.data_file)
            
            if os.path.exists(cache_path):
                data: pd.DataFrame = self.fetch_data_from_cache()
            else:
                data: pd.DataFrame = self.fetch_data_from_exchange()
                self.save_data_to_cache(data)

            return data
        except Exception as e:
            print(f"Error fetching data from Polygon API: {e}")

    def fetch_data_from_exchange(self):
        """
        Fetch the data from Polygon API until the data is complete
        """
        print(f"Fetching data for {self.symbol} from {self.start_date} to {self.end_date}")

        all_aggs_data = []
        
        # Get timeframe configuration
        timeframe_config = self.__timeframe_map[self.timeframe]
        multiplier = timeframe_config['multiplier']
        timespan = timeframe_config['timespan']
        
        try:
            # Fetch aggregates (bars) data from Polygon API
            aggs = self.client.list_aggs(
                ticker=self.symbol,
                multiplier=multiplier,
                timespan=timespan,
                from_=self.start_date,
                to=self.end_date,
                limit=50000  # Maximum limit for Polygon API
            )
            
            # Convert generator to list
            for agg in aggs:
                all_aggs_data.append([
                    agg.timestamp,
                    agg.open,
                    agg.high,
                    agg.low,
                    agg.close,
                    agg.volume
                ])
                
        except Exception as e:
            print(f"Error fetching data from Polygon API: {e}")
            raise ValueError(f"Failed to fetch data for {self.symbol}: {e}")
        
        if not all_aggs_data:
            raise ValueError(f"No data found for {self.symbol} in the specified date range")
        
        # Convert to DataFrame
        data = pd.DataFrame(all_aggs_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # Convert timestamp to datetime
        data['timestamp'] = pd.to_datetime(data['timestamp'], unit='ms')
        
        # Set timestamp as index
        data.set_index('timestamp', inplace=True)
        
        # Remove duplicate timestamps (just in case)
        data = data[~data.index.duplicated(keep='first')]
        
        # Sort by timestamp
        data.sort_index(inplace=True)
        
        print(f"Successfully fetched {len(data)} bars")
        
        return data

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
        
        print(f"Saving stocks data to cache: {cache_path}")
        data.to_csv(cache_path)
        
        print(f"Stocks data saved successfully to {cache_path}")
    