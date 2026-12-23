from app import models
from app.database import SessionLocal


def test_listar_contas_vazio(client):
    resposta = client.get("/fi/contas-pagar")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_pagar_conta(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")
    conta = client.get("/fi/contas-pagar").json()[0]

    resposta = client.post(f"/fi/contas-pagar/{conta['id']}/pagar")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "PAGA"
    assert resposta.json()["data_pagamento"] is not None


def test_pagar_conta_duas_vezes(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")
    conta = client.get("/fi/contas-pagar").json()[0]

    client.post(f"/fi/contas-pagar/{conta['id']}/pagar")
    resposta = client.post(f"/fi/contas-pagar/{conta['id']}/pagar")

    assert resposta.status_code == 400


def test_pagar_conta_inexistente(client):
    resposta = client.post("/fi/contas-pagar/999/pagar")

    assert resposta.status_code == 404


def test_filtrar_contas_por_status(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")

    abertas = client.get("/fi/contas-pagar?status=ABERTA").json()
    pagas = client.get("/fi/contas-pagar?status=PAGA").json()

    assert len(abertas) == 1
    assert len(pagas) == 0


def test_conciliacao_sem_divergencia(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")

    resposta = client.get("/fi/conciliacao").json()

    assert resposta["conciliado"] is True
    assert resposta["total_pedidos_recebidos"] == 55.00
    assert resposta["total_contas_geradas"] == 55.00
    assert resposta["total_em_aberto"] == 55.00
    assert resposta["total_pago"] == 0


def test_conciliacao_depois_do_pagamento(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")
    conta = client.get("/fi/contas-pagar").json()[0]
    client.post(f"/fi/contas-pagar/{conta['id']}/pagar")

    resposta = client.get("/fi/conciliacao").json()

    assert resposta["total_pago"] == 55.00
    assert resposta["total_em_aberto"] == 0


def test_conciliacao_com_divergencia(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")

    # Simula um erro: apaga a conta a pagar direto no banco
    db = SessionLocal()
    db.query(models.ContaPagar).delete()
    db.commit()
    db.close()

    resposta = client.get("/fi/conciliacao").json()

    assert resposta["conciliado"] is False
    assert len(resposta["divergencias"]) == 1
    assert resposta["divergencias"][0]["pedido_id"] == pedido["id"]
