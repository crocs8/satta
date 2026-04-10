from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.trade import Trade
from app.routes.auth import get_current_user
from app.schemas.trade import TradeRequest, TradeResponse
from app.services.market_service import MarketService
from app.services.trading_service import buy_asset, sell_asset

router = APIRouter(prefix="/api/trading", tags=["trading"])
market_service = MarketService()


@router.post("/buy", response_model=TradeResponse)
def buy(payload: TradeRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        price = market_service.get_latest_price(payload.symbol)
        message = buy_asset(db, user.id, payload.symbol, payload.quantity, price)
        return TradeResponse(status="success", message=message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/sell", response_model=TradeResponse)
def sell(payload: TradeRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        price = market_service.get_latest_price(payload.symbol)
        message = sell_asset(db, user.id, payload.symbol, payload.quantity, price)
        return TradeResponse(status="success", message=message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/history")
def history(db: Session = Depends(get_db), user=Depends(get_current_user)):
    rows = (
        db.query(Trade)
        .filter(Trade.user_id == user.id)
        .order_by(Trade.created_at.desc())
        .limit(200)
        .all()
    )
    return [
        {
            "id": row.id,
            "symbol": row.symbol,
            "side": row.side,
            "quantity": row.quantity,
            "price": row.price,
            "notional": row.notional,
            "created_at": row.created_at,
        }
        for row in rows
    ]
