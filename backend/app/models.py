from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base

class Account(Base):
    __tablename__ = "account"
    id = Column(Integer, primary_key=True, index=True)
    balance = Column(Float, default=100000.0)

class Position(Base):
    __tablename__ = "positions"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True)
    shares = Column(Float)
    entry_price = Column(Float)
    current_price = Column(Float, default=0.0)

class TradeHistory(Base):
    __tablename__ = "trade_history"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True)
    action = Column(String) # "BUY" or "SELL"
    shares = Column(Float)
    price = Column(Float)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    pnl = Column(Float, nullable=True) # Profit/Loss for SELL orders
    strategy = Column(String)

class Settings(Base):
    __tablename__ = "settings"
    id = Column(Integer, primary_key=True, index=True)
    strategy = Column(String, default="rsi") # "rsi", "macd", "mean_reversion"
    symbol = Column(String, default="AAPL")
    bot_active = Column(Boolean, default=False)
    trade_amount = Column(Float, default=1000.0) # Fixed amount per trade
    # Strategy specific params
    rsi_period = Column(Integer, default=14)
    rsi_overbought = Column(Integer, default=70)
    rsi_oversold = Column(Integer, default=30)
    sma_fast = Column(Integer, default=50)
    sma_slow = Column(Integer, default=200)
    bollinger_period = Column(Integer, default=20)
    bollinger_std = Column(Float, default=2.0)
