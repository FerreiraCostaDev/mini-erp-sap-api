from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

# Módulo MM: fornecedores, materiais e pedidos de compra
router = APIRouter(prefix="/mm", tags=["MM - Gestão de Materiais"])


# ---------- Fornecedores ----------

@router.post("/fornecedores", response_model=schemas.FornecedorSaida, status_code=201)
def criar_fornecedor(dados: schemas.FornecedorCriar, db: Session = Depends(get_db)):
    existente = db.query(models.Fornecedor).filter(models.Fornecedor.cnpj == dados.cnpj).first()
    if existente:
        raise HTTPException(status_code=409, detail="Já existe fornecedor com esse CNPJ")

    fornecedor = models.Fornecedor(nome=dados.nome, cnpj=dados.cnpj)
    db.add(fornecedor)
    db.commit()
    db.refresh(fornecedor)
    return fornecedor


@router.get("/fornecedores", response_model=list[schemas.FornecedorSaida])
def listar_fornecedores(db: Session = Depends(get_db)):
    return db.query(models.Fornecedor).all()


# ---------- Materiais ----------

@router.post("/materiais", response_model=schemas.MaterialSaida, status_code=201)
def criar_material(dados: schemas.MaterialCriar, db: Session = Depends(get_db)):
    existente = db.query(models.Material).filter(models.Material.codigo == dados.codigo).first()
    if existente:
        raise HTTPException(status_code=409, detail="Já existe material com esse código")

    material = models.Material(
        codigo=dados.codigo,
        descricao=dados.descricao,
        unidade=dados.unidade,
        estoque=0,
    )
    db.add(material)
    db.commit()
    db.refresh(material)
    return material


@router.get("/materiais", response_model=list[schemas.MaterialSaida])
def listar_materiais(db: Session = Depends(get_db)):
    return db.query(models.Material).all()


@router.get("/materiais/{material_id}", response_model=schemas.MaterialSaida)
def buscar_material(material_id: int, db: Session = Depends(get_db)):
    material = db.query(models.Material).filter(models.Material.id == material_id).first()
    if material is None:
        raise HTTPException(status_code=404, detail="Material não encontrado")
    return material


# ---------- Pedidos de compra ----------

@router.post("/pedidos-compra", response_model=schemas.PedidoCompraSaida, status_code=201)
def criar_pedido_compra(dados: schemas.PedidoCompraCriar, db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(models.Fornecedor.id == dados.fornecedor_id).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado")

    material = db.query(models.Material).filter(models.Material.id == dados.material_id).first()
    if material is None:
        raise HTTPException(status_code=404, detail="Material não encontrado")

    pedido = models.PedidoCompra(
        fornecedor_id=dados.fornecedor_id,
        material_id=dados.material_id,
        quantidade=dados.quantidade,
        preco_unitario=dados.preco_unitario,
        status="CRIADO",
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


@router.get("/pedidos-compra", response_model=list[schemas.PedidoCompraSaida])
def listar_pedidos_compra(db: Session = Depends(get_db)):
    return db.query(models.PedidoCompra).all()


@router.post("/pedidos-compra/{pedido_id}/receber", response_model=schemas.PedidoCompraSaida)
def receber_pedido(pedido_id: int, dias_prazo: int = 30, db: Session = Depends(get_db)):
    """Recebe a mercadoria: aumenta o estoque e gera a conta a pagar no FI."""
    pedido = db.query(models.PedidoCompra).filter(models.PedidoCompra.id == pedido_id).first()
    if pedido is None:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    if pedido.status != "CRIADO":
        raise HTTPException(status_code=400, detail="Só é possível receber pedidos com status CRIADO")

    # 1) entrada no estoque
    pedido.material.estoque = pedido.material.estoque + pedido.quantidade

    # 2) atualiza o status do pedido
    pedido.status = "RECEBIDO"

    # 3) gera a conta a pagar (integração MM -> FI)
    valor_total = round(pedido.quantidade * pedido.preco_unitario, 2)
    conta = models.ContaPagar(
        pedido_id=pedido.id,
        valor=valor_total,
        vencimento=date.today() + timedelta(days=dias_prazo),
        status="ABERTA",
    )
    db.add(conta)

    db.commit()
    db.refresh(pedido)
    return pedido


@router.post("/pedidos-compra/{pedido_id}/cancelar", response_model=schemas.PedidoCompraSaida)
def cancelar_pedido(pedido_id: int, db: Session = Depends(get_db)):
    pedido = db.query(models.PedidoCompra).filter(models.PedidoCompra.id == pedido_id).first()
    if pedido is None:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    if pedido.status != "CRIADO":
        raise HTTPException(status_code=400, detail="Só é possível cancelar pedidos com status CRIADO")

    pedido.status = "CANCELADO"
    db.commit()
    db.refresh(pedido)
    return pedido
