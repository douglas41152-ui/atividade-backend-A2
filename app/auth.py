"""
Módulo de autenticação: hashing de senha (bcrypt) e geração/validação
de tokens JWT, usados para proteger as rotas da API.
"""
import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
import bcrypt
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

# Em produção, defina SECRET_KEY como variável de ambiente.
SECRET_KEY = os.getenv("SECRET_KEY", "chave-secreta-trocar-em-producao-1234567890")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# HTTPBearer: como o login é customizado (JSON com email/senha, não o
# fluxo OAuth2 padrão), usamos esse esquema para que o botão "Authorize"
# do Swagger mostre apenas um campo simples para colar o token JWT.
security_scheme = HTTPBearer()


def hash_senha(senha: str) -> str:
    senha_bytes = senha.encode("utf-8")[:72]
    return bcrypt.hashpw(senha_bytes, bcrypt.gensalt()).decode("utf-8")


def verificar_senha(senha_plana: str, senha_hash: str) -> bool:
    senha_bytes = senha_plana.encode("utf-8")[:72]
    return bcrypt.checkpw(senha_bytes, senha_hash.encode("utf-8"))


def criar_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def obter_cliente_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: Session = Depends(get_db),
) -> models.Cliente:
    """
    Dependency usada para proteger rotas: decodifica o token JWT,
    valida e retorna o cliente autenticado. Lança 401 se inválido.
    """
    token = credenciais.credentials
    credenciais_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        cliente_id: str = payload.get("sub")
        if cliente_id is None:
            raise credenciais_invalidas
        token_data = schemas.TokenData(cliente_id=int(cliente_id))
    except (JWTError, ValueError):
        raise credenciais_invalidas

    cliente = db.query(models.Cliente).filter(
        models.Cliente.id == token_data.cliente_id
    ).first()
    if cliente is None:
        raise credenciais_invalidas
    return cliente
