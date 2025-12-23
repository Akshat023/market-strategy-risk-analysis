"""
Unit tests for risk management module

Tests:
- Position sizing calculations
- Stop loss logic
- Drawdown tracking
"""

import pytest
import sys
sys.path.append('..')

from src.risk_manager import RiskManager


class TestRiskManager:
    """Test suite for RiskManager class"""
    
    def test_initialization(self):
        """Test RiskManager initializes with correct defaults"""
        rm = RiskManager(
            initial_capital=100000,
            risk_per_trade=0.02,
            stop_loss_pct=0.05
        )
        
        assert rm.initial_capital == 100000
        assert rm.risk_per_trade == 0.02
        assert rm.stop_loss_pct == 0.05
        assert rm.equity == 100000
        assert rm.peak_equity == 100000
    
    def test_position_sizing(self):
        """Test position sizing calculation"""
        rm = RiskManager(initial_capital=100000, risk_per_trade=0.02, stop_loss_pct=0.05)
        
        # Test with $100 stock price
        shares = rm.calculate_position_size(entry_price=100, current_equity=100000)
        
        # Expected: (100000 * 0.02) / (100 * 0.05) = 2000 / 5 = 400 shares
        assert shares == 400
    
    def test_position_sizing_different_price(self):
        """Test position sizing scales with price"""
        rm = RiskManager(initial_capital=100000, risk_per_trade=0.02, stop_loss_pct=0.05)
        
        # Higher price = fewer shares
        shares_expensive = rm.calculate_position_size(entry_price=500, current_equity=100000)
        shares_cheap = rm.calculate_position_size(entry_price=50, current_equity=100000)
        
        assert shares_expensive < shares_cheap
        
        # Verify actual risk is same
        risk_expensive = shares_expensive * 500 * 0.05
        risk_cheap = shares_cheap * 50 * 0.05
        
        assert abs(risk_expensive - 2000) < 100  # Close to $2000 risk
        assert abs(risk_cheap - 2000) < 100
    
    def test_stop_loss_triggered(self):
        """Test stop loss detection"""
        rm = RiskManager(stop_loss_pct=0.05)
        
        entry_price = 100
        
        # Price drops 5% - should trigger
        assert rm.check_stop_loss(entry_price=100, current_price=95) == True
        
        # Price drops 6% - should trigger
        assert rm.check_stop_loss(entry_price=100, current_price=94) == True
        
        # Price drops 4% - should NOT trigger
        assert rm.check_stop_loss(entry_price=100, current_price=96) == False
        
        # Price rises - should NOT trigger
        assert rm.check_stop_loss(entry_price=100, current_price=105) == False
    
    def test_drawdown_calculation(self):
        """Test drawdown tracking"""
        rm = RiskManager(initial_capital=100000, max_drawdown=0.15)
        
        # No drawdown initially
        assert rm.current_drawdown == 0.0
        
        # Equity drops to 90k (-10%)
        halt = rm.update_drawdown(90000)
        assert rm.current_drawdown == 0.10
        assert halt == False  # Not at max yet
        
        # Equity drops to 80k (-20%)
        halt = rm.update_drawdown(80000)
        assert rm.current_drawdown == 0.20
        assert halt == True  # Exceeded 15% max
    
    def test_drawdown_recovery(self):
        """Test drawdown resets on new peak"""
        rm = RiskManager(initial_capital=100000)
        
        # Drop to 90k
        rm.update_drawdown(90000)
        assert rm.current_drawdown > 0
        
        # Recover to new high
        rm.update_drawdown(110000)
        assert rm.current_drawdown == 0.0
        assert rm.peak_equity == 110000
    
    def test_no_negative_shares(self):
        """Test that position sizing never returns negative shares"""
        rm = RiskManager(initial_capital=100000)
        
        shares = rm.calculate_position_size(entry_price=100, current_equity=100000)
        assert shares >= 0


if __name__ == "__main__":
    pytest.main([__file__, '-v'])