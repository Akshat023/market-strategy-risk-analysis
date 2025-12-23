"""
Main script to run complete backtest analysis
"""
import sys
sys.path.append('.')

from src.data_acquisition import DataLoader
from src.regime_detection import RegimeDetector
from src.strategies.ma_crossover import MovingAverageCrossover
from src.strategies.mean_reversion import MeanReversion
from src.backtester import Backtester
from src.regime_analyzer import RegimeAnalyzer
from src.visualizer import StrategyVisualizer
from src.utils import load_config, print_section_header
import matplotlib.pyplot as plt


def main():
    print("=" * 80)
    print("MARKET STRATEGY & RISK ANALYSIS - COMPLETE SYSTEM")
    print("=" * 80)
    
    # 1. Load Data
    print("\n[1/6] Loading market data...")
    loader = DataLoader(
        tickers=['SPY', 'GLD'],
        start_date='2015-01-01',
        end_date='2024-12-31'
    )
    data = loader.fetch_data()
    spy_prices = loader.get_price_series('SPY')
    
    # 2. Detect Market Regime
    print("\n[2/6] Detecting market regimes...")
    regime_detector = RegimeDetector()
    regime = regime_detector.detect_regime(data['SPY'])
    print(f"\nRegime distribution:")
    print(regime.value_counts())
    print(f"Trending: {(regime == 'TRENDING').sum() / len(regime):.1%}")
    print(f"Mean Reverting: {(regime == 'MEAN_REVERTING').sum() / len(regime):.1%}")
    
    # 3. Test MA Crossover Strategy
    print("\n[3/6] Backtesting Moving Average Crossover...")
    ma_strategy = MovingAverageCrossover(fast_period=50, slow_period=200)
    ma_signals = ma_strategy.generate_signals(spy_prices)
    
    backtester_ma = Backtester(initial_capital=100000)
    ma_results = backtester_ma.run_backtest(ma_signals, regime, 'MA_Crossover')
    
    print("\n" + "=" * 80)
    print("MOVING AVERAGE CROSSOVER RESULTS")
    print("=" * 80)
    print(f"Total Return:        {ma_results['total_return']:.2%}")
    print(f"Annual Return:       {ma_results['annual_return']:.2%}")
    print(f"Sharpe Ratio:        {ma_results['sharpe_ratio']:.2f}")
    print(f"Sortino Ratio:       {ma_results['sortino_ratio']:.2f}")
    print(f"Calmar Ratio:        {ma_results['calmar_ratio']:.2f}")
    print(f"Max Drawdown:        {ma_results['max_drawdown']:.2%}")
    print(f"Win Rate:            {ma_results['win_rate']:.2%}")
    print(f"Number of Trades:    {ma_results['num_trades']}")
    print(f"Avg Trade Return:    {ma_results['avg_trade_return']:.2%}")
    print(f"Avg Win:             {ma_results['avg_win']:.2%}")
    print(f"Avg Loss:            {ma_results['avg_loss']:.2%}")
    print(f"Profit Factor:       {ma_results['profit_factor']:.2f}")
    
    # 4. Test Mean Reversion Strategy
    print("\n[4/6] Backtesting Mean Reversion...")
    mr_strategy = MeanReversion(lookback_period=20, entry_z=2.0)
    mr_signals = mr_strategy.generate_signals(spy_prices)
    
    backtester_mr = Backtester(initial_capital=100000)
    mr_results = backtester_mr.run_backtest(mr_signals, regime, 'Mean_Reversion')
    
    print("\n" + "=" * 80)
    print("MEAN REVERSION RESULTS")
    print("=" * 80)
    print(f"Total Return:        {mr_results['total_return']:.2%}")
    print(f"Annual Return:       {mr_results['annual_return']:.2%}")
    print(f"Sharpe Ratio:        {mr_results['sharpe_ratio']:.2f}")
    print(f"Sortino Ratio:       {mr_results['sortino_ratio']:.2f}")
    print(f"Calmar Ratio:        {mr_results['calmar_ratio']:.2f}")
    print(f"Max Drawdown:        {mr_results['max_drawdown']:.2%}")
    print(f"Win Rate:            {mr_results['win_rate']:.2%}")
    print(f"Number of Trades:    {mr_results['num_trades']}")
    print(f"Avg Trade Return:    {mr_results['avg_trade_return']:.2%}")
    print(f"Avg Win:             {mr_results['avg_win']:.2%}")
    print(f"Avg Loss:            {mr_results['avg_loss']:.2%}")
    print(f"Profit Factor:       {mr_results['profit_factor']:.2f}")
    
    # 5. Regime Analysis
    print("\n[5/6] Analyzing performance by market regime...")
    
    ma_regime_perf = RegimeAnalyzer.analyze_by_regime(backtester_ma.trades, regime)
    mr_regime_perf = RegimeAnalyzer.analyze_by_regime(backtester_mr.trades, regime)
    
    print("\n" + "=" * 80)
    print("REGIME-SPECIFIC PERFORMANCE")
    print("=" * 80)
    
    for strategy_name, regime_perf in [('MA Crossover', ma_regime_perf), 
                                       ('Mean Reversion', mr_regime_perf)]:
        print(f"\n{strategy_name}:")
        for regime_type, metrics in regime_perf.items():
            print(f"\n  {regime_type}:")
            print(f"    Trades:         {metrics['num_trades']}")
            print(f"    Win Rate:       {metrics['win_rate']:.2%}")
            print(f"    Sharpe:         {metrics['sharpe_ratio']:.2f}")
            print(f"    Avg Return:     {metrics['avg_return']:.2%}")
            print(f"    Profit Factor:  {metrics['profit_factor']:.2f}")
    
    # 6. Generate Visualizations
    print("\n[6/6] Generating visualizations...")
    
    # Create results/plots directory if it doesn't exist
    import os
    os.makedirs('results/plots', exist_ok=True)
    
    # Equity curves and drawdowns
    fig1 = StrategyVisualizer.plot_equity_and_drawdown(
        ma_results['equity_curve'], 
        ma_results['drawdown_df'],
        'Moving Average Crossover',
        benchmark=spy_prices
    )
    plt.savefig('results/plots/ma_crossover_performance.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: results/plots/ma_crossover_performance.png")
    plt.close()
    
    fig2 = StrategyVisualizer.plot_equity_and_drawdown(
        mr_results['equity_curve'],
        mr_results['drawdown_df'],
        'Mean Reversion',
        benchmark=spy_prices
    )
    plt.savefig('results/plots/mean_reversion_performance.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: results/plots/mean_reversion_performance.png")
    plt.close()
    
    # Regime comparison
    regime_performance = {
        'MA_Crossover': ma_regime_perf,
        'Mean_Reversion': mr_regime_perf
    }
    
    fig3 = StrategyVisualizer.plot_regime_comparison(
        regime_performance,
        ['MA_Crossover', 'Mean_Reversion']
    )
    plt.savefig('results/plots/regime_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: results/plots/regime_comparison.png")
    plt.close()
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    print("\nKey Takeaways:")
    print("1. Check which strategy performed better overall")
    print("2. Examine regime-specific performance to understand when each works")
    print("3. Compare Sharpe ratios - are you being paid for risk?")
    print("4. Review max drawdowns - can you stomach the losses?")
    print("5. Look at profit factors - are wins bigger than losses?")
    print("\n✓ Check results/plots/ folder for visualizations")


if __name__ == "__main__":
    main()