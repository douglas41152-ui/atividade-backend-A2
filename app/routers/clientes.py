"""
Rotas relacionadas a Clientes: cadastro, login (JWT) e CRUD.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.post("/", response_model=schemas.ClienteOut, status_code=status.HTTP_201_CREATED)
def cadastrar_cliente(cliente: schemas.ClienteCreate, db: Session = Depends(get_db)):
    """Cadastra um novo cliente na loja."""
    existente = db.query(models.Cliente).filter(
        models.Cliente.email == cliente.email
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")

    novo_cliente = models.Cliente(
        nome=cliente.nome,
        email=cliente.email,
        senha_hash=auth.hash_senha(cliente.senha),
    )
    db.add(novo_cliente)
    db.commit()
    db.refresh(novo_cliente)
    return novo_cliente


@router.post("/login", response_model=schemas.Token)
def login(dados: schemas.LoginRequest, db: Session = Depends(get_db)):
    """Autentica o cliente e retorna um token JWT."""
    cliente = db.query(models.Cliente).filter(
        models.Cliente.email == dados.email
    ).first()
    if not cliente or not auth.verificar_senha(dados.senha, cliente.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha inválidos",
        )
    access_token = auth.criar_access_token(data={"sub": str(cliente.id)})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.ClienteOut)
def meu_perfil(cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual)):
    """Retorna os dados do cliente autenticado (rota protegida)."""
    return cliente_atual


@router.get("/", response_model=list[schemas.ClienteOut])
def listar_clientes(
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    """Lista todos os clientes (rota protegida)."""
    return db.query(models.Cliente).all()


@router.get("/{cliente_id}", response_model=schemas.ClienteOut)
def obter_cliente(
    cliente_id: int,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return cliente


@router.put("/{cliente_id}", response_model=schemas.ClienteOut)
def atualizar_cliente(
    cliente_id: int,
    dados: schemas.ClienteUpdate,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    """Atualiza os dados do cliente (somente o próprio cliente pode se editar)."""
    if cliente_atual.id != cliente_id:
        raise HTTPException(status_code=403, detail="Sem permissão para editar este cliente")

    cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    if dados.nome is not None:
        cliente.nome = dados.nome
    if dados.email is not None:
        cliente.email = dados.email
    if dados.senha is not None:
        cliente.senha_hash = auth.hash_senha(dados.senha)

    db.commit()
    db.refresh(cliente)
    return cliente


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_cliente(
    cliente_id: int,
    db: Session = Depends(get_db),
    cliente_atual: models.Cliente = Depends(auth.obter_cliente_atual),
):
    if cliente_atual.id != cliente_id:
        raise HTTPException(status_code=403, detail="Sem permissão para excluir este cliente")

    cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    db.delete(cliente)
    db.commit()
    return None
