from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------- Fornecedor ----------

class FornecedorCriar(BaseModel):
    nome: str = Field(min_length=2)
    cnpj: str = Field(min_length=14)


class FornecedorSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    cnpj: str


# ---------- Material ----------

class MaterialCriar(BaseModel):
    codigo: str = Field(min_length=1)
    descricao: str = Field(min_length=2)
    unidade: str = "UN"


class MaterialSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo: str
    descricao: str
    unidade: str
    estoque: int


# ---------- Pedido de compra ----------

class PedidoCompraCriar(BaseModel):
    fornecedor_id: int
    material_id: int
    quantidade: int = Field(gt=0)  # tem que ser maior que zero
    preco_unitario: float = Field(gt=0)


class PedidoCompraSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fornecedor_id: int
    material_id: int
    quantidade: int
    preco_unitario: float
    status: str
    data_criacao: date


# ---------- Conta a pagar ----------

class ContaPagarSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pedido_id: int
    valor: float
    vencimento: date
    status: str
    data_pagamento: Optional[date] = None
