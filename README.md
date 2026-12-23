# Mini ERP SAP API

![Testes](https://github.com/FerreiraCostaDev/mini-erp-sap-api/actions/workflows/testes.yml/badge.svg)

API REST em **Python (FastAPI)** que simula, de forma simplificada, dois módulos do SAP: **MM (Gestão de Materiais)** e **FI (Financeiro)**.

É um projeto de estudo. Não usa o SAP real: a ideia é praticar a lógica de negócio de um ERP (compra, estoque, contas a pagar e conciliação) antes de aprender ABAP.

## Por que fiz este projeto

Tenho 3 anos de experiência com rotinas administrativas e contábeis (notas fiscais, contas a pagar e receber, conciliação) e quero levar essa vivência para o desenvolvimento SAP. Aqui eu junto isso com o que já sei de back-end, banco de dados relacional e testes.

## O que a API faz

| Módulo SAP | O que foi simulado |
|---|---|
| **MM** | Cadastro de fornecedores e materiais, pedido de compra, recebimento (entrada no estoque) e cancelamento |
| **FI** | Conta a pagar gerada automaticamente no recebimento, pagamento e conciliação |

### Fluxo de negócio

```
Pedido de compra (CRIADO)
        |
        |-- cancelar --> CANCELADO
        |
        |-- receber  --> RECEBIDO
                          |-- estoque do material aumenta
                          |-- conta a pagar é criada (ABERTA)
                                  |
                                  |-- pagar --> PAGA
```

A conciliação (`GET /fi/conciliacao`) confere se todo pedido recebido tem uma conta a pagar com o valor correto e mostra os totais pagos e em aberto.

## Tecnologias

- Python 3.12+
- FastAPI e Uvicorn
- SQLAlchemy (SQLite por padrão, PostgreSQL por configuração)
- Pydantic (validação dos dados)
- Pytest (testes automatizados)
- GitHub Actions (roda os testes a cada push)

## Como rodar

```bash
# 1. clonar
git clone https://github.com/FerreiraCostaDev/mini-erp-sap-api.git
cd mini-erp-sap-api

# 2. criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. instalar as dependências
pip install -r requirements.txt

# 4. subir a API
uvicorn app.main:app --reload
```

Abra **http://127.0.0.1:8000/docs** para ver e testar todos os endpoints.

### Usando PostgreSQL (opcional)

Por padrão a API cria um arquivo SQLite (`mini_erp.db`). Para usar PostgreSQL, defina a variável de ambiente antes de subir a API:

```bash
# Windows (Prompt de Comando)
set DATABASE_URL=postgresql://usuario:senha@localhost:5432/mini_erp
```

## Como rodar os testes

```bash
pytest -v
```

Os testes usam um banco SQLite separado (`test_mini_erp.db`) e cobrem os fluxos de MM e FI: cadastro, validações, recebimento, pagamento e conciliação com e sem divergência.

## Endpoints

### MM - Gestão de Materiais

| Método | Rota | Descrição |
|---|---|---|
| POST | `/mm/fornecedores` | Cadastra fornecedor |
| GET | `/mm/fornecedores` | Lista fornecedores |
| POST | `/mm/materiais` | Cadastra material |
| GET | `/mm/materiais` | Lista materiais |
| GET | `/mm/materiais/{id}` | Busca um material |
| POST | `/mm/pedidos-compra` | Cria pedido de compra |
| GET | `/mm/pedidos-compra` | Lista pedidos |
| POST | `/mm/pedidos-compra/{id}/receber` | Recebe o pedido (estoque + conta a pagar) |
| POST | `/mm/pedidos-compra/{id}/cancelar` | Cancela o pedido |

### FI - Financeiro

| Método | Rota | Descrição |
|---|---|---|
| GET | `/fi/contas-pagar` | Lista contas (filtro opcional `?status=ABERTA` ou `PAGA`) |
| POST | `/fi/contas-pagar/{id}/pagar` | Registra o pagamento |
| GET | `/fi/conciliacao` | Confere pedidos recebidos x contas geradas |

## Regras de negócio

1. Código do material e CNPJ do fornecedor não podem se repetir (erro 409).
2. Pedido de compra precisa de fornecedor e material existentes (erro 404).
3. Quantidade e preço do pedido precisam ser maiores que zero (erro 422).
4. Só é possível receber ou cancelar pedidos com status `CRIADO` (erro 400).
5. Ao receber, o estoque aumenta e a conta a pagar é criada com valor = quantidade x preço e vencimento em 30 dias (prazo configurável com `?dias_prazo=`).
6. Uma conta já paga não pode ser paga de novo (erro 400).

## Modelo de dados

```mermaid
erDiagram
    FORNECEDORES ||--o{ PEDIDOS_COMPRA : recebe
    MATERIAIS ||--o{ PEDIDOS_COMPRA : possui
    PEDIDOS_COMPRA ||--o| CONTAS_PAGAR : gera

    FORNECEDORES {
        int id PK
        string nome
        string cnpj
    }
    MATERIAIS {
        int id PK
        string codigo
        string descricao
        string unidade
        int estoque
    }
    PEDIDOS_COMPRA {
        int id PK
        int fornecedor_id FK
        int material_id FK
        int quantidade
        float preco_unitario
        string status
        date data_criacao
    }
    CONTAS_PAGAR {
        int id PK
        int pedido_id FK
        float valor
        date vencimento
        string status
        date data_pagamento
    }
```

## Estrutura do projeto

```
app/
  main.py          # cria a API e registra as rotas
  database.py      # conexão com o banco
  models.py        # tabelas (SQLAlchemy)
  schemas.py       # formato dos dados de entrada e saída (Pydantic)
  routers/
    mm.py          # rotas do módulo MM
    fi.py          # rotas do módulo FI
tests/
  conftest.py      # configuração e dados de apoio dos testes
  test_mm.py
  test_fi.py
```

## Decisões e limitações

- Usei `float` para valores em dinheiro para manter o código simples. Em um sistema real, o correto é `Decimal`.
- Cada pedido de compra tem um único material. Um ERP real teria itens de pedido.
- As tabelas são criadas automaticamente na inicialização. Num projeto maior eu usaria migrations (Alembic).
- Não há autenticação.

## Próximos passos

- [ ] Módulo SD (clientes e pedidos de venda com baixa de estoque)
- [ ] Docker e docker-compose com PostgreSQL
- [ ] Endpoint com IA generativa para gerar especificação técnica a partir de um pedido
- [ ] Migrations com Alembic

## Autor

José Ferreira da Costa Filho
[LinkedIn](https://linkedin.com/in/ferreiracostadev) | [GitHub](https://github.com/FerreiraCostaDev)
