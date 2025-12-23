"""
Monte Carlo Simulation for Trading Strategy Stress Testing

Provides multiple simulation methods to assess strategy robustness:
1. Bootstrap resampling - Test trade order sensitivity
2. Parameter perturbation - Test overfitting to specific parameters
3. Synthetic data generation - Test on unseen market conditions
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple
from scipy import stats


class MonteCarloSimulator:
    """
    Monte Carlo simulation engine for trading strategy analysis.
    
    Trading Perspective:
    - Your backtest shows ONE path through history
    - Monte Carlo shows the DISTRIBUTION of possible outcomes
    - Helps answer: "Was I lucky, or is my strategy robust?"
    """
    
    def __init__(self, trades_df: pd.DataFrame, initial_capital: float = 100000):
        """
        Initialize Monte Carlo simulator.
        
        Args:
            trades_df: DataFrame with columns ['return', 'pnl', 'regime']
            initial_capital: Starting portfolio value
        """
        self.trades = trades_df
        self.initial_capital = initial_capital
        self.simulation_results = {}
    
    def bootstrap_trades(self, num_simulations: int = 10000, 
                        block_size: int = None) -> Dict:
        """
        Bootstrap simulation: Randomly resample trades to test robustness.
        
        Trading Logic:
        - Resamples trades WITH replacement
        - Tests if trade order affects final outcome
        - Reveals luck vs skill
        
        Args:
            num_simulations: Number of Monte Carlo runs
            block_size: If provided, samples blocks of trades (preserves autocorrelation)
        
        Returns:
            Dictionary with statistics and all simulation results
        """
        print(f"\n🎲 Running {num_simulations:,} bootstrap simulations...")
        
        final_returns = []
        max_drawdowns = []
        sharpe_ratios = []
        num_trades_list = []
        
        for i in range(num_simulations):
            if (i + 1) % 2000 == 0:
                print(f"   Progress: {i+1:,}/{num_simulations:,} simulations")
            
            # Sample trades with replacement
            if block_size:
                # Block bootstrap (preserves temporal structure)
                sampled_trades = self._block_sample(block_size)
            else:
                # Simple bootstrap
                sampled_trades = self.trades.sample(n=len(self.trades), replace=True)
            
            # Calculate equity curve
            equity_curve = self._calculate_equity_curve(sampled_trades['return'].values)
            
            # Calculate metrics
            total_return = (equity_curve[-1] - self.initial_capital) / self.initial_capital
            max_dd = self._calculate_max_drawdown(equity_curve)
            sharpe = self._calculate_sharpe(sampled_trades['return'].values)
            
            final_returns.append(total_return)
            max_drawdowns.append(max_dd)
            sharpe_ratios.append(sharpe)
            num_trades_list.append(len(sampled_trades))
        
        # Calculate statistics
        results = {
            'returns': {
                'mean': np.mean(final_returns),
                'median': np.median(final_returns),
                'std': np.std(final_returns),
                'min': np.min(final_returns),
                'max': np.max(final_returns),
                'percentile_5': np.percentile(final_returns, 5),
                'percentile_25': np.percentile(final_returns, 25),
                'percentile_75': np.percentile(final_returns, 75),
                'percentile_95': np.percentile(final_returns, 95),
                'prob_profit': np.mean(np.array(final_returns) > 0)
            },
            'max_drawdown': {
                'mean': np.mean(max_drawdowns),
                'median': np.median(max_drawdowns),
                'worst': np.min(max_drawdowns),
                'best': np.max(max_drawdowns),
                'percentile_95': np.percentile(max_drawdowns, 5)  # 95% worst case
            },
            'sharpe': {
                'mean': np.mean(sharpe_ratios),
                'median': np.median(sharpe_ratios),
                'std': np.std(sharpe_ratios),
                'prob_positive': np.mean(np.array(sharpe_ratios) > 0)
            },
            'raw_data': {
                'final_returns': final_returns,
                'max_drawdowns': max_drawdowns,
                'sharpe_ratios': sharpe_ratios
            }
        }
        
        self.simulation_results['bootstrap'] = results
        
        print(f"\n✓ Bootstrap simulation complete!")
        return results
    
    def parameter_sensitivity(self, strategy_func, param_ranges: Dict,
                            num_samples: int = 1000) -> Dict:
        """
        Test strategy sensitivity to parameter changes.
        
        Trading Logic:
        - Tests if strategy is overfit to specific parameters
        - Robust strategies work across a range of parameters
        - Fragile strategies break with small changes
        
        Args:
            strategy_func: Function that takes parameters and returns performance
            param_ranges: Dict of parameter names and (min, max) tuples
            num_samples: Number of random parameter combinations to test
        
        Returns:
            Dictionary with parameter sensitivity results
        """
        print(f"\n🎯 Testing parameter sensitivity ({num_samples} combinations)...")
        
        results = []
        
        for i in range(num_samples):
            # Generate random parameters
            params = {}
            for param_name, (min_val, max_val) in param_ranges.items():
                if isinstance(min_val, int):
                    params[param_name] = np.random.randint(min_val, max_val)
                else:
                    params[param_name] = np.random.uniform(min_val, max_val)
            
            # Run strategy with these parameters
            performance = strategy_func(**params)
            
            results.append({
                'params': params,
                'performance': performance
            })
            
            if (i + 1) % 200 == 0:
                print(f"   Progress: {i+1}/{num_samples} parameter sets")
        
        self.simulation_results['parameter_sensitivity'] = results
        
        print(f"\n✓ Parameter sensitivity analysis complete!")
        return results
    
    def synthetic_data_simulation(self, price_series: pd.Series,
                                 num_simulations: int = 1000,
                                 strategy_func=None) -> Dict:
        """
        Generate synthetic price data and test strategy.
        
        Trading Logic:
        - Creates fake price series with similar statistical properties
        - Tests if strategy works on unseen data
        - Reveals overfitting to specific historical patterns
        
        Args:
            price_series: Historical price data
            num_simulations: Number of synthetic datasets to generate
            strategy_func: Function that takes prices and returns trades
        
        Returns:
            Dictionary with synthetic simulation results
        """
        print(f"\n🔬 Generating {num_simulations} synthetic datasets...")
        
        # Calculate statistical properties of real data
        returns = price_series.pct_change().dropna()
        mu = returns.mean()
        sigma = returns.std()
        skew = stats.skew(returns)
        
        results = []
        
        for i in range(num_simulations):
            # Generate synthetic returns
            if abs(skew) > 0.5:
                # Use skewed distribution if original is skewed
                synthetic_returns = stats.skewnorm.rvs(
                    a=skew, loc=mu, scale=sigma, size=len(returns)
                )
            else:
                # Use normal distribution
                synthetic_returns = np.random.normal(mu, sigma, len(returns))
            
            # Create synthetic price series
            synthetic_prices = price_series.iloc[0] * (1 + synthetic_returns).cumprod()
            
            # Run strategy on synthetic data (if provided)
            if strategy_func:
                trades = strategy_func(pd.Series(synthetic_prices))
                performance = self._calculate_performance(trades)
                results.append(performance)
            
            if (i + 1) % 200 == 0:
                print(f"   Progress: {i+1}/{num_simulations} synthetic datasets")
        
        self.simulation_results['synthetic'] = results
        
        print(f"\n✓ Synthetic data simulation complete!")
        return results
    
    def _block_sample(self, block_size: int) -> pd.DataFrame:
        """Sample trades in blocks to preserve temporal correlation."""
        n_blocks = len(self.trades) // block_size
        sampled_blocks = []
        
        for _ in range(n_blocks):
            start_idx = np.random.randint(0, len(self.trades) - block_size)
            block = self.trades.iloc[start_idx:start_idx + block_size]
            sampled_blocks.append(block)
        
        return pd.concat(sampled_blocks, ignore_index=True)
    
    def _calculate_equity_curve(self, returns: np.ndarray) -> np.ndarray:
        """Calculate equity curve from trade returns."""
        equity = np.zeros(len(returns) + 1)
        equity[0] = self.initial_capital
        
        for i, ret in enumerate(returns):
            equity[i + 1] = equity[i] * (1 + ret)
        
        return equity
    
    def _calculate_max_drawdown(self, equity_curve: np.ndarray) -> float:
        """Calculate maximum drawdown from equity curve."""
        peak = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - peak) / peak
        return np.min(drawdown)
    
    def _calculate_sharpe(self, returns: np.ndarray, periods_per_year: int = 252) -> float:
        """Calculate annualized Sharpe ratio."""
        if len(returns) < 2:
            return 0.0
        return np.sqrt(periods_per_year) * returns.mean() / (returns.std() + 1e-9)
    
    def _calculate_performance(self, trades: pd.DataFrame) -> Dict:
        """Calculate performance metrics from trades."""
        total_return = trades['return'].sum()
        sharpe = self._calculate_sharpe(trades['return'].values)
        return {'total_return': total_return, 'sharpe': sharpe}
    
    def plot_bootstrap_results(self, save_path: str = None):
        """
        Visualize bootstrap simulation results.
        
        Creates a comprehensive visualization showing:
        - Distribution of returns
        - Max drawdown distribution
        - Sharpe ratio distribution
        """
        if 'bootstrap' not in self.simulation_results:
            print("⚠️  Run bootstrap_trades() first!")
            return
        
        results = self.simulation_results['bootstrap']
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Monte Carlo Bootstrap Simulation Results', 
                    fontsize=16, fontweight='bold', y=0.995)
        
        # 1. Returns distribution
        ax1 = axes[0, 0]
        returns = results['raw_data']['final_returns']
        
        ax1.hist(returns, bins=100, alpha=0.7, color='steelblue', edgecolor='black')
        ax1.axvline(results['returns']['median'], color='red', linestyle='--', 
                   linewidth=2, label=f"Median: {results['returns']['median']:.1%}")
        ax1.axvline(results['returns']['percentile_5'], color='orange', linestyle='--',
                   linewidth=2, label=f"5th %ile: {results['returns']['percentile_5']:.1%}")
        ax1.axvline(results['returns']['percentile_95'], color='green', linestyle='--',
                   linewidth=2, label=f"95th %ile: {results['returns']['percentile_95']:.1%}")
        
        ax1.set_title('Distribution of Total Returns', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Total Return', fontsize=12)
        ax1.set_ylabel('Frequency', fontsize=12)
        ax1.legend(fontsize=10)
        ax1.grid(alpha=0.3)
        ax1.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.0%}'))
        
        # 2. Max drawdown distribution
        ax2 = axes[0, 1]
        drawdowns = results['raw_data']['max_drawdowns']
        
        ax2.hist(drawdowns, bins=100, alpha=0.7, color='crimson', edgecolor='black')
        ax2.axvline(results['max_drawdown']['median'], color='darkred', linestyle='--',
                   linewidth=2, label=f"Median: {results['max_drawdown']['median']:.1%}")
        ax2.axvline(results['max_drawdown']['percentile_95'], color='orange', linestyle='--',
                   linewidth=2, label=f"95th %ile: {results['max_drawdown']['percentile_95']:.1%}")
        
        ax2.set_title('Distribution of Maximum Drawdowns', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Max Drawdown', fontsize=12)
        ax2.set_ylabel('Frequency', fontsize=12)
        ax2.legend(fontsize=10)
        ax2.grid(alpha=0.3)
        ax2.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.0%}'))
        
        # 3. Sharpe ratio distribution
        ax3 = axes[1, 0]
        sharpes = results['raw_data']['sharpe_ratios']
        
        ax3.hist(sharpes, bins=100, alpha=0.7, color='seagreen', edgecolor='black')
        ax3.axvline(results['sharpe']['median'], color='darkgreen', linestyle='--',
                   linewidth=2, label=f"Median: {results['sharpe']['median']:.2f}")
        ax3.axvline(1.0, color='gray', linestyle=':', linewidth=2, label='Sharpe = 1.0')
        
        ax3.set_title('Distribution of Sharpe Ratios', fontsize=14, fontweight='bold')
        ax3.set_xlabel('Sharpe Ratio', fontsize=12)
        ax3.set_ylabel('Frequency', fontsize=12)
        ax3.legend(fontsize=10)
        ax3.grid(alpha=0.3)
        
        # 4. Summary statistics table
        ax4 = axes[1, 1]
        ax4.axis('off')
        
        summary_text = f"""
        MONTE CARLO SIMULATION SUMMARY
        {'='*50}
        
        Total Simulations: {len(returns):,}
        
        RETURNS:
        Mean:                {results['returns']['mean']:.2%}
        Median:              {results['returns']['median']:.2%}
        Std Dev:             {results['returns']['std']:.2%}
        5th Percentile:      {results['returns']['percentile_5']:.2%}
        95th Percentile:     {results['returns']['percentile_95']:.2%}
        Probability Profit:  {results['returns']['prob_profit']:.1%}
        
        MAX DRAWDOWN:
        Mean:                {results['max_drawdown']['mean']:.2%}
        Median:              {results['max_drawdown']['median']:.2%}
        Worst Case (95%):    {results['max_drawdown']['percentile_95']:.2%}
        
        SHARPE RATIO:
        Mean:                {results['sharpe']['mean']:.2f}
        Median:              {results['sharpe']['median']:.2f}
        Std Dev:             {results['sharpe']['std']:.2f}
        Prob Positive:       {results['sharpe']['prob_positive']:.1%}
        
        INTERPRETATION:
        {'✅ Robust' if results['returns']['prob_profit'] > 0.70 else '⚠️  High uncertainty'}
        {'✅ Consistent' if results['returns']['std'] < 0.15 else '⚠️  High variance'}
        {'✅ Good risk-adj returns' if results['sharpe']['median'] > 1.0 else '⚠️  Low Sharpe'}
        """
        
        ax4.text(0.05, 0.95, summary_text, transform=ax4.transAxes,
                fontsize=10, verticalalignment='top', family='monospace',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {save_path}")
        
        return fig
    
    def generate_report(self) -> str:
        """
        Generate text report of Monte Carlo results.
        
        Returns:
            Formatted string with analysis and interpretation
        """
        if 'bootstrap' not in self.simulation_results:
            return "⚠️  No simulation results available. Run bootstrap_trades() first."
        
        results = self.simulation_results['bootstrap']
        
        # Determine strategy robustness
        prob_profit = results['returns']['prob_profit']
        std_dev = results['returns']['std']
        median_sharpe = results['sharpe']['median']
        
        if prob_profit > 0.75 and std_dev < 0.15 and median_sharpe > 1.0:
            verdict = "✅ ROBUST STRATEGY"
            explanation = "Strategy shows consistent performance across simulations."
        elif prob_profit > 0.60 and median_sharpe > 0.5:
            verdict = "⚠️  MODERATE ROBUSTNESS"
            explanation = "Strategy works more often than not, but has meaningful variance."
        else:
            verdict = "🚨 FRAGILE STRATEGY"
            explanation = "High variance in outcomes suggests luck played a significant role."
        
        report = f"""
{'='*80}
MONTE CARLO SIMULATION REPORT
{'='*80}

