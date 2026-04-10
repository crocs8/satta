from statistics import mean


def moving_average_crossover_signals(candles: list[dict], short_window: int = 10, long_window: int = 50) -> list[dict]:
    """Compute MA crossover signals.

    Uses pure Python rolling means so the module still works in constrained
    environments where pandas may be unavailable.
    """
    if not candles:
        return []

    closes = [float(c["close"]) for c in candles]
    timestamps = [c["timestamp"] for c in candles]

    short_ma = [None] * len(closes)
    long_ma = [None] * len(closes)

    for i in range(len(closes)):
        if i + 1 >= short_window:
            short_ma[i] = mean(closes[i + 1 - short_window : i + 1])
        if i + 1 >= long_window:
            long_ma[i] = mean(closes[i + 1 - long_window : i + 1])

    signals = []
    prev_signal = 0
    for i, close in enumerate(closes):
        if short_ma[i] is None or long_ma[i] is None:
            continue

        current_signal = 1 if short_ma[i] > long_ma[i] else -1 if short_ma[i] < long_ma[i] else 0
        if current_signal == 1 and prev_signal <= 0:
            signals.append({"timestamp": timestamps[i], "type": "BUY", "price": close})
        elif current_signal == -1 and prev_signal >= 0:
            signals.append({"timestamp": timestamps[i], "type": "SELL", "price": close})
        prev_signal = current_signal

    return signals
