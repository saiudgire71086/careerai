import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. Define your standard MySQL connection string for cPanel
# You will need to replace these values with your actual cPanel Database credentials
DB_USER = "sidheshwarudgire_careerai"
DB_PASSWORD = "f28&+fuRu@%+K72B"
DB_HOST = "103.191.208.92" # Changed to 127.0.0.1 for cPanel internal routing
DB_NAME = "sidheshwarudgire_careerai"

from sqlalchemy.engine import URL

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=3306,
    database=DB_NAME
)

# 2. Create the SQLAlchemy engine (No special SSL required for local cPanel DB)
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=280
)

# 3. Setup ORM
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

if __name__ == "__main__":
    # Test connection when running db.py directly
    from sqlalchemy import text
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT VERSION();"))
            version = result.scalar()
            print(f"🎉 Successfully connected to cPanel MySQL Database!")
            print(f"Database Version: {version}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\nMake sure you have updated DB_USER, DB_PASSWORD, and DB_NAME in db.py!")
