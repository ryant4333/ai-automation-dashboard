"""
Database Initialization

Creates all database tables on application startup.
"""

from app.core.database import Base, engine
from app.models import User, Item  # Import models so Base knows about them


def init_db() -> None:
    """
    Create all database tables if they don't exist.

    This function is idempotent - safe to run multiple times.
    It will only create tables that don't already exist.
    """
    try:
        print("🔧 Initializing database...")

        # Create all tables defined in models
        Base.metadata.create_all(bind=engine)

        print("✅ Database tables created successfully")
        print(f"📊 Tables: {', '.join(Base.metadata.tables.keys())}")

    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        raise


def drop_all_tables() -> None:
    """
    Drop all database tables.

    ⚠️ WARNING: This will delete all data!
    Only use this in development/testing.
    """
    print("⚠️  Dropping all database tables...")
    Base.metadata.drop_all(bind=engine)
    print("✅ All tables dropped")
