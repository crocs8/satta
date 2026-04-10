from app.services.strategy_service import moving_average_crossover_signals


def test_strategy_returns_signals_shape():
    candles = []
    for i in range(100):
        candles.append({"timestamp": f"2025-01-01T00:{i:02d}:00", "close": 100 + i * 0.5})

    signals = moving_average_crossover_signals(candles, short_window=5, long_window=20)
    assert isinstance(signals, list)
    if signals:
        assert {"timestamp", "type", "price"}.issubset(signals[0].keys())
