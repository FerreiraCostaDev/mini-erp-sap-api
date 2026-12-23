from datetime import date

from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


# ---------- MM (Gestão de Materiais) ----------

class Fornecedor(Base):
    __tablename__ = "fornecedores"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    cnpj = Column(String(18), unique=True, nullable=False)


class Material(Base):
    __tablename__ = "materiais"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), unique=True, nullable=False)
    descricao = Column(String(100), nullable=False)
    unidade = Column(String(10), default="UN")
    estoque = Column(Integer, default=0)


class PedidoCompra(Base):
    __tablename__ = "pedidos_compra"

    id = Column(Integer, primary_key=True, index=True)
    fornecedor_id = Column(Integer, ForeignKey("fornecedores.id"), nullable=False)
    material_id = Column(Integer, ForeignKey("materiais.id"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco_unitario = Column(Float, nullable=False)
    # Status possíveis: CRIADO, RECEBIDO, CANCELADO
    status = Column(String(20), default="CRIADO")
    data_criacao = Column(Date, default=date.today)

    fornecedor = relationship("Fornecedor")
    material = relationship("Material")


# ---------- FI (Financeiro) ----------

class ContaPagar(Base):
    __tablename__ = "contas_pagar"

    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos_compra.id"), unique=True, nullable=False)
    valor = Column(Float, nullable=False)
    vencimento = Column(Date, nullable=False)
    # Status possíveis: ABERTA, PAGA
    status = Column(String(20), default="ABERTA")
    data_pagamento = Column(Date, nullable=True)
