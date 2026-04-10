from sqlalchemy import Column, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.database import Base


class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    initial_balance = Column(Float, default=100000.0, nullable=False)
    available_balance = Column(Float, default=100000.0, nullable=False)

    user = relationship("User", back_populates="wallet")
