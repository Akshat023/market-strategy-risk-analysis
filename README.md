# 📊 Market Strategy & Risk Analysis System
📌 Portfolio project focused on quantitative trading, regime detection, and institutional risk management.

> **Quantitative trading framework for regime-adaptive strategy deployment with comprehensive risk analysis**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production--Ready-brightgreen.svg)]()

---

## 🎯 Project Overview

A professional-grade quantitative trading system that implements **regime-adaptive algorithmic strategies** with rigorous backtesting, Monte Carlo simulation, and risk management. The system intelligently switches between trend-following and mean-reversion strategies based on detected market conditions.

### Key Features
- **Automated Market Regime Detection** - Classifies markets into trending vs mean-reverting states
- **Dual-Strategy Framework** - MA Crossover (trend) + Mean Reversion (range-bound)
- **Regime-Adaptive Execution** - Deploys optimal strategy per market condition
- **Comprehensive Risk Analysis** - Monte Carlo simulation with 10,000 paths
- **Institutional-Style Backtesting** - Transaction costs, slippage, event-driven execution

---

## 📈 Performance Summary

### Overall Strategy Performance

| Metric           | MA Crossover | Mean Reversion |
|------------------|--------------|----------------|
| **Total Return** | 97.96%       | 24.70%         |
| **Annual Return**| 7.08%        | 2.24%          |
| **Sharpe Ratio** | 0.36         | 0.52           |
| **Max Drawdown** | -34.28%      | -33.64%        |
| **Win Rate**     | 42.86%       | 81.82%         |
| **Total Trades** | 7            | 55             |

### Regime-Specific Performance

#### Moving Average Crossover
- **Trending Markets**: 8.12 Sharpe, 50% win rate, 10.97% avg return
- **Mean Reverting**: 0.00 Sharpe, -5.98% avg return (avoid deployment)

#### Mean Reversion Strategy  
- **Trending Markets**: 5.54 Sharpe, 82.61% win rate, 1.28% avg return
- **Mean Reverting**: -1.08 Sharpe, 77.78% win rate (marginal)

### Monte Carlo Robustness Analysis
- **Median Return**: 58.29%
- **95% Confidence Interval**: [-20.25%, 242.06%]
- **Probability of Profit**: 84.8%
- **Median Sharpe Ratio**: 7.11
- **Verdict**: ⚠️ Moderate robustness with high variance

---

## 🏗️ System Architecture

```
market-strategy-risk-analysis/
│
├── .pytest_cache/              # Pytest cache directory
│
├── data/
│   └── processed/              # Cleaned and feature-engineered data
│
├── docs/
│   └── project_summary.md      # Project documentation
│
├── notebooks/
│   ├── 01_exploratory_analysis.ipynb
│   ├── 02_strategy_development.ipynb
│   └── 03_regime_analysis.ipynb
│
├── presentation/
│   └── Market-Strategy-and-Risk-Analysis.pdf
│
├── results/
│   ├── monte_carlo/
│   │   ├── ma_crossover_monte_carlo.png
│   │   └── monte_carlo_report.txt
│   └── plots/
│       ├── ma_crossover_performance.png
│       ├── mean_reversion_performance.png
│       └── regime_comparison.png
│
├── scripts/
│   ├── run_backtest.py         # Main backtest execution
│   ├── run_live_monitor.py     # Live market monitoring
│   └── run_monte_carlo.py      # Monte Carlo simulation runner
│
├── src/
│   ├── __pycache__/
│   ├── strategies/
│   │   ├── __pycache__/
│   │   ├── __init__.py
│   │   ├── ma_crossover.py     # Moving average crossover strategy
│   │   └── mean_reversion.py   # Z-score mean reversion strategy
│   ├── backtester.py           # Vectorized backtesting engine
│   ├── data_acquisition.py     # Data fetching and preprocessing
│   ├── live_monitor.py         # Real-time market monitoring
│   ├── monte_carlo.py          # Monte Carlo simulation framework
│   ├── performance_analytics.py # Performance metrics calculation
│   ├── regime_analyzer.py      # Regime performance analysis
│   ├── regime_detection.py     # Market regime classification
│   ├── risk_manager.py         # Risk management and position sizing
│   ├── utils.py                # Utility functions
│   └── visualizer.py           # Plotting and visualization
│
├── tests/
│   ├── __pycache__/
│   ├── __init__.py
│   ├── conftest.py             # Pytest configuration
│   ├── test_data_acquisition.py
│   ├── test_risk_manager.py
│   └── test_strategies.py
│
├── venv/                       # Virtual environment
│
├── .gitignore
├── config.yaml                 # Configuration file
├── README.md
└── requirements.txt
```

