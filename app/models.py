"""
Modelos (tabelas) do banco de dados, mapeados com SQLAlchemy ORM.

Entidades:
- Cliente: usuário que se cadastra/loga na loja (autenticação JWT)
- Produto: produto cadastrado na loja (ex: "Camiseta Estampada")
- Roupa: variação física do produto (tamanho, cor, material, estoque)
          -> Relacionamento 1:N entre Produto e Roupa
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    criado_em = Column(DateTime(timezone=True), server_default=func.now())


class Produto(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    descricao = Column(String(500), nullable=True)
    categoria = Column(String(80), nullable=False)  # ex: Masculino, Feminino, Infantil
    preco_base = Column(Float, nullable=False)
    criado_em = Column(DateTime(timezone=True), server_default=func.now())

    # Um produto pode ter várias roupas (variações de tamanho/cor)
    roupas = relationship(
        "Roupa", back_populates="produto", cascade="all, delete-orphan"
    )


class Roupa(Base):
    __tablename__ = "roupas"

    id = Column(Integer, primary_key=True, index=True)
    tamanho = Column(String(10), nullable=False)   # P, M, G, GG, 38, 40...
    cor = Column(String(50), nullable=False)
    material = Column(String(80), nullable=True)
    estoque = Column(Integer, default=0, nullable=False)
    preco_final = Column(Float, nullable=False)

    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    produto = relationship("Produto", back_populates="roupas")
