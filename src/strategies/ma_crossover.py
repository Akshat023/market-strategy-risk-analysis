# ============================================================================
# STRATEGY 1: MOVING AVERAGE CROSSOVER
# ============================================================================
import pandas as pd
class MovingAverageCrossover:
    """
    Trend-following strategy using two moving averages.
    
    Trading Logic:
    - BUY: Fast MA crosses above Slow MA → Momentum building
    - SELL: Fast MA crosses below Slow MA → Momentum fading
    """
    
    def __init__(self, fast_period: int = 50, slow_period: int = 200):
        self.fast_period = fast_period
        self.slow_period = slow_period
    
    def generate_signals(self, prices: pd.Series) -> pd.DataFrame:
        """Generate buy/sell signals based on MA crossover."""
        signals = pd.DataFrame(index=prices.index)
        signals['price'] = prices
        
        # Calculate moving averages
        signals['fast_ma'] = prices.rolling(window=self.fast_period, min_periods=self.fast_period).mean()
        signals['slow_ma'] = prices.rolling(window=self.slow_period, min_periods=self.slow_period).mean()
        
        # Generate signals (no lookahead)
        signals['signal'] = 0
        signals.loc[signals['fast_ma'] > signals['slow_ma'], 'signal'] = 1
        signals.loc[signals['fast_ma'] <= signals['slow_ma'], 'signal'] = 0
        
        # Detect crossover events
        signals['position'] = signals['signal'].diff()
        
        return signals