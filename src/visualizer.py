# ============================================================================
# VISUALIZATION MODULE
# ============================================================================
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, Optional
import matplotlib.dates as mdates
import numpy as np
class StrategyVisualizer:
    """
    Creates professional trading performance visualizations.
    """
    
    @staticmethod
    def plot_equity_and_drawdown(equity_curve: pd.DataFrame, drawdown_df: pd.DataFrame,
                                 strategy_name: str, benchmark: pd.Series = None):
        """
        Create a 2-panel chart: Equity Curve + Drawdown.
        
        Why traders love this:
        - Top panel: "Am I making money?"
        - Bottom panel: "How much pain am I enduring?"
        - Red shading: Visual gut-check on risk tolerance
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), 
                                       gridspec_kw={'height_ratios': [3, 1]})
        
        # Panel 1: Equity Curve
        ax1.plot(equity_curve.index, equity_curve['equity'], 
                linewidth=2, label=f'{strategy_name}', color='#2E86AB')
        
        # Plot benchmark if provided
        if benchmark is not None:
            benchmark_normalized = benchmark / benchmark.iloc[0] * equity_curve['equity'].iloc[0]
            ax1.plot(benchmark.index, benchmark_normalized, 
                    linewidth=1.5, label='Buy & Hold (SPY)', 
                    color='#A23B72', linestyle='--', alpha=0.7)
        
        # Mark new equity peaks
        peaks = equity_curve[drawdown_df['is_peak']]
        ax1.scatter(peaks.index, peaks['equity'], 
                   color='green', s=20, alpha=0.3, zorder=5)
        
        ax1.set_title(f'{strategy_name} - Equity Curve', 
                     fontsize=16, fontweight='bold', pad=20)
        ax1.set_ylabel('Portfolio Value ($)', fontsize=12, fontweight='bold')
        ax1.legend(loc='upper left', fontsize=11)
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        
        # Panel 2: Drawdown
        ax2.fill_between(drawdown_df.index, 
                        drawdown_df['drawdown_pct'] * 100, 0,
                        color='#E63946', alpha=0.3, label='Drawdown')
        ax2.plot(drawdown_df.index, drawdown_df['drawdown_pct'] * 100,
                color='#E63946', linewidth=1.5)
        
        # Mark maximum drawdown
        max_dd_idx = drawdown_df['drawdown_pct'].idxmin()
        max_dd_val = drawdown_df.loc[max_dd_idx, 'drawdown_pct'] * 100
        ax2.scatter(max_dd_idx, max_dd_val, color='darkred', s=100, 
                   zorder=5, label=f'Max DD: {max_dd_val:.1f}%')
        
        ax2.set_title('Drawdown (Peak-to-Trough Decline)', 
                     fontsize=14, fontweight='bold', pad=15)
        ax2.set_ylabel('Drawdown (%)', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax2.legend(loc='lower left', fontsize=10)
        ax2.grid(True, alpha=0.3, linestyle='--')
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.0f}%'))
        
        # Format x-axis dates
        for ax in [ax1, ax2]:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
            ax.xaxis.set_major_locator(mdates.YearLocator())
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        return fig
    
    @staticmethod
    def plot_regime_comparison(regime_performance: Dict[str, Dict[str, Dict]], 
                               strategies: list):
        """
        Compare strategy performance across market regimes.
        
        Why: Shows which strategy to use when.
        Visual answer to: "Should I use momentum or mean reversion now?"
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Strategy Performance by Market Regime', 
                    fontsize=16, fontweight='bold', y=0.995)
        
        regimes = ['TRENDING', 'MEAN_REVERTING']
        colors = {'MA_Crossover': '#2E86AB', 'Mean_Reversion': '#F77F00'}
        
        metrics = [
            ('sharpe_ratio', 'Sharpe Ratio', axes[0, 0]),
            ('win_rate', 'Win Rate (%)', axes[0, 1]),
            ('avg_return', 'Avg Return per Trade (%)', axes[1, 0]),
            ('num_trades', 'Number of Trades', axes[1, 1])
        ]
        
        for metric_key, metric_label, ax in metrics:
            for strategy in strategies:
                if strategy not in regime_performance:
                    continue
                
                values = []
                for regime in regimes:
                    if regime in regime_performance[strategy]:
                        value = regime_performance[strategy][regime][metric_key]
                        if metric_key in ['win_rate', 'avg_return']:
                            value *= 100  # Convert to percentage
                        values.append(value)
                    else:
                        values.append(0)
                
                x_pos = np.arange(len(regimes))
                width = 0.35
                offset = -width/2 if strategy == strategies[0] else width/2
                
                ax.bar(x_pos + offset, values, width, 
                      label=strategy, color=colors.get(strategy, '#888888'), alpha=0.8)
            
            ax.set_ylabel(metric_label, fontweight='bold')
            ax.set_xticks(x_pos)
            ax.set_xticklabels(regimes)
            ax.legend()
            ax.grid(True, alpha=0.3, axis='y', linestyle='--')
            
            # Add reference line for Sharpe ratio
            if metric_key == 'sharpe_ratio':
                ax.axhline(y=1.0, color='green', linestyle='--', 
                          alpha=0.5, linewidth=1, label='Sharpe = 1.0')
        
        plt.tight_layout()
        return fig
