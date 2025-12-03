import os, sys

# Check if the cache directories exist and create them
cache_dirs = ["cache", "cache/crypto", "cache/stocks", "cache/forex"]
for cache_dir in cache_dirs:
    if not os.path.exists(cache_dir):
        os.makedirs(cache_dir, exist_ok=True)

# Import the data classes
from .crypto_data import CryptoData
from .stocks_data import StocksData
from .forex_data import ForexData


"""
TODO: Make StocksData and ForexData API more stable.
TODO: Polygoin.io uses EST timezone but we need to use UTC for standardization with crypto API.
"""