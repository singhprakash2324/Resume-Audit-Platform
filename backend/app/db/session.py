from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.utils.logger import logger


def _create_db_engine():
    db_uri = settings.sqlalchemy_database_uri
    if db_uri.startswith("sqlite"):
        return create_engine(
            db_uri,
            connect_args={"check_same_thread": False},
        )

    pg_engine = create_engine(
        db_uri,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5},
    )
    if settings.DATABASE_URL or (
        settings.ENVIRONMENT != "local" and settings.POSTGRES_SERVER != "localhost"
    ):
        return pg_engine

    # Fall back to SQLite if Postgres is unreachable or unconfigured so the API
    # works out of the box locally or before a managed DB is attached.
    try:
        with pg_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return pg_engine
    except Exception as exc:
        pg_engine.dispose()
        sqlite_uri = "sqlite:///./resume_audit.db"
        logger.warning(
            f"PostgreSQL unavailable ({exc}); falling back to local SQLite at {sqlite_uri}"
        )
        return create_engine(
            sqlite_uri,
            connect_args={"check_same_thread": False},
        )


engine = _create_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    import app.db.base  # noqa: F401
    from app.db.base_class import Base

    Base.metadata.create_all(bind=engine)
