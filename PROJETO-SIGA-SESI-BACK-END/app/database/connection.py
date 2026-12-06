import fcntl
import os
import sqlite3
import tempfile
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import BASE_DIR, settings


def initialize_database(path: Path) -> None:
    """Inicializa uma vez, sem substituir um banco existente."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock_path = path.parent / ".init.lock"
    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if path.exists():
            return
        fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".siga-init-")
        os.close(fd)
        try:
            with sqlite3.connect(temporary) as db:
                db.executescript((BASE_DIR / "database" / "DB_SIGA_SESI.sql").read_text(encoding="utf-8"))
                if db.execute("PRAGMA foreign_key_check").fetchone():
                    raise RuntimeError("Banco inicial contém referências inválidas")
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)


sqlite3.register_converter("DATETIME", lambda value: __import__("datetime").datetime.fromisoformat(value.decode()))
database_path = settings.sqlite_path.expanduser().resolve()
initialize_database(database_path)
engine = create_engine(
    f"sqlite:///{database_path}",
    connect_args={"check_same_thread": False, "detect_types": sqlite3.PARSE_DECLTYPES},
)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, _connection_record):
    dbapi_connection.execute("PRAGMA foreign_keys = ON")


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
