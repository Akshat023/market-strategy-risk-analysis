
# ============================================================================
# RISK MANAGEMENT MODULE
# ============================================================================

class RiskManager:
    """
    Manages position sizing, stop losses, and portfolio risk limits.
    """
    
    def __init__(self, initial_capital: float = 100000, 
                 risk_per_trade: float = 0.02,
                 stop_loss_pct: float = 0.05,
                 max_drawdown: float = 0.15):
        self.initial_capital = initial_capital
        self.risk_per_trade = risk_per_trade
        self.stop_loss_pct = stop_loss_pct
        self.max_drawdown = max_drawdown
        
        self.equity = initial_capital
        self.peak_equity = initial_capital
        self.current_drawdown = 0.0
        self.positions = {}
    
    def calculate_position_size(self, entry_price: float, current_equity: float) -> int:
        """
        Calculate shares to buy based on risk management rules.
        
        Why: Size positions so stop loss = 2% capital loss maximum.
        """
        risk_amount = current_equity * self.risk_per_trade
        stop_loss_amount = entry_price * self.stop_loss_pct
        
        shares = int(risk_amount / stop_loss_amount)
        max_shares = int(current_equity / entry_price)
        shares = min(shares, max_shares)
        
        return max(shares, 0)
    
    def check_stop_loss(self, entry_price: float, current_price: float, 
                       position_type: str = 'long') -> bool:
        """Check if stop loss has been hit."""
        if position_type == 'long':
            loss_pct = (current_price - entry_price) / entry_price
            return loss_pct <= -self.stop_loss_pct
        return False
    
    def update_drawdown(self, current_equity: float) -> bool:
        """Update drawdown and check if trading should be halted."""
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity
        
        self.current_drawdown = (self.peak_equity - current_equity) / self.peak_equity
        halt_trading = self.current_drawdown >= self.max_drawdown
        
        if halt_trading:
            print(f"⚠️  MAX DRAWDOWN REACHED: {self.current_drawdown:.1%}")
        
        return halt_trading