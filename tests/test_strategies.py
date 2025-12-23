"""
Unit tests for trading strategies

Tests:
- Signal generation logic
- Edge cases (insufficient data)
- Signal correctness
"""

import pytest
import pandas as pd
import numpy as np
import sys
sys.path.append('..')

from src.strategies.ma_crossover import MovingAverageCrossover
from src.strategies.mean_reversion import MeanReversion


class TestMovingAverageCrossover:
    """Test suite for MA Crossover strategy"""
    
    def test_initialization(self):
        """Test strategy initializes with correct parameters"""
        strategy = MovingAverageCrossover(fast_period=50, slow_period=200)
        
        assert strategy.fast_period == 50
        assert strategy.slow_period == 200
    
    def test_signal_generation(self):
        """Test signal generation produces valid output"""
        # Create sample price data
        dates = pd.date_range('2020-01-01', periods=300, freq='D')
        prices = pd.Series(np.random.randn(300).cumsum() + 100, index=dates)
        
        strategy = MovingAverageCrossover(fast_period=20, slow_period=50)
        signals = strategy.generate_signals(prices)
        
        assert isinstance(signals, pd.DataFrame)
        assert 'signal' in signals.columns
        assert 'fast_ma' in signals.columns
        assert 'slow_ma' in signals.columns
        assert 'position' in signals.columns
    
    def test_signal_values(self):
        """Test that signals are either 0 or 1"""
        dates = pd.date_range('2020-01-01', periods=300, freq='D')
        prices = pd.Series(np.random.randn(300).cumsum() + 100, index=dates)
        
        strategy = MovingAverageCrossover(fast_period=20, slow_period=50)
        signals = strategy.generate_signals(prices)
        
        # Signal should only be 0 or 1
        valid_signals = signals['signal'].dropna()
        assert all(valid_signals.isin([0, 1]))
    
    def test_insufficient_data(self):
        """Test behavior with insufficient data"""
        # Only 10 days of data (less than slow_period)
        dates = pd.date_range('2020-01-01', periods=10, freq='D')
        prices = pd.Series(np.random.randn(10).cumsum() + 100, index=dates)
        
        strategy = MovingAverageCrossover(fast_period=20, slow_period=50)
        signals = strategy.generate_signals(prices)
        
        # Should have NaN for moving averages
        assert signals['slow_ma'].isna().all()


class TestMeanReversion:
    """Test suite for Mean Reversion strategy"""
    
    def test_initialization(self):
        """Test strategy initializes correctly"""
        strategy = MeanReversion(lookback_period=20, entry_z=2.0, exit_z=0.5)
        
        assert strategy.lookback_period == 20
        assert strategy.entry_z == 2.0
        assert strategy.exit_z == 0.5
    
    def test_zscore_calculation(self):
        """Test z-score calculation is correct"""
        prices = pd.Series([100, 102, 98, 101, 99, 103, 97, 100, 102, 98])
        
        strategy = MeanReversion(lookback_period=5)
        zscore = strategy.calculate_zscore(prices)
        
        assert isinstance(zscore, pd.Series)
        assert len(zscore) == len(prices)
        
        # Z-score should be standardized (roughly mean 0, std 1)
        valid_zscores = zscore.dropna()
        if len(valid_zscores) > 0:
            assert abs(valid_zscores.mean()) < 1.0  # Roughly centered
    
    def test_signal_generation(self):
        """Test signal generation"""
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        
        # Create oscillating price series
        prices = pd.Series(
            100 + 10 * np.sin(np.linspace(0, 4*np.pi, 100)) + np.random.randn(100),
            index=dates
        )
        
        strategy = MeanReversion(lookback_period=20, entry_z=1.5)
        signals = strategy.generate_signals(prices)
        
        assert isinstance(signals, pd.DataFrame)
        assert 'signal' in signals.columns
        assert 'zscore' in signals.columns
        assert 'position' in signals.columns
    
    def test_entry_exit_logic(self):
        """Test that entries occur at extreme z-scores"""
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        
        # Create data with clear mean reversion pattern
        prices = pd.Series(
            100 + 20 * np.sin(np.linspace(0, 4*np.pi, 100)),
            index=dates
        )
        
        strategy = MeanReversion(lookback_period=20, entry_z=1.5)
        signals = strategy.generate_signals(prices)
        
        # Check that entry signals occur when z-score is extreme
        entries = signals[signals['position'] == 1]
        if len(entries) > 0:
            entry_zscores = signals.loc[entries.index, 'zscore']
            assert all(entry_zscores < -1.0)  # Oversold


if __name__ == "__main__":
    pytest.main([__file__, '-v'])