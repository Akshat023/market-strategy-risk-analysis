"""
Data acquisition and preprocessing module
"""
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime
import warnings
import time
warnings.filterwarnings('ignore')


class DataLoader:
    """
    Handles data acquisition and preprocessing.
    
    Trading Perspective:
    - We need clean, survivorship-bias-free data
    - All calculations must use only past data (no lookahead)
    - Missing data must be forward-filled (market closures)
    """
    
    def __init__(self, tickers: list, start_date: str, end_date: str):
        self.tickers = tickers
        self.start_date = start_date
        self.end_date = end_date
        self.data = {}
    
    def fetch_data(self):
        """
        Download price data from Yahoo Finance with retry logic.
        
        Why: We use adjusted close to account for splits/dividends.
        This prevents false signals from corporate actions.
        """
        print("Fetching market data...")
        
        for ticker in self.tickers:
            max_retries = 3
            retry_count = 0
            
            while retry_count < max_retries:
                try:
                    # Method 1: Try Ticker().history() - more reliable
                    stock = yf.Ticker(ticker)
                    df = stock.history(start=self.start_date, end=self.end_date, auto_adjust=False)
                    
                    if df.empty:
                        print(f"⚠️  No data returned for {ticker}, trying alternative method...")
                        # Method 2: Try download() as fallback
                        df = yf.download(ticker, start=self.start_date, end=self.end_date, 
                                        progress=False, auto_adjust=False)
                    
                    if df.empty:
                        retry_count += 1
                        print(f"⚠️  Attempt {retry_count}/{max_retries} failed for {ticker}, retrying in 2 seconds...")
                        time.sleep(2)
                        continue
                    
                    # Handle multi-index columns (sometimes yfinance returns this)
                    if isinstance(df.columns, pd.MultiIndex):
                        df.columns = df.columns.droplevel(1)
                    
                    # Ensure required columns exist
                    required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
                    for col in required_columns:
                        if col not in df.columns:
                            raise ValueError(f"Missing required column: {col}")
                    
                    # Create Adj Close if it doesn't exist
                    if 'Adj Close' not in df.columns:
                        df['Adj Close'] = df['Close']
                    
                    # Rename columns to ensure consistency
                    df = df.rename(columns={
                        'Open': 'Open',
                        'High': 'High',
                        'Low': 'Low',
                        'Close': 'Close',
                        'Volume': 'Volume',
                        'Adj Close': 'Adj Close'
                    })
                    
                    # Keep only essential columns
                    df = df[['Open', 'High', 'Low', 'Close', 'Volume', 'Adj Close']].copy()
                    
                    # Forward fill missing data (holidays/weekends)
                    df.ffill(inplace=True)
                    
                    # Backward fill any remaining NaN at the start
                    df.bfill(inplace=True)
                    
                    # Calculate simple returns
                    df['returns'] = df['Adj Close'].pct_change()
                    
                    # Remove any remaining rows with NaN
                    df.dropna(subset=['Adj Close'], inplace=True)
                    
                    if len(df) == 0:
                        raise ValueError(f"No valid data after cleaning for {ticker}")
                    
                    self.data[ticker] = df
                    print(f"✓ Loaded {ticker}: {len(df)} days")
                    break  # Success, exit retry loop
                    
                except Exception as e:
                    retry_count += 1
                    if retry_count >= max_retries:
                        print(f"✗ Failed to load {ticker} after {max_retries} attempts: {e}")
                        print(f"   Please check your internet connection and try again.")
                        # Don't add to self.data if failed
                    else:
                        print(f"⚠️  Error on attempt {retry_count}/{max_retries} for {ticker}: {e}")
                        print(f"   Retrying in 2 seconds...")
                        time.sleep(2)
        
        if len(self.data) == 0:
            raise RuntimeError(
                "Failed to load any data. Please check:\n"
                "1. Your internet connection\n"
                "2. That yfinance is installed: pip install yfinance --upgrade\n"
                "3. Try running again in a few minutes (yfinance rate limits)"
            )
        
        return self.data
    
    def get_price_series(self, ticker: str):
        """Return adjusted close prices for a ticker."""
        if ticker not in self.data:
            available = list(self.data.keys())
            raise KeyError(
                f"Ticker '{ticker}' not found in loaded data.\n"
                f"Available tickers: {available}\n"
                f"Did the data download fail? Check messages above."
            )
        
        return self.data[ticker]['Adj Close']