"""
Schemas Pydantic: definem o formato dos dados que entram (request)
e saem (response) da API, além de validações automáticas.
"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------------------- CLIENTE ----------------------
class ClienteBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    email: EmailStr


class ClienteCreate(ClienteBase):
    senha: str = Field(..., min_length=6, max_length=100)


class ClienteUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=120)
    email: Optional[EmailStr] = None
    senha: Optional[str] = Field(None, min_length=6, max_length=100)


class ClienteOut(ClienteBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    criado_em: datetime


# ---------------------- AUTENTICAÇÃO ----------------------
class LoginRequest(BaseModel):
    email: EmailStr
    senha: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    cliente_id: Optional[int] = None


# ---------------------- ROUPA ----------------------
class RoupaBase(BaseModel):
    tamanho: str = Field(..., max_length=10)
    cor: str = Field(..., max_length=50)
    material: Optional[str] = Field(None, max_length=80)
    estoque: int = Field(0, ge=0)
    preco_final: float = Field(..., gt=0)


class RoupaCreate(RoupaBase):
    produto_id: int


class RoupaUpdate(BaseModel):
    tamanho: Optional[str] = Field(None, max_length=10)
    cor: Optional[str] = Field(None, max_length=50)
    material: Optional[str] = Field(None, max_length=80)
    estoque: Optional[int] = Field(None, ge=0)
    preco_final: Optional[float] = Field(None, gt=0)
    produto_id: Optional[int] = None


class RoupaOut(RoupaBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    produto_id: int


# ---------------------- PRODUTO ----------------------
class ProdutoBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    descricao: Optional[str] = Field(None, max_length=500)
    categoria: str = Field(..., max_length=80)
    preco_base: float = Field(..., gt=0)


class ProdutoCreate(ProdutoBase):
    pass


class ProdutoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=150)
    descricao: Optional[str] = Field(None, max_length=500)
    categoria: Optional[str] = Field(None, max_length=80)
    preco_base: Optional[float] = Field(None, gt=0)


class ProdutoOut(ProdutoBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    criado_em: datetime


class ProdutoComRoupas(ProdutoOut):
    roupas: List[RoupaOut] = []
