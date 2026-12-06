import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables without overriding live server variables
load_dotenv()

IS_PROD = os.getenv("ENV", "development").strip().lower() == "production"

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", 4000))
DB_NAME = os.getenv("DB_NAME", "test")

# Fail fast in production if TiDB credentials are missing
if IS_PROD and not all([DB_USER, DB_PASSWORD, DB_HOST]):
    raise RuntimeError("CRITICAL: DB_USER, DB_PASSWORD, and DB_HOST must be set in production!")

# TiDB cloud connection for MySQL
database_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER or "root",
    password=DB_PASSWORD or "",
    host=DB_HOST or "localhost",
    port=DB_PORT,
    database=DB_NAME,
    query={"charset": "utf8mb4"},
)

engine = create_engine(
    database_url,
    connect_args={
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
    } if IS_PROD else {},
    pool_pre_ping=True,   # Tests connection health before every query
    pool_recycle=300,     # Refreshes connections every 5 mins (safer for serverless DBs like TiDB)
    pool_size=5,          # Keeps 5 persistent connections ready
    max_overflow=10,      # Allows up to 10 extra temporary connections during spikes
    pool_timeout=30       # Waits up to 30 seconds for a free connection
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
