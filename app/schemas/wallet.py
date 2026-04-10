from pydantic import BaseModel


class HoldingView(BaseModel):
    symbol: str
    quantity: float
    avg_buy_price: float
    current_price: float
    market_value: float
    unrealized_pl: float


class WalletView(BaseModel):
    initial_balance: float
    available_balance: float
    invested_amount: float
    total_value: float
    profit_loss: float
    holdings: list[HoldingView]
