"""
Real-Time Strategy Monitoring Dashboard
Monitors live market data and displays what your backtested strategies would do
in real-time without executing actual trades (paper trading monitoring).
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import time
from typing import Dict, Optional
import os
from colorama import init, Fore, Back, Style

# Initialize colorama for colored terminal output
init(autoreset=True)


class LiveMonitor:
    """
    Real-time monitoring dashboard for trading strategies.
    
    Shows:
    - Current prices
    - Market regime (TRENDING vs MEAN_REVERTING)
    - Strategy signals (BUY/SELL/HOLD)
    - Position status
    - Stop loss levels
    - Performance metrics
    """
    
    def __init__(self, ticker: str = 'SPY', 
                 fast_ma: int = 50, slow_ma: int = 200,
                 adx_period: int = 14, adx_threshold: int = 25):
        """
        Initialize live monitor.
        
        Args:
            ticker: Stock symbol to monitor
            fast_ma: Fast moving average period
            slow_ma: Slow moving average period
            adx_period: ADX calculation period
            adx_threshold: Threshold for regime classification
        """
        self.ticker = ticker
        self.fast_ma = fast_ma
        self.slow_ma = slow_ma
        self.adx_period = adx_period
        self.adx_threshold = adx_threshold
        
        # Trading state
        self.in_position = False
        self.entry_price = None
        self.position_size = 0
        self.stop_loss_price = None
        
        # Performance tracking
        self.paper_capital = 100000
        self.trades_log = []
        
        print(f"{Fore.CYAN}{'='*80}")
        print(f"{Fore.CYAN}LIVE STRATEGY MONITOR - {self.ticker}")
        print(f"{Fore.CYAN}{'='*80}\n")
    
    def fetch_live_data(self, period: str = '1y') -> pd.DataFrame:
        """
        Fetch latest market data.
        
        Args:
            period: Historical period to fetch (for indicators)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            stock = yf.Ticker(self.ticker)
            df = stock.history(period=period)
            
            if df.empty:
                print(f"{Fore.RED}⚠️  No data received for {self.ticker}")
                return None
            
            # Rename columns
            df = df.rename(columns={'Close': 'Close', 'High': 'High', 'Low': 'Low'})
            df['Adj Close'] = df['Close']
            
            return df
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error fetching data: {e}")
            return None
    
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate technical indicators.
        
        Args:
            df: Price data
        
        Returns:
            DataFrame with indicators added
        """
        # Moving averages
        df['fast_ma'] = df['Close'].rolling(window=self.fast_ma).mean()
        df['slow_ma'] = df['Close'].rolling(window=self.slow_ma).mean()
        
        # ADX for regime detection
        df['adx'] = self._calculate_adx(df)
        
        # Regime classification
        df['regime'] = 'MEAN_REVERTING'
        df.loc[df['adx'] > self.adx_threshold, 'regime'] = 'TRENDING'
        
        # Mean reversion indicators
        df['price_ma'] = df['Close'].rolling(window=20).mean()
        df['price_std'] = df['Close'].rolling(window=20).std()
        df['zscore'] = (df['Close'] - df['price_ma']) / (df['price_std'] + 1e-9)
        
        return df
    
    def _calculate_adx(self, df: pd.DataFrame) -> pd.Series:
        """Calculate ADX indicator."""
        high = df['High']
        low = df['Low']
        close = df['Close']
        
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
        
        # Smooth and calculate DI
        atr = tr.rolling(window=self.adx_period).mean()
        plus_di = 100 * (plus_dm.rolling(window=self.adx_period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=self.adx_period).mean() / atr)
        
        # ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=self.adx_period).mean()
        
        return adx
    
    def get_ma_signal(self, df: pd.DataFrame) -> str:
        """
        Get Moving Average Crossover signal.
        
        Returns:
            'BUY', 'SELL', or 'HOLD'
        """
        latest = df.iloc[-1]
        
        if pd.isna(latest['fast_ma']) or pd.isna(latest['slow_ma']):
            return 'HOLD'
        
        if latest['fast_ma'] > latest['slow_ma'] and not self.in_position:
            return 'BUY'
        elif latest['fast_ma'] <= latest['slow_ma'] and self.in_position:
            return 'SELL'
        else:
            return 'HOLD'
    
    def get_mr_signal(self, df: pd.DataFrame) -> str:
        """
        Get Mean Reversion signal.
        
        Returns:
            'BUY', 'SELL', or 'HOLD'
        """
        latest = df.iloc[-1]
        
        if pd.isna(latest['zscore']):
            return 'HOLD'
        
        # Entry: oversold (z-score < -2)
        if latest['zscore'] < -2.0 and not self.in_position:
            return 'BUY'
        # Exit: back to mean (z-score > -0.5)
        elif latest['zscore'] > -0.5 and self.in_position:
            return 'SELL'
        else:
            return 'HOLD'
    
    def check_stop_loss(self, current_price: float) -> bool:
        """
        Check if stop loss has been hit.
        
        Args:
            current_price: Current market price
        
        Returns:
            True if stop loss triggered
        """
        if not self.in_position or self.stop_loss_price is None:
            return False
        
        return current_price <= self.stop_loss_price
    
    def execute_paper_trade(self, signal: str, price: float):
        """
        Simulate trade execution (paper trading).
        
        Args:
            signal: 'BUY' or 'SELL'
            price: Execution price
        """
        if signal == 'BUY' and not self.in_position:
            # Calculate position size (2% risk)
            risk_amount = self.paper_capital * 0.02
            stop_loss_pct = 0.05
            self.position_size = int(risk_amount / (price * stop_loss_pct))
            
            # Enter position
            self.entry_price = price
            self.stop_loss_price = price * (1 - stop_loss_pct)
            self.in_position = True
            
            self.trades_log.append({
                'timestamp': datetime.now(),
                'action': 'BUY',
                'price': price,
                'shares': self.position_size
            })
            
            print(f"\n{Fore.GREEN}{'='*80}")
            print(f"{Fore.GREEN}🔔 PAPER TRADE EXECUTED: BUY")
            print(f"{Fore.GREEN}{'='*80}")
            print(f"{Fore.WHITE}Shares: {self.position_size}")
            print(f"{Fore.WHITE}Entry Price: ${price:.2f}")
            print(f"{Fore.WHITE}Stop Loss: ${self.stop_loss_price:.2f} ({stop_loss_pct:.1%} below entry)")
            print(f"{Fore.GREEN}{'='*80}\n")
        
        elif signal == 'SELL' and self.in_position:
            # Exit position
            pnl = self.position_size * (price - self.entry_price)
            pnl_pct = (price - self.entry_price) / self.entry_price
            
            self.paper_capital += pnl
            
            self.trades_log.append({
                'timestamp': datetime.now(),
                'action': 'SELL',
                'price': price,
                'shares': self.position_size,
                'pnl': pnl,
                'pnl_pct': pnl_pct
            })
            
            color = Fore.GREEN if pnl > 0 else Fore.RED
            print(f"\n{color}{'='*80}")
            print(f"{color}🔔 PAPER TRADE EXECUTED: SELL")
            print(f"{color}{'='*80}")
            print(f"{Fore.WHITE}Shares: {self.position_size}")
            print(f"{Fore.WHITE}Exit Price: ${price:.2f}")
            print(f"{color}P&L: ${pnl:,.2f} ({pnl_pct:.2%})")
            print(f"{Fore.WHITE}New Capital: ${self.paper_capital:,.2f}")
            print(f"{color}{'='*80}\n")
            
            # Reset position
            self.in_position = False
            self.entry_price = None
            self.position_size = 0
            self.stop_loss_price = None
    
    def display_dashboard(self, df: pd.DataFrame):
        """
        Display live monitoring dashboard in terminal.
        
        Args:
            df: DataFrame with current market data and indicators
        """
        latest = df.iloc[-1]
        current_price = latest['Close']
        
        # Clear screen (works on Windows, Mac, Linux)
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Header
        print(f"{Fore.CYAN}{Style.BRIGHT}{'='*80}")
        print(f"{Fore.CYAN}{Style.BRIGHT}LIVE STRATEGY MONITOR - {self.ticker}")
        print(f"{Fore.CYAN}{Style.BRIGHT}{'='*80}")
        print(f"{Fore.WHITE}Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Market Data
        print(f"{Fore.YELLOW}{Style.BRIGHT}MARKET DATA:")
        print(f"{Fore.WHITE}Current Price:        ${current_price:.2f}")
        print(f"{Fore.WHITE}Fast MA ({self.fast_ma}):      ${latest['fast_ma']:.2f}")
        print(f"{Fore.WHITE}Slow MA ({self.slow_ma}):     ${latest['slow_ma']:.2f}")
        print(f"{Fore.WHITE}ADX:                  {latest['adx']:.1f}")
        
        # Regime
        regime = latest['regime']
        regime_color = Fore.GREEN if regime == 'TRENDING' else Fore.MAGENTA
        print(f"{regime_color}Market Regime:        {regime}")
        
        # Signals
        ma_signal = self.get_ma_signal(df)
        mr_signal = self.get_mr_signal(df)
        
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}STRATEGY SIGNALS:")
        
        # MA Crossover signal
        ma_color = Fore.GREEN if ma_signal == 'BUY' else Fore.RED if ma_signal == 'SELL' else Fore.WHITE
        print(f"{ma_color}MA Crossover:         {ma_signal}")
        
        # Mean Reversion signal
        mr_color = Fore.GREEN if mr_signal == 'BUY' else Fore.RED if mr_signal == 'SELL' else Fore.WHITE
        print(f"{mr_color}Mean Reversion:       {mr_signal} (z-score: {latest['zscore']:.2f})")
        
        # Position Status
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}POSITION STATUS:")
        if self.in_position:
            unrealized_pnl = self.position_size * (current_price - self.entry_price)
            unrealized_pct = (current_price - self.entry_price) / self.entry_price
            pnl_color = Fore.GREEN if unrealized_pnl > 0 else Fore.RED
            
            print(f"{Fore.GREEN}Status:               IN POSITION")
            print(f"{Fore.WHITE}Entry Price:          ${self.entry_price:.2f}")
            print(f"{Fore.WHITE}Position Size:        {self.position_size} shares")
            print(f"{Fore.WHITE}Stop Loss:            ${self.stop_loss_price:.2f}")
            print(f"{pnl_color}Unrealized P&L:       ${unrealized_pnl:,.2f} ({unrealized_pct:.2%})")
            
            # Check stop loss
            if self.check_stop_loss(current_price):
                print(f"{Fore.RED}{Style.BRIGHT}⚠️  STOP LOSS HIT!")
        else:
            print(f"{Fore.WHITE}Status:               FLAT (No position)")
        
        # Paper Trading Performance
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}PAPER TRADING PERFORMANCE:")
        print(f"{Fore.WHITE}Capital:              ${self.paper_capital:,.2f}")
        print(f"{Fore.WHITE}Total Trades:         {len([t for t in self.trades_log if t['action'] == 'SELL'])}")
        
        if len(self.trades_log) > 0:
            closed_trades = [t for t in self.trades_log if 'pnl' in t]
            if closed_trades:
                total_pnl = sum(t['pnl'] for t in closed_trades)
                win_rate = sum(1 for t in closed_trades if t['pnl'] > 0) / len(closed_trades)
                pnl_color = Fore.GREEN if total_pnl > 0 else Fore.RED
                
                print(f"{pnl_color}Total P&L:            ${total_pnl:,.2f}")
                print(f"{Fore.WHITE}Win Rate:             {win_rate:.1%}")
        
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"{Fore.WHITE}Press Ctrl+C to stop monitoring\n")
    
    def run_live(self, update_interval: int = 60):
        """
        Run live monitoring loop.
        
        Args:
            update_interval: Seconds between updates
        """
        print(f"{Fore.YELLOW}Starting live monitor...")
        print(f"{Fore.WHITE}Update interval: {update_interval} seconds")
        print(f"{Fore.WHITE}Market: {self.ticker}")
        print(f"{Fore.CYAN}{'='*80}\n")
        
        try:
            while True:
                # Fetch latest data
                df = self.fetch_live_data(period='1y')
                
                if df is None or len(df) < max(self.slow_ma, self.adx_period):
                    print(f"{Fore.RED}⚠️  Insufficient data, retrying in {update_interval}s...")
                    time.sleep(update_interval)
                    continue
                
                # Calculate indicators
                df = self.calculate_indicators(df)
                
                # Get current price
                current_price = df.iloc[-1]['Close']
                
                # Check stop loss first
                if self.check_stop_loss(current_price):
                    self.execute_paper_trade('SELL', current_price)
                
                # Get signals (use regime-appropriate strategy)
                regime = df.iloc[-1]['regime']
                
                if regime == 'TRENDING':
                    signal = self.get_ma_signal(df)
                else:
                    signal = self.get_mr_signal(df)
                
                # Execute paper trades
                if signal in ['BUY', 'SELL']:
                    self.execute_paper_trade(signal, current_price)
                
                # Display dashboard
                self.display_dashboard(df)
                
                # Wait for next update
                time.sleep(update_interval)
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}{'='*80}")
            print(f"{Fore.YELLOW}Monitor stopped by user")
            print(f"{Fore.YELLOW}{'='*80}\n")
            
            # Final summary
            self.print_summary()
    
    def print_summary(self):
        """Print final trading summary."""
        print(f"{Fore.CYAN}{Style.BRIGHT}TRADING SESSION SUMMARY:")
        print(f"{Fore.CYAN}{'='*80}")
        print(f"{Fore.WHITE}Final Capital: ${self.paper_capital:,.2f}")
        print(f"{Fore.WHITE}Starting Capital: $100,000")
        
        total_return = (self.paper_capital - 100000) / 100000
        color = Fore.GREEN if total_return > 0 else Fore.RED
        print(f"{color}Total Return: {total_return:.2%}")
        
        closed_trades = [t for t in self.trades_log if 'pnl' in t]
        print(f"\n{Fore.WHITE}Total Trades: {len(closed_trades)}")
        
        if closed_trades:
            winning_trades = sum(1 for t in closed_trades if t['pnl'] > 0)
            win_rate = winning_trades / len(closed_trades)
            avg_win = np.mean([t['pnl'] for t in closed_trades if t['pnl'] > 0])
            avg_loss = np.mean([t['pnl'] for t in closed_trades if t['pnl'] < 0])
            
            print(f"{Fore.WHITE}Winning Trades: {winning_trades}")
            print(f"{Fore.WHITE}Win Rate: {win_rate:.1%}")
            print(f"{Fore.GREEN}Avg Win: ${avg_win:,.2f}")
            print(f"{Fore.RED}Avg Loss: ${avg_loss:,.2f}")
        
        print(f"{Fore.CYAN}{'='*80}\n")


if __name__ == "__main__":
    # Run live monitor
    monitor = LiveMonitor(ticker='SPY')
    monitor.run_live(update_interval=300)  # Update every 5 minutes