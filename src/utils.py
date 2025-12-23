"""
Utility functions for the trading system
"""
import yaml
import pandas as pd


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration from YAML file."""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def print_section_header(title: str):
    """Print formatted section header."""
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


if __name__ == "__main__":
    # Test the functions
    config = load_config()
    print("Configuration loaded successfully!")
    print(f"Tickers: {config['data']['tickers']}")
    print(f"Initial Capital: ${config['risk_management']['initial_capital']:,.0f}")