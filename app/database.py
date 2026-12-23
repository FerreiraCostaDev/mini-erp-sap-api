import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Se não existir a variável DATABASE_URL, usa um SQLite local (bom para estudar).
# Para usar PostgreSQL, defina por exemplo:
# DATABASE_URL=postgresql://usuario:senha@localhost:5432/mini_erp
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mini_erp.db")

if DATABASE_URL.startswith("sqlite"):
    # O SQLite precisa dessa opção para funcionar com o FastAPI
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()


def get_db():
    """Abre uma sessão com o banco para cada requisição e fecha no final."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
