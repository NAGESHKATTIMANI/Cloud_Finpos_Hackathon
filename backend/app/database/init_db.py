"""Database initialization utilities."""

import logging

from sqlalchemy import text

from app.database.connection import Base, engine


logger = logging.getLogger("finops")


def initialize_database() -> None:
    """Create database schema and verify the database connection."""
    logger.info("Initializing database schema")

    Base.metadata.create_all(bind=engine)

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Database connection verification failed")
        raise

    logger.info("Database schema ready")