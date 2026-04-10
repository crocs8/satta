from fastapi import APIRouter, HTTPException, Query

from app.services.market_service import MarketService
from app.services.strategy_service import moving_average_crossover_signals

router = APIRouter(prefix="/api/market", tags=["market"])
market_service = MarketService()


@router.get("/tickers")
def get_tickers():
    return market_service.get_tickers()


@router.get("/candles")
def get_candles(symbol: str = Query(...), interval: str = Query("1m"), limit: int = Query(100, ge=10, le=500)):
    try:
        return market_service.get_candles(symbol=symbol, interval=interval, limit=limit)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/strategy/signals")
def get_strategy_signals(symbol: str = Query(...), interval: str = Query("1d"), limit: int = Query(200, ge=50, le=500)):
    candles = market_service.get_candles(symbol=symbol, interval=interval, limit=limit)
    signals = moving_average_crossover_signals(candles)
    return {"symbol": symbol, "interval": interval, "signals": signals}
