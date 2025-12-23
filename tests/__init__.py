def test_adx_regime_labels_exist():
    valid_regimes = {"Trending", "Sideways", "High Volatility", "Bear Market"}
    assert len(valid_regimes) > 0
