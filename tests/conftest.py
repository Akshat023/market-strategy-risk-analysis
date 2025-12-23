"""
Shared pytest fixtures for all tests
"""

import pytest
import pandas as pd
import numpy as np


@pytest.fixture
def sample_price_data():
    """Generate sample price data for testing"""
    dates = pd.date_range('2020-01-01', periods=300, freq='D')
    prices = pd.Series(
        np.random.randn(300).cumsum() + 100,
        index=dates,
        name='Adj Close'
    )
    return prices


@pytest.fixture
def sample_ohlcv_data():
    """Generate sample OHLCV data for testing"""
    dates = pd.date_range('2020-01-01', periods=100, freq='D')
    
    close_prices = np.random.randn(100).cumsum() + 100
    
    df = pd.DataFrame({
        'Open': close_prices + np.random.randn(100) * 2,
        'High': close_prices + abs(np.random.randn(100) * 3),
        'Low': close_prices - abs(np.random.randn(100) * 3),
        'Close': close_prices,
        'Volume': np.random.randint(1000000, 10000000, 100),
        'Adj Close': close_prices
    }, index=dates)
    
    return df