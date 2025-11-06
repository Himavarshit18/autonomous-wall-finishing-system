from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "trajectory.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# Create engine with sensible defaults for a write-heavy, single-process server
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30},
    pool_pre_ping=True,
)

# Apply pragmas on connect to improve write concurrency and performance
@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        # WAL mode for better concurrency
        cursor.execute("PRAGMA journal_mode=WAL;")
        # Increase cache size (negative means KB)
        cursor.execute("PRAGMA cache_size=-64000;")
        # Synchronous NORMAL for better perf while keeping decent durability
        cursor.execute("PRAGMA synchronous=NORMAL;")
        # Enable foreign keys
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

# Session factory: avoid autoflush to reduce unexpected flushes under load
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()
