from app.database import engine, Base, SessionLocal
from app.models import Account, Settings

# Create all tables
Base.metadata.create_all(bind=engine)

# Initialize with default data
db = SessionLocal()
if not db.query(Account).first():
    db.add(Account(balance=100000.0))
if not db.query(Settings).first():
    db.add(Settings())
db.commit()
db.close()
print("Database initialized successfully.")
