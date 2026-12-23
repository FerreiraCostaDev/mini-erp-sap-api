def test_criar_material(client):
    resposta = client.post("/mm/materiais", json={"codigo": "MAT-001", "descricao": "Parafuso 10mm"})

    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["codigo"] == "MAT-001"
    assert dados["estoque"] == 0


def test_material_com_codigo_duplicado(client, material):
    resposta = client.post("/mm/materiais", json={"codigo": "MAT-001", "descricao": "Outro material"})

    assert resposta.status_code == 409


def test_buscar_material_inexistente(client):
    resposta = client.get("/mm/materiais/999")

    assert resposta.status_code == 404


def test_criar_fornecedor(client):
    resposta = client.post("/mm/fornecedores", json={"nome": "Aço Forte Ltda", "cnpj": "12345678000199"})

    assert resposta.status_code == 201
    assert resposta.json()["nome"] == "Aço Forte Ltda"


def test_fornecedor_com_cnpj_duplicado(client, fornecedor):
    resposta = client.post("/mm/fornecedores", json={"nome": "Outra empresa", "cnpj": "12345678000199"})

    assert resposta.status_code == 409


def test_criar_pedido_compra(client, pedido):
    assert pedido["status"] == "CRIADO"
    assert pedido["quantidade"] == 10


def test_pedido_com_fornecedor_inexistente(client, material):
    resposta = client.post(
        "/mm/pedidos-compra",
        json={"fornecedor_id": 999, "material_id": material["id"], "quantidade": 1, "preco_unitario": 1.0},
    )

    assert resposta.status_code == 404


def test_pedido_com_quantidade_zero(client, fornecedor, material):
    resposta = client.post(
        "/mm/pedidos-compra",
        json={
            "fornecedor_id": fornecedor["id"],
            "material_id": material["id"],
            "quantidade": 0,
            "preco_unitario": 5.0,
        },
    )

    assert resposta.status_code == 422


def test_receber_pedido_aumenta_estoque_e_gera_conta(client, pedido, material):
    resposta = client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "RECEBIDO"

    # estoque do material subiu
    material_atualizado = client.get(f"/mm/materiais/{material['id']}").json()
    assert material_atualizado["estoque"] == 10

    # conta a pagar foi criada no FI
    contas = client.get("/fi/contas-pagar").json()
    assert len(contas) == 1
    assert contas[0]["valor"] == 55.00
    assert contas[0]["status"] == "ABERTA"


def test_receber_pedido_duas_vezes(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")
    resposta = client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")

    assert resposta.status_code == 400


def test_cancelar_pedido(client, pedido):
    resposta = client.post(f"/mm/pedidos-compra/{pedido['id']}/cancelar")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "CANCELADO"


def test_cancelar_pedido_ja_recebido(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")
    resposta = client.post(f"/mm/pedidos-compra/{pedido['id']}/cancelar")

    assert resposta.status_code == 400


def test_receber_pedido_cancelado(client, pedido):
    client.post(f"/mm/pedidos-compra/{pedido['id']}/cancelar")
    resposta = client.post(f"/mm/pedidos-compra/{pedido['id']}/receber")

    assert resposta.status_code == 400
