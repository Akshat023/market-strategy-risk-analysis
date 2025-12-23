"""
Market regime detection using technical indicators
"""
import pandas as pd
import numpy as np
class RegimeDetector:
    """
    Classifies market conditions as TRENDING or MEAN_REVERTING.
    
    Trading Perspective:
    - Trending markets: Momentum strategies work, mean reversion fails
    - Sideways markets: Mean reversion works, momentum gets whipsawed
    - We use ADX to measure trend strength objectively
    """
    
    def __init__(self, adx_period: int = 14, adx_threshold: int = 25):
        self.adx_period = adx_period
        self.adx_threshold = adx_threshold
    
    def calculate_adx(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate Average Directional Index (ADX).
        
        Why ADX: Measures trend strength (0-100), not direction.
        - ADX > 25: Strong trend (use momentum strategies)
        - ADX < 25: Weak trend (use mean reversion)
        """
        high = df['High']
        low = df['Low']
        close = df['Adj Close']
        
        # True Range
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Directional Movement
        plus_dm = high - high.shift(1)
        minus_dm = low.shift(1) - low
        
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0
        plus_dm[(plus_dm < minus_dm)] = 0
        minus_dm[(minus_dm < plus_dm)] = 0
        
        # Smooth with Wilder's moving average
        atr = tr.rolling(window=self.adx_period).mean()
        plus_di = 100 * (plus_dm.rolling(window=self.adx_period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=self.adx_period).mean() / atr)
        
        # ADX calculation
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=self.adx_period).mean()
        
        return adx
    
    def detect_regime(self, df: pd.DataFrame) -> pd.Series:
        """
        Classify each day as TRENDING or MEAN_REVERTING.
        Returns regime as of YESTERDAY (no lookahead bias).
        """
        adx = self.calculate_adx(df)
        
        # Shift by 1: Use yesterday's regime to decide today's strategy
        regime = (adx > self.adx_threshold).shift(1)
        regime = regime.map({True: 'TRENDING', False: 'MEAN_REVERTING'})
        
        return regime