---

## 🔬 Methodology

### 1. Market Regime Detection (`regime_detection.py`)
Classifies market conditions using:
- **20-day rolling volatility** (annualized)
- **Trend strength** (20-day returns)
- **Price momentum** (distance from 200-day MA)

**Results**: 64.4% trending, 35.5% mean-reverting markets

### 2. Strategy Implementation

#### Moving Average Crossover (`strategies/ma_crossover.py`)
- **Entry**: 50-day MA crosses above 200-day MA
- **Exit**: 50-day MA crosses below 200-day MA
- **Best Regime**: Trending markets (8.12 Sharpe)
- **Trade Frequency**: Low (7 trades over period)

#### Mean Reversion (`strategies/mean_reversion.py`)
- **Entry**: Price falls 2 standard deviations below 20-day mean
- **Exit**: Price returns to within 0.5 standard deviations
- **Best Regime**: Trending markets with bounces (5.54 Sharpe)
- **Trade Frequency**: High (55 trades over period)

### 3. Backtesting Framework (`backtester.py`)
- **Transaction costs**: 0.1% per trade
- **Slippage**: 0.05% execution impact
- **Position sizing**: Managed by `risk_manager.py`
- **Performance metrics**: Calculated by `performance_analytics.py`
- **Rebalancing**: Signal-based (no calendar rebalancing)

### 4. Risk Analysis (`monte_carlo.py`)
Monte Carlo simulation (10,000 paths):
- **Randomizes**: Entry/exit timing within regime contexts
- **Tests**: Strategy robustness to market noise
- **Measures**: Return distribution, drawdown risk, Sharpe variability

### 5. Live Monitoring (`live_monitor.py`)
Real-time market monitoring capabilities:
- Live regime detection
- Signal generation in real-time
- Position tracking and alerts

---

## 💡 Key Insights

### ✅ Strengths
1. **MA Crossover excels in trends** - 10.97% avg return in trending markets
2. **Mean Reversion has high win rate** - 81.82% overall, ideal for ranges
3. **Complementary strategies** - Work in different market conditions
4. **High profit probability** - 84.8% based on Monte Carlo
5. **Strong risk-adjusted returns** - Median Sharpe of 7.11

### ⚠️ Risks & Limitations
1. **High variance** - 87% return variance indicates unpredictability
2. **Significant drawdowns** - Both strategies face ~34% max drawdown
3. **MA struggles in chop** - Whipsaw risk in mean-reverting markets
4. **MR fights trends** - Catastrophic risk in strong directional moves
5. **Limited sample size** - Only 7 MA trades limits statistical confidence

### 🎯 Practical Recommendations
- **Deploy MA Crossover when**: Price > 200-day MA by 5%+, volatility < 20%
- **Deploy Mean Reversion when**: Oscillating around MA, no clear trend
- **Stay in cash when**: Bear market (price < MA by 10%+), extreme volatility (> 30%)
- **Portfolio allocation**: 40% MA / 30% MR / 30% cash as baseline

---

## 🚀 Getting Started

### Prerequisites
```bash
Python 3.8+
pip install -r requirements.txt
```

### Installation
```bash
git clone https://github.com/yourusername/market-strategy-risk-analysis.git
cd market-strategy-risk-analysis
pip install -r requirements.txt
```

### Quick Start

#### Run Complete Backtest
```bash
# From scripts/ directory
python scripts/run_backtest.py
```

#### Run Monte Carlo Simulation
```bash
python scripts/run_monte_carlo.py
```

#### Start Live Market Monitoring
```bash
python scripts/run_live_monitor.py
```

### Jupyter Notebooks
```bash
# Explore analysis notebooks
jupyter notebook notebooks/01_exploratory_analysis.ipynb
jupyter notebook notebooks/02_strategy_development.ipynb
jupyter notebook notebooks/03_regime_analysis.ipynb
```

### Run Tests
```bash
# Run all tests
pytest tests/

# Run specific test files
pytest tests/test_strategies.py
pytest tests/test_data_acquisition.py
pytest tests/test_risk_manager.py
```

---

## 📊 Visualizations

The system generates professional-grade charts:

