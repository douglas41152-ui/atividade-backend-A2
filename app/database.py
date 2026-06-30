"""
Configuração da conexão com o banco de dados SQLite usando SQLAlchemy.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Banco de dados relacional SQLite (arquivo local loja.db)
SQLALCHEMY_DATABASE_URL = "sqlite:///./loja.db"

# check_same_thread=False é necessário apenas para SQLite,
# pois por padrão ele permite apenas uma thread por conexão.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency do FastAPI: cria uma sessão de banco por requisição
    e garante que ela seja fechada ao final.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
