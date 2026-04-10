from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.holding import Holding
from app.models.wallet import Wallet
from app.routes.auth import get_current_user
from app.services.market_service import MarketService

router = APIRouter(prefix="/api/wallet", tags=["wallet"])
market_service = MarketService()


@router.get("/me")
def get_wallet(db: Session = Depends(get_db), user=Depends(get_current_user)):
    wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
    if wallet is None:
        raise HTTPException(status_code=404, detail="Wallet not found")

    holdings = db.query(Holding).filter(Holding.user_id == user.id).all()

    holding_views = []
    invested_amount = 0.0
    current_value = 0.0
    for holding in holdings:
        current_price = market_service.get_latest_price(holding.symbol)
        market_value = holding.quantity * current_price
        cost = holding.quantity * holding.avg_buy_price
        invested_amount += cost
        current_value += market_value
        holding_views.append(
            {
                "symbol": holding.symbol,
                "quantity": round(holding.quantity, 4),
                "avg_buy_price": round(holding.avg_buy_price, 2),
                "current_price": current_price,
                "market_value": round(market_value, 2),
                "unrealized_pl": round(market_value - cost, 2),
            }
        )

    total_value = wallet.available_balance + current_value
    pnl = total_value - wallet.initial_balance
    return {
        "initial_balance": round(wallet.initial_balance, 2),
        "available_balance": round(wallet.available_balance, 2),
        "invested_amount": round(invested_amount, 2),
        "total_value": round(total_value, 2),
        "profit_loss": round(pnl, 2),
        "holdings": holding_views,
    }
