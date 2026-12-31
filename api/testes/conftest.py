import os
import tempfile

os.environ["DADOS"] = tempfile.mkdtemp()
os.environ["COOKIE_SEGURO"] = "nao"
os.environ["EXECUTOR_TOKEN"] = "x" * 32

import pytest
from app import executor, main
from app.banco import gravar
from fastapi.testclient import TestClient


@pytest.fixture
def cliente(monkeypatch):
    """API de verdade com um executor de mentira."""
    estado = {"codigos": [], "apagadas": []}

    async def criar(preparar, minutos):
        import time
        import uuid

        return {"id": uuid.uuid4().hex, "expira": int(time.time()) + minutos * 60}

    async def executar(sessao, roteiro):
        return estado["codigos"].pop(0) if estado["codigos"] else 0

    async def apagar(sessao):
        estado["apagadas"].append(sessao)

    async def renovar(sessao, expira):
        return expira

    async def situacao():
        return {"sessoes": 0, "maximo": 5}

    for f in (criar, executar, apagar, renovar, situacao):
        monkeypatch.setattr(executor, f.__name__, f)
    for limite in ("limite_ip", "limite_conta", "limite_cadastro", "limite_lab"):
        getattr(main, limite).marcas.clear()
    with TestClient(main.app, headers={"origin": "http://testserver"}) as c:
        gravar("DELETE FROM usuarios")
        c.estado = estado
        yield c


@pytest.fixture
def ana(cliente):
    r = cliente.post("/api/cadastro", json={"nome": "ana", "senha": "senha-bem-longa"})
    assert r.status_code == 201
    return cliente
