# ============================================================================
# PERFORMANCE ANALYTICS MODULE
# ============================================================================
import pandas as pd
import numpy as np
class PerformanceAnalytics:
    """
    Calculates comprehensive performance metrics for trading strategies.
    
    Trading Perspective:
    - Returns: How much money did we make?
    - Sharpe: Are we being compensated for the risk taken?
    - Drawdown: How much pain did we endure?
    - Win Rate: How often are we right?
    """
    
    @staticmethod
    def calculate_equity_curve(trades: list, initial_capital: float, 
                              dates: pd.DatetimeIndex, prices: pd.Series) -> pd.DataFrame:
        """
        Build equity curve from trade history.
        
        Why: Shows portfolio value over time, visualizes growth and drawdowns.
        Trader interpretation: "Is my capital growing steadily or erratically?"
        """
        equity_curve = pd.DataFrame(index=dates)
        equity_curve['equity'] = initial_capital
        equity_curve['position_value'] = 0.0
        equity_curve['cash'] = initial_capital
        
        current_position = None
        cash = initial_capital
        
        trades_df = pd.DataFrame(trades)
        
        for date in dates:
            # Check for trade entries
            entries = trades_df[trades_df['entry_date'] == date]
            if not entries.empty and current_position is None:
                trade = entries.iloc[0]
                current_position = {
                    'shares': trade['shares'],
                    'entry_price': trade['entry_price']
                }
                cash -= trade['shares'] * trade['entry_price']
            
            # Check for trade exits
            exits = trades_df[trades_df['exit_date'] == date]
            if not exits.empty and current_position is not None:
                trade = exits.iloc[0]
                cash += trade['shares'] * trade['exit_price']
                current_position = None
            
            # Calculate position value
            if current_position is not None and date in prices.index:
                position_value = current_position['shares'] * prices.loc[date]
            else:
                position_value = 0.0
            
            equity_curve.loc[date, 'cash'] = cash
            equity_curve.loc[date, 'position_value'] = position_value
            equity_curve.loc[date, 'equity'] = cash + position_value
        
        return equity_curve
    
    @staticmethod
    def calculate_drawdown(equity_curve: pd.Series) -> pd.DataFrame:
        """
        Calculate drawdown series from equity curve.
        
        Why: Measures peak-to-trough decline - "unrealized loss from the top."
        
        Trader interpretation:
        - Max Drawdown 10%: "I was down 10% at worst - can I stomach that?"
        - Drawdown duration: "How long was I underwater before recovery?"
        - Current drawdown: "Am I at a peak or in a hole right now?"
        
        Mental model: If you bought at the peak, what % would you be down?
        """
        drawdown_df = pd.DataFrame(index=equity_curve.index)
        drawdown_df['equity'] = equity_curve
        
        # Running maximum (peak equity so far)
        drawdown_df['peak'] = equity_curve.cummax()
        
        # Drawdown in dollars
        drawdown_df['drawdown_dollar'] = drawdown_df['equity'] - drawdown_df['peak']
        
        # Drawdown in percentage
        drawdown_df['drawdown_pct'] = drawdown_df['drawdown_dollar'] / drawdown_df['peak']
        
        # Mark new peaks (drawdown = 0)
        drawdown_df['is_peak'] = drawdown_df['drawdown_pct'] == 0
        
        return drawdown_df
    
    @staticmethod
    def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0, 
                              periods_per_year: int = 252) -> float:
        """
        Calculate annualized Sharpe ratio.
        
        Why: Risk-adjusted return metric - "return per unit of volatility."
        
        Trader interpretation:
        - Sharpe < 0: Losing money on average
        - Sharpe 0-1: Barely beating cash, high volatility
        - Sharpe 1-2: Good - getting paid for risk taken
        - Sharpe > 2: Excellent - institutional quality
        - Sharpe > 3: Suspicious - likely overfitting or lucky
        
        Formula: (Return - Risk-Free) / Volatility
        Mental model: "How many units of return per unit of pain?"
        """
        excess_returns = returns - risk_free_rate / periods_per_year
        
        if len(excess_returns) < 2 or excess_returns.std() == 0:
            return 0.0
        
        sharpe = np.sqrt(periods_per_year) * excess_returns.mean() / excess_returns.std()
        return sharpe
    
    @staticmethod
    def calculate_sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.0,
                               periods_per_year: int = 252) -> float:
        """
        Calculate Sortino ratio (penalizes downside volatility only).
        
        Why: Sharpe penalizes upside volatility equally - we don't care about that!
        Sortino only looks at downside deviation.
        
        Trader interpretation:
        - Higher than Sharpe: Strategy has positive skew (big wins, small losses)
        - Much lower than Sharpe: Strategy has negative skew (small wins, big losses)
        """
        excess_returns = returns - risk_free_rate / periods_per_year
        downside_returns = excess_returns[excess_returns < 0]
        
        if len(downside_returns) < 2:
            return 0.0
        
        downside_std = downside_returns.std()
        if downside_std == 0:
            return 0.0
        
        sortino = np.sqrt(periods_per_year) * excess_returns.mean() / downside_std
        return sortino
    
    @staticmethod
    def calculate_calmar_ratio(total_return: float, max_drawdown: float, 
                              years: float) -> float:
        """
        Calculate Calmar ratio (annualized return / max drawdown).
        
        Why: "Return per unit of worst pain endured."
        
        Trader interpretation:
        - Calmar > 1: Making more annually than worst drawdown
        - Calmar > 3: Excellent - small drawdowns, good returns
        - Compare to Sharpe: If Calmar >> Sharpe, drawdowns are shallow but frequent
        """
        if max_drawdown == 0:
            return 0.0
        
        annual_return = (1 + total_return) ** (1 / years) - 1
        calmar = annual_return / abs(max_drawdown)
        return calmar
