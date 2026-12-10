
import os

from sqlalchemy import create_engine, event
from dotenv import load_dotenv
from sqlalchemy.orm import declarative_base, sessionmaker
from typing import Generator
from sqlalchemy.orm import Session
from pathlib import Path
from sqlalchemy.engine import make_url

load_dotenv()

BACKEND_ROOT = Path(__file__).resolve().parents[2]


def resolve_sqlite_database_path() -> Path:
    explicit_path = os.getenv("SQLITE_DATABASE_PATH")
    if explicit_path:
        path = Path(explicit_path).expanduser()
    else:
        database_url = os.getenv("DATABASE_URL")
        if database_url:
            url = make_url(database_url)
            if url.get_backend_name() != "sqlite":
                raise RuntimeError(
                    "This application requires SQLite. DATABASE_URL must use the sqlite dialect."
                )
            if not url.database or url.database == ":memory:":
                raise RuntimeError(
                    "SQLite deployment requires a persistent database file, not in-memory SQLite."
                )
            path = Path(url.database).expanduser()
        else:
            path = BACKEND_ROOT / "duolingo.db"

    if not path.is_absolute():
        path = BACKEND_ROOT / path

    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def get_sqlite_database_url() -> str:
    path = resolve_sqlite_database_path()
    return f"sqlite:///{path}"


DATABASE_URL = get_sqlite_database_url()

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30,
    },
)


@event.listens_for(engine, "connect")
def set_sqlite_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA busy_timeout=30000")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()