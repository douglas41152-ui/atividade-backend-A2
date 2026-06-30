"""
Rotas relacionadas a Produtos (CRUD completo, protegido por JWT).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/produtos", tags=["Produtos"])


@router.post("/", response_model=schemas.ProdutoOut, status_code=status.HTTP_201_CREATED)
def criar_produto(
    produto: schemas.ProdutoCreate,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    novo_produto = models.Produto(**produto.model_dump())
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    return novo_produto


@router.get("/", response_model=list[schemas.ProdutoOut])
def listar_produtos(
    categoria: str | None = None,
    db: Session = Depends(get_db),
):
    """Lista produtos. Aceita filtro opcional por categoria. Rota pública (catálogo)."""
    query = db.query(models.Produto)
    if categoria:
        query = query.filter(models.Produto.categoria == categoria)
    return query.all()


@router.get("/{produto_id}", response_model=schemas.ProdutoComRoupas)
def obter_produto(produto_id: int, db: Session = Depends(get_db)):
    """Obtém um produto e suas roupas (variações) relacionadas."""
    produto = (
        db.query(models.Produto)
        .options(joinedload(models.Produto.roupas))
        .filter(models.Produto.id == produto_id)
        .first()
    )
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto


@router.put("/{produto_id}", response_model=schemas.ProdutoOut)
def atualizar_produto(
    produto_id: int,
    dados: schemas.ProdutoUpdate,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(produto, campo, valor)

    db.commit()
    db.refresh(produto)
    return produto


@router.delete("/{produto_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_produto(
    produto_id: int,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    db.delete(produto)  # cascade exclui também as roupas relacionadas
    db.commit()
    return None
