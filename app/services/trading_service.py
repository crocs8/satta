from sqlalchemy.orm import Session

from app.models.holding import Holding
from app.models.trade import Trade
from app.models.wallet import Wallet


def buy_asset(db: Session, user_id: int, symbol: str, quantity: float, price: float) -> str:
    wallet = db.query(Wallet).filter(Wallet.user_id == user_id).first()
    if wallet is None:
        raise ValueError("Wallet not found")

    cost = quantity * price
    if wallet.available_balance < cost:
        raise ValueError("Insufficient balance")

    holding = db.query(Holding).filter(Holding.user_id == user_id, Holding.symbol == symbol).first()
    if holding is None:
        holding = Holding(user_id=user_id, symbol=symbol, quantity=0, avg_buy_price=0)
        db.add(holding)

    new_total_qty = holding.quantity + quantity
    if new_total_qty > 0:
        holding.avg_buy_price = ((holding.quantity * holding.avg_buy_price) + cost) / new_total_qty
    holding.quantity = new_total_qty

    wallet.available_balance -= cost

    trade = Trade(user_id=user_id, symbol=symbol, side="BUY", quantity=quantity, price=price, notional=cost)
    db.add(trade)
    db.commit()
    return f"Bought {quantity} {symbol} at {price}"


def sell_asset(db: Session, user_id: int, symbol: str, quantity: float, price: float) -> str:
    wallet = db.query(Wallet).filter(Wallet.user_id == user_id).first()
    holding = db.query(Holding).filter(Holding.user_id == user_id, Holding.symbol == symbol).first()

    if wallet is None:
        raise ValueError("Wallet not found")
    if holding is None or holding.quantity < quantity:
        raise ValueError("Insufficient quantity to sell")

    proceeds = quantity * price
    holding.quantity -= quantity
    if holding.quantity == 0:
        holding.avg_buy_price = 0

    wallet.available_balance += proceeds

    trade = Trade(user_id=user_id, symbol=symbol, side="SELL", quantity=quantity, price=price, notional=proceeds)
    db.add(trade)
    db.commit()

    return f"Sold {quantity} {symbol} at {price}"
