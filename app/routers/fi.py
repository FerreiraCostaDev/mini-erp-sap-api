from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

# Módulo FI: contas a pagar e conciliação
router = APIRouter(prefix="/fi", tags=["FI - Financeiro"])


@router.get("/contas-pagar", response_model=list[schemas.ContaPagarSaida])
def listar_contas_pagar(status: str = None, db: Session = Depends(get_db)):
    """Lista as contas a pagar. Pode filtrar por status (ABERTA ou PAGA)."""
    consulta = db.query(models.ContaPagar)
    if status:
        consulta = consulta.filter(models.ContaPagar.status == status.upper())
    return consulta.all()


@router.post("/contas-pagar/{conta_id}/pagar", response_model=schemas.ContaPagarSaida)
def pagar_conta(conta_id: int, db: Session = Depends(get_db)):
    conta = db.query(models.ContaPagar).filter(models.ContaPagar.id == conta_id).first()
    if conta is None:
        raise HTTPException(status_code=404, detail="Conta a pagar não encontrada")

    if conta.status == "PAGA":
        raise HTTPException(status_code=400, detail="Essa conta já foi paga")

    conta.status = "PAGA"
    conta.data_pagamento = date.today()
    db.commit()
    db.refresh(conta)
    return conta


@router.get("/conciliacao")
def conciliacao(db: Session = Depends(get_db)):
    """Confere se cada pedido RECEBIDO tem uma conta a pagar com o valor certo."""
    pedidos = db.query(models.PedidoCompra).filter(models.PedidoCompra.status == "RECEBIDO").all()

    total_pedidos = 0
    total_contas = 0
    divergencias = []

    for pedido in pedidos:
        valor_pedido = round(pedido.quantidade * pedido.preco_unitario, 2)
        total_pedidos = total_pedidos + valor_pedido

        conta = db.query(models.ContaPagar).filter(models.ContaPagar.pedido_id == pedido.id).first()

        if conta is None:
            divergencias.append({
                "pedido_id": pedido.id,
                "problema": "Pedido recebido sem conta a pagar",
                "valor_pedido": valor_pedido,
            })
        else:
            total_contas = total_contas + conta.valor
            if conta.valor != valor_pedido:
                divergencias.append({
                    "pedido_id": pedido.id,
                    "problema": "Valor da conta diferente do valor do pedido",
                    "valor_pedido": valor_pedido,
                    "valor_conta": conta.valor,
                })

    contas = db.query(models.ContaPagar).all()
    total_pago = 0
    total_aberto = 0
    for conta in contas:
        if conta.status == "PAGA":
            total_pago = total_pago + conta.valor
        else:
            total_aberto = total_aberto + conta.valor

    return {
        "total_pedidos_recebidos": round(total_pedidos, 2),
        "total_contas_geradas": round(total_contas, 2),
        "total_pago": round(total_pago, 2),
        "total_em_aberto": round(total_aberto, 2),
        "conciliado": len(divergencias) == 0,
        "divergencias": divergencias,
    }
