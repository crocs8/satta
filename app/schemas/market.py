from pydantic import BaseModel


class Ticker(BaseModel):
    symbol: str
    price: float
    change_percent: float
    volume: float
