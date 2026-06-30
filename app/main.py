"""
Ponto de entrada da API da loja virtual de roupas.

Para rodar localmente:
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Documentação interativa (Swagger): http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI

from app.database import Base, engine
from app.routers import clientes, produtos, roupas

# Cria as tabelas no banco SQLite caso ainda não existam
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API - Loja Virtual de Roupas",
    description=(
        "Backend completo para uma loja virtual de roupas: cadastro e login "
        "de clientes com autenticação JWT, e CRUD de produtos e roupas."
    ),
    version="1.0.0",
)

app.include_router(clientes.router)
app.include_router(produtos.router)
app.include_router(roupas.router)


@app.get("/", tags=["Status"])
def status_api():
    """Rota raiz, apenas para checar se a API está no ar."""
    return {"mensagem": "API da Loja Virtual de Roupas está no ar 🚀"}