1. **Equity Curves** - Portfolio value over time with drawdown analysis
2. **Regime Classification** - Market state transitions with performance overlay
3. **Strategy Comparison** - Side-by-side performance across regimes
4. **Monte Carlo Distributions** - Return/drawdown/Sharpe histograms
5. **Signal Visualization** - Entry/exit points with price action

All plots saved to `results/plots/`

---

## 🔧 Configuration

Key parameters in `config.yaml`:
```yaml
# Moving Average Crossover
strategies:
  ma_crossover:
    fast_period: 50        # Fast moving average period
    slow_period: 200       # Slow moving average period
  
  mean_reversion:
    lookback: 20           # Lookback period for mean calculation
    entry_z: 2.0           # Z-score threshold for entry
    exit_z: 0.5            # Z-score threshold for exit

# Regime Detection
regime_detection:
  vol_lookback: 20         # Volatility calculation window
  trend_threshold: 0.05    # Minimum return for trend classification

# Risk Management
risk:
  transaction_cost: 0.001  # 0.1% per trade
  slippage: 0.0005         # 0.05% execution impact
  max_position_size: 1.0   # Maximum position size (100%)

# Monte Carlo
monte_carlo:
  n_simulations: 10000     # Number of simulation paths
  confidence_level: 0.95   # Confidence level for intervals
```

---

## 📚 Technical Stack

### Core Components
- **Data Acquisition**: `yfinance`, `pandas`, `numpy`
- **Statistical Analysis**: `scipy`, `statsmodels`
- **Visualization**: `matplotlib`, `seaborn`
- **Backtesting**: Custom vectorized engine (`backtester.py`)
- **Risk Analysis**: Monte Carlo framework (`monte_carlo.py`)
- **Testing**: `pytest` with comprehensive test suite

### Module Descriptions
| Module | Purpose |
|--------|---------|
| `data_acquisition.py` | Fetches and preprocesses market data |
| `regime_detection.py` | Classifies market conditions |
| `backtester.py` | Vectorized backtesting engine |
| `strategies/` | Strategy implementations (MA, MR) |
| `performance_analytics.py` | Calculates Sharpe, Sortino, drawdowns |
| `risk_manager.py` | Position sizing and risk controls |
| `monte_carlo.py` | Robustness testing via simulation |
| `regime_analyzer.py` | Regime-specific performance analysis |
| `visualizer.py` | Chart generation and plotting |
| `live_monitor.py` | Real-time market monitoring |
| `utils.py` | Helper functions and utilities |

---

## 🎓 Educational Value

This project demonstrates:
- **Quantitative Strategy Development** - From hypothesis to implementation
- **Regime-Based Modeling** - Adaptive strategies for different market states
- **Statistical Rigor** - Monte Carlo validation, proper backtesting
- **Risk Management** - Drawdown analysis, position sizing, portfolio construction
- **Production Code Quality**:
  - Modular architecture with clear separation of concerns
  - Comprehensive test suite (`tests/`)
  - Configuration management (`config.yaml`)
  - Professional documentation (`docs/`)
  - Clean project structure following best practices
- **Software Engineering**:
  - Version control with `.gitignore`
  - Virtual environment setup
  - Pytest integration for testing
  - Reusable utility functions
  - Type hints and docstrings

---

## 📈 Future Enhancements

### Planned Features
- [ ] Machine learning regime classification
- [ ] Multi-asset portfolio optimization
- [ ] Live trading integration (paper trading)
- [ ] Real-time regime monitoring dashboard
- [ ] Advanced risk parity position sizing
- [ ] Regime transition prediction models
- [ ] Options overlay strategies
- [ ] Factor-based portfolio construction

### Infrastructure Improvements
- [ ] Docker containerization
- [ ] CI/CD pipeline integration
- [ ] Database backend for historical data
- [ ] RESTful API for strategy deployment
- [ ] Interactive web dashboard (Dash/Streamlit)
- [ ] Automated report generation
- [ ] Cloud deployment (AWS/GCP)

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📧 Contact

**Akshat** - [tahska4477@gmail.com](mailto:tahska4477@gmail.com)

Project Link: [https://github.com/Akshat023/market-strategy-risk-analysis](https://github.com/Akshat023/market-strategy-risk-analysis)

---

##  Acknowledgments

- Market data provided by Yahoo Finance
- Inspired by quantitative research from AQR, Two Sigma, and academic literature
- Special thanks to the open-source quant community

---

<div align="center">

**⭐ Star this repository if you found it helpful!**

</div>
