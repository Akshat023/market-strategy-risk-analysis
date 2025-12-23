# ============================================================================
# ENHANCED BACKTESTING ENGINE
# ============================================================================
import pandas as pd
from typing import Dict, Optional
from src.performance_analytics import PerformanceAnalytics
from src.risk_manager import RiskManager
class Backtester:
    """
    Event-driven backtesting engine with analytics.
    """
    
    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.risk_manager = RiskManager(initial_capital)
        self.equity_curve = []
        self.trades = []
        self.current_position = None
    
    def run_backtest(self, signals: pd.DataFrame, regime: pd.Series, 
                    strategy_name: str) -> Dict:
        """Execute backtest and return comprehensive metrics."""
        equity = self.initial_capital
        position = None
        
        for date in signals.index[1:]:
            current_price = signals.loc[date, 'price']
            signal = signals.loc[date, 'signal']
            current_regime = regime.loc[date] if date in regime.index else None
            
            # Check stop loss
            if position is not None:
                if self.risk_manager.check_stop_loss(position['entry_price'], current_price):
                    pnl = position['shares'] * (current_price - position['entry_price'])
                    equity += pnl
                    
                    self.trades.append({
                        'entry_date': position['entry_date'],
                        'exit_date': date,
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'shares': position['shares'],
                        'pnl': pnl,
                        'return': pnl / (position['entry_price'] * position['shares']),
                        'exit_reason': 'STOP_LOSS',
                        'regime': current_regime
                    })
                    position = None
            
            # Process signals
            if signal == 1 and position is None:
                shares = self.risk_manager.calculate_position_size(current_price, equity)
                if shares > 0:
                    position = {
                        'entry_date': date,
                        'entry_price': current_price,
                        'shares': shares,
                        'strategy': strategy_name
                    }
            
            elif signal == 0 and position is not None:
                pnl = position['shares'] * (current_price - position['entry_price'])
                equity += pnl
                
                self.trades.append({
                    'entry_date': position['entry_date'],
                    'exit_date': date,
                    'entry_price': position['entry_price'],
                    'exit_price': current_price,
                    'shares': position['shares'],
                    'pnl': pnl,
                    'return': pnl / (position['entry_price'] * position['shares']),
                    'exit_reason': 'SIGNAL',
                    'regime': current_regime
                })
                position = None
            
            # Update equity curve
            position_value = position['shares'] * current_price if position else 0
            self.equity_curve.append({
                'date': date,
                'equity': equity + position_value,
                'regime': current_regime
            })
            
            if self.risk_manager.update_drawdown(equity):
                break
        
        return self._calculate_comprehensive_metrics(signals.index)
    
    def _calculate_comprehensive_metrics(self, dates: pd.DatetimeIndex) -> Dict:
        """Calculate all performance metrics."""
        equity_df = pd.DataFrame(self.equity_curve).set_index('date')
        returns = equity_df['equity'].pct_change().dropna()
        
        total_return = (equity_df['equity'].iloc[-1] - self.initial_capital) / self.initial_capital
        years = len(equity_df) / 252.0
        
        # Sharpe ratio
        sharpe = PerformanceAnalytics.calculate_sharpe_ratio(returns)
        sortino = PerformanceAnalytics.calculate_sortino_ratio(returns)
        
        # Drawdown analysis
        drawdown_df = PerformanceAnalytics.calculate_drawdown(equity_df['equity'])
        max_drawdown = drawdown_df['drawdown_pct'].min()
        
        # Calmar ratio
        calmar = PerformanceAnalytics.calculate_calmar_ratio(total_return, max_drawdown, years)
        
        # Trade statistics
        trades_df = pd.DataFrame(self.trades)
        win_rate = (trades_df['pnl'] > 0).mean() if len(trades_df) > 0 else 0
        avg_win = trades_df[trades_df['pnl'] > 0]['return'].mean() if any(trades_df['pnl'] > 0) else 0
        avg_loss = trades_df[trades_df['pnl'] < 0]['return'].mean() if any(trades_df['pnl'] < 0) else 0
        
        return {
            'total_return': total_return,
            'annual_return': (1 + total_return) ** (1 / years) - 1 if years > 0 else 0,
            'sharpe_ratio': sharpe,
            'sortino_ratio': sortino,
            'calmar_ratio': calmar,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'num_trades': len(self.trades),
            'avg_trade_return': trades_df['return'].mean() if len(trades_df) > 0 else 0,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': abs(avg_win / avg_loss) if avg_loss != 0 else 0,
            'equity_curve': equity_df,
            'drawdown_df': drawdown_df,
            'trades_df': trades_df
        }