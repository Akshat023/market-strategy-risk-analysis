"""
Unit tests for data acquisition module

Tests:
- Data loading functionality
- Data quality checks
- Error handling
"""

import pytest
import pandas as pd
import sys
sys.path.append('..')

from src.data_acquisition import DataLoader


class TestDataLoader:
    """Test suite for DataLoader class"""
    
    def test_initialization(self):
        """Test DataLoader initializes correctly"""
        loader = DataLoader(
            tickers=['SPY'],
            start_date='2023-01-01',
            end_date='2023-12-31'
        )
        
        assert loader.tickers == ['SPY']
        assert loader.start_date == '2023-01-01'
        assert loader.end_date == '2023-12-31'
        assert isinstance(loader.data, dict)
        assert len(loader.data) == 0  # No data loaded yet
    
    def test_fetch_data_success(self):
        """Test successful data fetching"""
        loader = DataLoader(['SPY'], '2023-01-01', '2023-01-31')
        data = loader.fetch_data()
        
        assert 'SPY' in data
        assert isinstance(data['SPY'], pd.DataFrame)
        assert len(data['SPY']) > 0
        assert 'Adj Close' in data['SPY'].columns
    
    def test_get_price_series(self):
        """Test price series extraction"""
        loader = DataLoader(['SPY'], '2023-01-01', '2023-01-31')
        loader.fetch_data()
        
        prices = loader.get_price_series('SPY')
        
        assert isinstance(prices, pd.Series)
        assert len(prices) > 0
        assert prices.name == 'Adj Close'
    
    def test_get_price_series_invalid_ticker(self):
        """Test error handling for invalid ticker"""
        loader = DataLoader(['SPY'], '2023-01-01', '2023-01-31')
        loader.fetch_data()
        
        with pytest.raises(KeyError):
            loader.get_price_series('INVALID')
    
    def test_data_columns_present(self):
        """Test that required columns are present"""
        loader = DataLoader(['SPY'], '2023-01-01', '2023-01-31')
        data = loader.fetch_data()
        
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume', 'Adj Close', 'returns']
        
        for col in required_columns:
            assert col in data['SPY'].columns, f"Missing column: {col}"
    
    def test_no_missing_prices(self):
        """Test that price data has no missing values after forward fill"""
        loader = DataLoader(['SPY'], '2023-01-01', '2023-01-31')
        data = loader.fetch_data()
        
        assert data['SPY']['Adj Close'].isna().sum() == 0


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, '-v'])