import os

# Os testes usam um banco SQLite separado, para não mexer no banco de desenvolvimento.
# Essa linha precisa vir ANTES de importar o app.
os.environ["DATABASE_URL"] = "sqlite:///./test_mini_erp.db"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def banco_limpo():
    """Antes de cada teste, apaga e recria as tabelas."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def fornecedor(client):
    resposta = client.post("/mm/fornecedores", json={"nome": "Aço Forte Ltda", "cnpj": "12345678000199"})
    return resposta.json()


@pytest.fixture
def material(client):
    resposta = client.post("/mm/materiais", json={"codigo": "MAT-001", "descricao": "Parafuso 10mm"})
    return resposta.json()


@pytest.fixture
def pedido(client, fornecedor, material):
    """Um pedido de compra de 10 unidades a R$ 5,50 cada (total R$ 55,00)."""
    resposta = client.post(
        "/mm/pedidos-compra",
        json={
            "fornecedor_id": fornecedor["id"],
            "material_id": material["id"],
            "quantidade": 10,
            "preco_unitario": 5.50,
        },
    )
    return resposta.json()
