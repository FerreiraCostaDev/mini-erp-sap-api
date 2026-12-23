from fastapi import FastAPI

from app import models  # noqa: F401  (precisa importar para o SQLAlchemy conhecer as tabelas)
from app.database import Base, engine
from app.routers import fi, mm

# Cria as tabelas no banco se ainda não existirem
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mini ERP SAP API",
    description="Projeto de estudo que simula os módulos MM (Materiais) e FI (Financeiro) do SAP.",
    version="0.1.0",
)

app.include_router(mm.router)
app.include_router(fi.router)


@app.get("/")
def inicio():
    return {"mensagem": "Mini ERP SAP API no ar. Veja a documentação em /docs"}


@app.get("/saude")
def saude():
    return {"status": "ok"}
