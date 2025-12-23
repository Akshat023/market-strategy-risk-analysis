"""
Run live strategy monitoring dashboard
"""
import sys
sys.path.append('.')

from src.live_monitor import LiveMonitor


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    LIVE STRATEGY MONITORING DASHBOARD                        ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  This dashboard monitors live market data and shows what your strategies     ║
║  would do in real-time (paper trading only - no actual trades executed).     ║
║                                                                              ║
║  Features:                                                                   ║
║  • Real-time price updates                                                   ║
║  • Regime detection (TRENDING vs MEAN_REVERTING)                             ║
║  • Strategy signals (MA Crossover + Mean Reversion)                          ║
║  • Paper trading simulation                                                  ║
║  • Performance tracking                                                      ║
║                                                                              ║
║  Press Ctrl+C to stop monitoring                                             ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    ticker = input("Enter ticker to monitor (default: SPY): ").strip().upper() or 'SPY'
    
    try:
        update_interval = int(input("Update interval in seconds (default: 60): ").strip() or 60)
    except:
        update_interval = 60
    
    print(f"\n🚀 Starting live monitor for {ticker}...")
    print(f"⏱️  Update interval: {update_interval} seconds")
    print("\n")
    
    # Create and run monitor
    monitor = LiveMonitor(ticker=ticker)
    monitor.run_live(update_interval=update_interval)


if __name__ == "__main__":
    main()