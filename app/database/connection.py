from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import QueuePool
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# TODO: Consider using NullPool for SQLite in production
# Had some issues with connection pooling in tests, might need to revisit
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,  # Tuned this after load testing - was 5 originally
    max_overflow=20,  # Had to increase from 10 due to concurrent requests
    pool_pre_ping=True,  # Essential for production - prevents stale connections
    pool_recycle=3600,  # 1 hour seems reasonable, might adjust based on DB config
    echo=settings.DEBUG,  # Only in dev - too verbose for prod
    # Note: removed pool_timeout - using default 30s
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class
Base = declarative_base()

# SQLite optimization - learned this the hard way during development
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set SQLite pragmas for better performance - copied from another project"""
    if "sqlite" in settings.DATABASE_URL:
        cursor = dbapi_connection.cursor()
        # These settings made a huge difference in test performance
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")  # Much faster than DELETE
        cursor.execute("PRAGMA synchronous=NORMAL")  # Good balance of speed/safety
        cursor.execute("PRAGMA cache_size=10000")  # 10MB cache
        cursor.execute("PRAGMA temp_store=MEMORY")  # Use memory for temp tables
        cursor.close()

# Connection monitoring - useful for debugging connection issues
@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_connection, connection_record, connection_proxy):
    """Log when a connection is checked out from the pool"""
    # Only log in debug mode to avoid spam
    if settings.DEBUG:
        logger.debug("Connection checked out from pool")

@event.listens_for(engine, "checkin")
def receive_checkin(dbapi_connection, connection_record):
    """Log when a connection is checked in to the pool"""
    if settings.DEBUG:
        logger.debug("Connection checked in to pool")

def get_db():
    """Dependency to get database session with error handling"""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()

def get_db_sync():
    """Get database session synchronously (for non-async contexts)"""
    # Used in some utility functions that aren't async
    return SessionLocal()

def create_tables():
    """Create all tables in the database"""
    try:
        # Import here to avoid circular imports
        from app.models.database import User, CalorieQuery
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")
        raise

def get_connection_stats():
    """Get database connection pool statistics - useful for monitoring"""
    pool = engine.pool
    return {
        "pool_size": pool.size(),
        "checked_in": pool.checkedin(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow(),
        "invalid": pool.invalid()
    }

