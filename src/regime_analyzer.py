# ============================================================================
# REGIME PERFORMANCE ANALYZER
# ============================================================================
import pandas as pd
from typing import Dict
from src.performance_analytics import PerformanceAnalytics
class RegimeAnalyzer:
    """
    Analyzes strategy performance across different market regimes.
    
    Trading Perspective:
    - Does momentum work better in trends? (It should!)
    - Does mean reversion work better in sideways markets? (It should!)
    - Where are we losing money? (Tells us when to turn strategies off)
    """
    
    @staticmethod
    def analyze_by_regime(trades: list, regime: pd.Series) -> Dict[str, Dict]:
        """
        Calculate performance metrics separately for each regime.
        
        Why: Reveals strategy's strengths and weaknesses.
        
        Trader interpretation:
        - MA Crossover with Sharpe 2.0 in trending, -0.5 in sideways
          → Turn it OFF in choppy markets!
        - Mean Reversion with Sharpe -1.0 in trending, 1.5 in sideways
          → Only use when ADX < 25!
        """
        if not trades:
            return {}
        
        trades_df = pd.DataFrame(trades)
        
        regime_performance = {}
        
        for regime_type in ['TRENDING', 'MEAN_REVERTING']:
            regime_trades = trades_df[trades_df['regime'] == regime_type]
            
            if len(regime_trades) == 0:
                continue
            
            total_pnl = regime_trades['pnl'].sum()
            win_rate = (regime_trades['pnl'] > 0).mean()
            avg_return = regime_trades['return'].mean()
            avg_win = regime_trades[regime_trades['pnl'] > 0]['return'].mean() if any(regime_trades['pnl'] > 0) else 0
            avg_loss = regime_trades[regime_trades['pnl'] < 0]['return'].mean() if any(regime_trades['pnl'] < 0) else 0
            
            # Calculate Sharpe for this regime
            returns = regime_trades['return']
            sharpe = PerformanceAnalytics.calculate_sharpe_ratio(returns) if len(returns) > 1 else 0
            
            regime_performance[regime_type] = {
                'num_trades': len(regime_trades),
                'total_pnl': total_pnl,
                'win_rate': win_rate,
                'avg_return': avg_return,
                'avg_win': avg_win,
                'avg_loss': avg_loss,
                'sharpe_ratio': sharpe,
                'profit_factor': abs(avg_win / avg_loss) if avg_loss != 0 else 0
            }
        
        return regime_performance
