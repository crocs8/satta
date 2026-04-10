from __future__ import annotations

from datetime import datetime, timedelta
import random

import numpy as np
import pandas as pd

from app.utils.seed_data import DEFAULT_SYMBOLS


class MarketService:
    """Provides market ticker + candle data.

    MVP uses deterministic mock data for reliability.
    """

    def __init__(self):
        self._seed_map = {symbol: idx + 1 for idx, symbol in enumerate(DEFAULT_SYMBOLS)}

    def get_tickers(self) -> list[dict]:
        tickers: list[dict] = []
        for symbol in DEFAULT_SYMBOLS:
            base = self._base_price(symbol)
            random.seed(self._seed_map[symbol] + int(datetime.utcnow().timestamp() // 5))
            pct_change = random.uniform(-2.5, 2.5)
            price = round(base * (1 + pct_change / 100), 2)
            volume = round(random.uniform(1000, 500000), 2)
            tickers.append(
                {
                    "symbol": symbol,
                    "price": price,
                    "change_percent": round(pct_change, 2),
                    "volume": volume,
                }
            )
        return tickers

    def get_latest_price(self, symbol: str) -> float:
        ticker_map = {item["symbol"]: item for item in self.get_tickers()}
        if symbol not in ticker_map:
            raise ValueError(f"Symbol {symbol} not supported")
        return ticker_map[symbol]["price"]

    def get_candles(self, symbol: str, interval: str = "1m", limit: int = 100) -> list[dict]:
        if interval not in {"1m", "5m", "1d"}:
            raise ValueError("interval must be one of: 1m, 5m, 1d")

        freq_map = {"1m": "min", "5m": "5min", "1d": "D"}
        step_minutes = {"1m": 1, "5m": 5, "1d": 24 * 60}
        end = datetime.utcnow()
        start = end - timedelta(minutes=step_minutes[interval] * limit)

        random.seed(hash(symbol) % 10_000)
        base_price = self._base_price(symbol)
        noise = np.random.normal(0, 0.4, size=limit).cumsum()
        closes = np.maximum(base_price + noise, 1)
        opens = np.concatenate(([closes[0]], closes[:-1]))
        highs = np.maximum(opens, closes) + np.random.uniform(0.1, 1.5, size=limit)
        lows = np.minimum(opens, closes) - np.random.uniform(0.1, 1.2, size=limit)
        volumes = np.random.uniform(1000, 100000, size=limit)

        frame = pd.DataFrame(
            {
                "timestamp": pd.date_range(start=start, end=end, periods=limit).astype(str),
                "open": opens,
                "high": highs,
                "low": lows,
                "close": closes,
                "volume": volumes,
            }
        )

        return frame.round(2).to_dict(orient="records")

    @staticmethod
    def _base_price(symbol: str) -> float:
        map_base = {
            "BTCUSDT": 65000,
            "ETHUSDT": 3200,
            "AAPL": 185,
            "MSFT": 410,
            "RELIANCE.NS": 2900,
        }
        return map_base.get(symbol, 100.0)
