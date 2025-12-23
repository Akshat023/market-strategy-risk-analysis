"""
Run Monte Carlo simulation on backtest results
"""
import sys
sys.path.append('.')

from src.data_acquisition import DataLoader
from src.regime_detection import RegimeDetector
from src.strategies.ma_crossover import MovingAverageCrossover
from src.strategies.mean_reversion import MeanReversion
from src.backtester import Backtester
from src.monte_carlo import MonteCarloSimulator
import os


def main():
    print("="*80)
    print("MONTE CARLO SIMULATION ANALYSIS")
    print("="*80)
    
    # 1. Run backtest to get trades
    print("\n[1/3] Running backtest to collect trades...")
    loader = DataLoader(
        tickers=['SPY'],
        start_date='2015-01-01',
        end_date='2024-12-31'
    )
    data = loader.fetch_data()
    spy_prices = loader.get_price_series('SPY')
    
    regime_detector = RegimeDetector()
    regime = regime_detector.detect_regime(data['SPY'])
    
    # Test MA Crossover
    print("\n  Testing MA Crossover strategy...")
    ma_strategy = MovingAverageCrossover(fast_period=50, slow_period=200)
    ma_signals = ma_strategy.generate_signals(spy_prices)
    
    backtester_ma = Backtester(initial_capital=100000)
    ma_results = backtester_ma.run_backtest(ma_signals, regime, 'MA_Crossover')
    
    print(f"  Backtest return: {ma_results['total_return']:.2%}")
    print(f"  Number of trades: {ma_results['num_trades']}")
    
    # 2. Run Monte Carlo simulation
    print("\n[2/3] Running Monte Carlo simulation...")
    
    if len(backtester_ma.trades) == 0:
        print("  ⚠️  No trades to analyze!")
        return
    
    mc = MonteCarloSimulator(
        trades_df=ma_results['trades_df'],
        initial_capital=100000
    )
    
    # Bootstrap simulation (10,000 runs)
    bootstrap_results = mc.bootstrap_trades(num_simulations=10000)
    
    # 3. Generate outputs
    print("\n[3/3] Generating results...")
    
    # Create output directory
    os.makedirs('results/monte_carlo', exist_ok=True)
    
    # Plot results
    mc.plot_bootstrap_results('results/monte_carlo/ma_crossover_monte_carlo.png')
    
    # Generate text report
    report = mc.generate_report()
    print("\n" + report)
    
    # Save report to file
    with open('results/monte_carlo/monte_carlo_report.txt', 'w', encoding="utf-8") as f:
        f.write(report)
    print("\n✓ Saved report: results/monte_carlo/monte_carlo_report.txt")
    
    print("\n" + "="*80)
    print("MONTE CARLO ANALYSIS COMPLETE")
    print("="*80)
    print("\nKey Findings:")
    print(f"  Median Return: {bootstrap_results['returns']['median']:.2%}")
    print(f"  95% Confidence Interval: [{bootstrap_results['returns']['percentile_5']:.2%}, {bootstrap_results['returns']['percentile_95']:.2%}]")
    print(f"  Probability of Profit: {bootstrap_results['returns']['prob_profit']:.1%}")
    print(f"  Median Sharpe: {bootstrap_results['sharpe']['median']:.2f}")
    
    if bootstrap_results['returns']['prob_profit'] > 0.70:
        print(f"\n✅ Strategy appears robust!")
    else:
        print(f"\n⚠️  Strategy shows significant variance")


if __name__ == "__main__":
    main()