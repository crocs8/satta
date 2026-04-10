from pydantic import BaseModel, Field


class TradeRequest(BaseModel):
    symbol: str
    quantity: float = Field(gt=0)


class TradeResponse(BaseModel):
    status: str
    message: str
