import os
from dotenv import load_dotenv
from sqlalchemy import create_engine,URL
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables without overriding live server variables
load_dotenv()

IS_PROD = os.getenv("ENV", "development").strip().lower() == "production"

DATABASE_URL = os.getenv("DATABASE_URL")

# Fail fast in production if DATABASE_URL is missing instead of falling back to localhost
if IS_PROD and not DATABASE_URL:
    raise RuntimeError("CRITICAL: DATABASE_URL environment variable must be set in production!")

#  this is for mysql direct connection 

if not DATABASE_URL:
    DATABASE_URL = "mysql+pymysql://root:@localhost:3306/info_share_db?charset=utf8mb4"
elif "charset=" not in DATABASE_URL:
    separator = "&" if "?" in DATABASE_URL else "?"
    DATABASE_URL = f"{DATABASE_URL}{separator}charset=utf8mb4"

# TiDB cloud connection for mysql 

    database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.environ.get("DB_USER"),
    password=os.environ.get("DB_PASSWORD"),
    host=os.environ.get("DB_HOST"),
    port=int(os.environ.get("DB_PORT", 4000)),
    database=os.environ.get("DB_NAME", "test"),
)

# engine = create_engine(
#     DATABASE_URL,
#     pool_pre_ping=True,   # Tests connection health before every query
#     pool_recycle=3600,    # Refreshes connections every 1 hour to prevent MySQL timeout errors
#     pool_size=5,          # Keeps 5 persistent connections ready (safe for starter cloud DBs)
#     max_overflow=10,      # Allows up to 10 extra temporary connections during traffic spikes
#     pool_timeout=30       # Waits up to 30 seconds for a free connection before raising an error
# )

engine = create_engine(
    database_url,
    connect_args={
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
    },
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
