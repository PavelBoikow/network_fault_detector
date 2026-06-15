from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from config.settings import DB_PATH


DB_PATH.parent.mkdir(exist_ok=True)

DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def add_column_if_not_exists(table_name: str, column_name: str, column_sql: str):
    with engine.connect() as connection:
        result = connection.execute(text(f"PRAGMA table_info({table_name})"))
        columns = [row[1] for row in result.fetchall()]

        if column_name not in columns:
            connection.execute(
                text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_sql}")
            )
            connection.commit()


def ensure_schema_updates():
    add_column_if_not_exists("incidents", "level", "TEXT DEFAULT 'warning'")
    add_column_if_not_exists("incidents", "metric_name", "TEXT")
    add_column_if_not_exists("incidents", "incident_code", "TEXT")
    add_column_if_not_exists("incidents", "recommendation", "TEXT")


def init_db():
    from app_core.db import models

    Base.metadata.create_all(bind=engine)
    ensure_schema_updates()


def init_db():
    from app_core.db import models

    Base.metadata.create_all(bind=engine)
    ensure_schema_updates()

    from app_core.db.repositories import seed_default_thresholds

    seed_default_thresholds()