VERDICT: {verdict}

{explanation}

DETAILED ANALYSIS:
------------------

1. RETURN DISTRIBUTION
   Median Return:           {results['returns']['median']:.2%}
   Expected Range:          {results['returns']['percentile_25']:.2%} to {results['returns']['percentile_75']:.2%} (50% confidence)
   Worst Case (5%):         {results['returns']['percentile_5']:.2%}
   Best Case (95%):         {results['returns']['percentile_95']:.2%}
   Probability of Profit:   {results['returns']['prob_profit']:.1%}

   Interpretation: {'Strategy is likely profitable' if prob_profit > 0.70 else 'High risk of losses'}

2. RISK ASSESSMENT
   Median Max Drawdown:     {results['max_drawdown']['median']:.2%}
   Worst Case DD (95%):     {results['max_drawdown']['percentile_95']:.2%}
   
   Interpretation: {'Drawdowns are manageable' if results['max_drawdown']['median'] > -0.15 else 'Expect significant drawdowns'}

3. RISK-ADJUSTED RETURNS
   Median Sharpe Ratio:     {results['sharpe']['median']:.2f}
   Sharpe Std Dev:          {results['sharpe']['std']:.2f}
   
   Interpretation: {'Excellent risk-adjusted returns' if median_sharpe > 1.5 else 'Adequate' if median_sharpe > 1.0 else 'Poor risk-adjusted returns'}

