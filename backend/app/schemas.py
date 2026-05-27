from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime

class AccountBase(BaseModel):
    balance: float

class Account(AccountBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class PositionBase(BaseModel):
    symbol: str
    shares: float
    entry_price: float
    current_price: float

class Position(PositionBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class TradeHistoryBase(BaseModel):
    symbol: str
    action: str
    shares: float
    price: float
    pnl: Optional[float] = None
    strategy: str

class TradeHistory(TradeHistoryBase):
    id: int
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)

class SettingsBase(BaseModel):
    strategy: str
    symbol: str
    bot_active: bool
    trade_amount: float
    rsi_period: int
    rsi_overbought: int
    rsi_oversold: int
    sma_fast: int
    sma_slow: int
    bollinger_period: int
    bollinger_std: float

class SettingsUpdate(SettingsBase):
    pass

class Settings(SettingsBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class DashboardData(BaseModel):
    account: Account
    positions: List[Position]
    history: List[TradeHistory]
    settings: Settings
    model_config = ConfigDict(from_attributes=True)
