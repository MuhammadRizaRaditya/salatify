"""Database koneksi untuk backend FastAPI SALATIFY (SQLite development / PostgreSQL produksi)."""

import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker, declarative_base


def get_database_url() -> str:
    """Kembalikan URL database yang aktif, dievaluasi saat dipanggil.

    Aturan:
    - Produksi (SALATIFY_ENV=production): DATABASE_URL wajib di-set di environment.
      Jika tidak ada, akan dilempar RuntimeError.
    - Development (SALATIFY_ENV=development atau tidak set): otomatis memakai SQLite
      lokal tanpa kredensial tertersimpan di kode.
    """
    url = os.getenv("DATABASE_URL")
    if url:
        if url.startswith("postgres://"):
            url = "postgresql+psycopg2://" + url[len("postgres://"):]
        elif url.startswith("postgresql://"):
            url = "postgresql+psycopg2://" + url[len("postgresql://"):]
        return url
    # Fallback development: SQLite lokal, tidak ada kredensial di kode
    if os.getenv("SALATIFY_ENV", "production") == "development":
        db_path = Path(__file__).resolve().parent / "salatify_dev.db"
        return "sqlite:///" + db_path.as_posix()
    # Produksi tanpa DATABASE_URL: error jangan menyembunyikan kredensial
    raise RuntimeError(
        "SALATIFY_ENV=production but DATABASE_URL not set. "
        "Set DATABASE_URL environment variable to connect to PostgreSQL."
    )


DATABASE_URL = get_database_url()

_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    pool_pre_ping=True,
    connect_args=_connect_args,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    try:
        Base.metadata.create_all(bind=engine)
    except OperationalError as exc:
        raise RuntimeError(
            "Tidak dapat terhubung ke database. Untuk pengembangan lokal, atur "
            "SALATIFY_ENV=development (otomatis memakai SQLite). Untuk produksi, atur "
            "DATABASE_URL ke PostgreSQL yang sudah dibuat."
        ) from exc