4. STRATEGY ROBUSTNESS
   Return Variance:         {std_dev:.2%}
   
   Interpretation: {'Low variance = consistent performance' if std_dev < 0.10 else 'Moderate variance' if std_dev < 0.20 else 'High variance = unpredictable'}

{'='*80}
RECOMMENDATION:
{'='*80}

"""
        
        if prob_profit > 0.75 and median_sharpe > 1.0:
            report += """
✅ Strategy appears robust. Key strengths:
   - High probability of profit
   - Positive risk-adjusted returns
   - Consistent performance across simulations

⚠️  Still monitor for:
   - Parameter drift over time
   - Regime changes not captured in backtest
   - Transaction costs in live trading
"""
        elif prob_profit > 0.60:
            report += """
⚠️  Strategy shows promise but has risks:
   - Meaningful variance in outcomes
   - Some scenarios lead to losses
   - May be sensitive to market conditions

🔧 Consider:
   - Adding regime filters
   - Reducing position sizes
   - Setting stricter risk limits
"""
        else:
            report += """
🚨 Strategy shows significant weaknesses:
   - High probability of underperformance
   - Results vary dramatically across simulations
   - Likely overfit to specific historical conditions

🛑 DO NOT TRADE THIS STRATEGY without:
   - Further parameter optimization
   - Additional robustness checks
   - Understanding source of variance
"""
        
        return report


if __name__ == "__main__":
    # Example usage
    print("Monte Carlo Simulator - Test Mode")
    
    # Create sample trades
    np.random.seed(42)
    sample_trades = pd.DataFrame({
        'return': np.random.normal(0.001, 0.02, 100),
        'pnl': np.random.normal(100, 500, 100),
        'regime': np.random.choice(['TRENDING', 'MEAN_REVERTING'], 100)
    })
    
    # Run simulation
    mc = MonteCarloSimulator(sample_trades, initial_capital=100000)
    results = mc.bootstrap_trades(num_simulations=1000)
    
    # Generate report
    print(mc.generate_report())
    
    # Plot results
    mc.plot_bootstrap_results('monte_carlo_test.png')