from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models import Account, Position, TradeHistory, Settings
from app.schemas import DashboardData, SettingsUpdate
from app.bot import start_bot, stop_bot
from app.market_data import get_historical_data

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Trading Bot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    start_bot()

@app.get("/api/dashboard", response_model=DashboardData)
def get_dashboard(db: Session = Depends(get_db)):
    account = db.query(Account).first()
    positions = db.query(Position).all()
    history = db.query(TradeHistory).order_by(TradeHistory.timestamp.desc()).limit(50).all()
    settings = db.query(Settings).first()

    if not account or not settings:
        raise HTTPException(status_code=404, detail="Database not initialized")

    return DashboardData(
        account=account,
        positions=positions,
        history=history,
        settings=settings
    )

@app.put("/api/settings")
def update_settings(settings_update: SettingsUpdate, db: Session = Depends(get_db)):
    settings = db.query(Settings).first()
    if not settings:
        raise HTTPException(status_code=404, detail="Settings not found")

    for key, value in settings_update.dict().items():
        setattr(settings, key, value)

    db.commit()
    return {"message": "Settings updated"}

@app.get("/api/chart/{symbol}")
def get_chart_data(symbol: str, period: str = "1mo", interval: str = "1d"):
    df = get_historical_data(symbol, period=period, interval=interval)
    if df.empty:
        raise HTTPException(status_code=404, detail="No data found")

    # Format for recharts
    data = []
    for index, row in df.iterrows():
        data.append({
            "date": index.strftime("%Y-%m-%d %H:%M"),
            "price": row["Close"]
        })
    return data
