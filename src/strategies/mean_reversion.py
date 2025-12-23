# ============================================================================
# STRATEGY 2: MEAN REVERSION (Z-SCORE)
# ============================================================================
import pandas as pd
class MeanReversion:
    """
    Mean reversion strategy using z-scores.
    
    Trading Logic:
    - BUY: Price is significantly below mean (oversold)
    - SELL: Price returns to mean → Take profit
    """
    
    def __init__(self, lookback_period: int = 20, entry_z: float = 2.0, exit_z: float = 0.5):
        self.lookback_period = lookback_period
        self.entry_z = entry_z
        self.exit_z = exit_z
    
    def calculate_zscore(self, prices: pd.Series) -> pd.Series:
        """Calculate rolling z-score."""
        rolling_mean = prices.rolling(window=self.lookback_period).mean()
        rolling_std = prices.rolling(window=self.lookback_period).std()
        zscore = (prices - rolling_mean) / (rolling_std + 1e-9)
        return zscore
    
    def generate_signals(self, prices: pd.Series) -> pd.DataFrame:
        """Generate mean reversion signals based on z-score thresholds."""
        signals = pd.DataFrame(index=prices.index)
        signals['price'] = prices
        signals['zscore'] = self.calculate_zscore(prices)
        
        signals['signal'] = 0
        signals['position'] = 0
        
        entry_condition = signals['zscore'] < -self.entry_z
        exit_condition = signals['zscore'] > -self.exit_z
        
        in_position = False
        
        for i in range(1, len(signals)):
            if not in_position and entry_condition.iloc[i]:
                signals.loc[signals.index[i], 'signal'] = 1
                signals.loc[signals.index[i], 'position'] = 1
                in_position = True
            elif in_position and exit_condition.iloc[i]:
                signals.loc[signals.index[i], 'signal'] = 0
                signals.loc[signals.index[i], 'position'] = -1
                in_position = False
            elif in_position:
                signals.loc[signals.index[i], 'signal'] = 1
        
        return signals