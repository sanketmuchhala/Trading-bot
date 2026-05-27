from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Account, Position, TradeHistory, Settings
from app.market_data import get_live_price, get_historical_data
from app.strategies import evaluate_strategy
from apscheduler.schedulers.background import BackgroundScheduler
import logging
import math

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def execute_trade(db: Session, symbol: str, action: str, price: float, amount: float, strategy: str):
    account = db.query(Account).first()
    position = db.query(Position).filter(Position.symbol == symbol).first()

    if action == "BUY":
        shares_to_buy = amount / price
        if account.balance >= amount:
            account.balance -= amount
            if position:
                # Update average entry price
                total_cost = (position.shares * position.entry_price) + amount
                position.shares += shares_to_buy
                position.entry_price = total_cost / position.shares
            else:
                position = Position(symbol=symbol, shares=shares_to_buy, entry_price=price, current_price=price)
                db.add(position)

            history = TradeHistory(symbol=symbol, action="BUY", shares=shares_to_buy, price=price, strategy=strategy)
            db.add(history)
            logger.info(f"Executed BUY {shares_to_buy} shares of {symbol} at {price}")

    elif action == "SELL":
        if position and position.shares > 0:
            # Sell all shares for simplicity
            shares_to_sell = position.shares
            sale_value = shares_to_sell * price
            pnl = sale_value - (shares_to_sell * position.entry_price)

            account.balance += sale_value
            db.delete(position)

            history = TradeHistory(symbol=symbol, action="SELL", shares=shares_to_sell, price=price, pnl=pnl, strategy=strategy)
            db.add(history)
            logger.info(f"Executed SELL {shares_to_sell} shares of {symbol} at {price}. PNL: {pnl}")

    db.commit()

def bot_loop():
    db = SessionLocal()
    try:
        settings = db.query(Settings).first()
        if not settings or not settings.bot_active:
            return

        symbol = settings.symbol
        strategy = settings.strategy

        # We need enough historical data for the slow SMA if we use it
        period = "1y" if strategy == "sma_crossover" else "1mo"
        interval = "1d" # using daily for robust signals, or "1h" for faster trading

        df = get_historical_data(symbol, period=period, interval=interval)
        if df.empty:
            logger.warning(f"Could not fetch historical data for {symbol}")
            return

        params = {
            'rsi_period': settings.rsi_period,
            'rsi_overbought': settings.rsi_overbought,
            'rsi_oversold': settings.rsi_oversold,
            'sma_fast': settings.sma_fast,
            'sma_slow': settings.sma_slow,
            'bollinger_period': settings.bollinger_period,
            'bollinger_std': settings.bollinger_std
        }

        signal = evaluate_strategy(strategy, df, params)
        logger.info(f"Evaluated {strategy} for {symbol}. Signal: {signal}")

        if signal in ["BUY", "SELL"]:
            current_price = get_live_price(symbol)
            if current_price > 0:
                execute_trade(db, symbol, signal, current_price, settings.trade_amount, strategy)

        # Update current prices for active positions
        positions = db.query(Position).all()
        for p in positions:
            p.current_price = get_live_price(p.symbol)
        db.commit()

    except Exception as e:
        logger.error(f"Bot error: {e}")
    finally:
        db.close()

scheduler = BackgroundScheduler()
# Run bot loop every minute for demonstration (in reality, depends on strategy timeframe)
scheduler.add_job(bot_loop, 'interval', minutes=1)

def start_bot():
    if not scheduler.running:
        scheduler.start()
        logger.info("Bot scheduler started.")

def stop_bot():
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Bot scheduler stopped.")
