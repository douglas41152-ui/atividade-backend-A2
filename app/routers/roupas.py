"""
Rotas relacionadas a Roupas (variações de Produto: tamanho, cor, estoque).
CRUD completo, protegido por JWT.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/roupas", tags=["Roupas"])


def _validar_produto(produto_id: int, db: Session):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto relacionado não encontrado")
    return produto


@router.post("/", response_model=schemas.RoupaOut, status_code=status.HTTP_201_CREATED)
def criar_roupa(
    roupa: schemas.RoupaCreate,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    """Cria uma roupa vinculada a um produto existente (produto_id)."""
    _validar_produto(roupa.produto_id, db)

    nova_roupa = models.Roupa(**roupa.model_dump())
    db.add(nova_roupa)
    db.commit()
    db.refresh(nova_roupa)
    return nova_roupa


@router.get("/", response_model=list[schemas.RoupaOut])
def listar_roupas(
    produto_id: int | None = None,
    db: Session = Depends(get_db),
):
    """Lista roupas. Aceita filtro opcional por produto_id. Rota pública (catálogo)."""
    query = db.query(models.Roupa)
    if produto_id:
        query = query.filter(models.Roupa.produto_id == produto_id)
    return query.all()


@router.get("/{roupa_id}", response_model=schemas.RoupaOut)
def obter_roupa(roupa_id: int, db: Session = Depends(get_db)):
    roupa = db.query(models.Roupa).filter(models.Roupa.id == roupa_id).first()
    if not roupa:
        raise HTTPException(status_code=404, detail="Roupa não encontrada")
    return roupa


@router.put("/{roupa_id}", response_model=schemas.RoupaOut)
def atualizar_roupa(
    roupa_id: int,
    dados: schemas.RoupaUpdate,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    roupa = db.query(models.Roupa).filter(models.Roupa.id == roupa_id).first()
    if not roupa:
        raise HTTPException(status_code=404, detail="Roupa não encontrada")

    dados_dict = dados.model_dump(exclude_unset=True)
    if "produto_id" in dados_dict:
        _validar_produto(dados_dict["produto_id"], db)

    for campo, valor in dados_dict.items():
        setattr(roupa, campo, valor)

    db.commit()
    db.refresh(roupa)
    return roupa


@router.delete("/{roupa_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_roupa(
    roupa_id: int,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    roupa = db.query(models.Roupa).filter(models.Roupa.id == roupa_id).first()
    if not roupa:
        raise HTTPException(status_code=404, detail="Roupa não encontrada")

    db.delete(roupa)
    db.commit()
    return None
