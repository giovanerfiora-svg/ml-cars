import pytest

from app import criar_app
from mlcars.modelo import carregar_modelo, estimar


@pytest.fixture
def cliente(tmp_path):
    app = criar_app(destino=tmp_path / "regressao.json")
    app.testing = True
    return app.test_client()


def test_consulta_e_pagina(cliente, tmp_path):
    assert cliente.get("/").status_code == 200
    meta = cliente.get("/api/modelo").json
    resposta = cliente.post("/api/estimar", json={"ano": 2019, "km": 55000, "potencia": "1,6"})
    modelo = carregar_modelo(destino=tmp_path / "regressao.json")
    assert resposta.status_code == 200
    assert resposta.json["preco_estimado"] == estimar(modelo, 2019, 55000, 1.6)
    assert resposta.json["base"] == meta["avaliacao"]["sha256"]


@pytest.mark.parametrize(
    ("dados", "codigo"),
    [
        ([], 400),
        ({"ano": 2019}, 400),
        ({"ano": 2019, "km": 50000, "potencia": 1.6, "preco": 0}, 400),
        ({"ano": True, "km": 50000, "potencia": 1.6}, 422),
        ({"ano": 2019, "km": 50000, "potencia": 3}, 422),
    ],
)
def test_entradas_invalidas(cliente, dados, codigo):
    resposta = cliente.post("/api/estimar", json=dados)
    assert resposta.status_code == codigo
    assert resposta.json["erro"]


def test_protocolo(cliente):
    assert cliente.post("/api/estimar", data="texto").status_code == 415
    assert cliente.post("/api/estimar", json={"x": "a" * 5000}).status_code == 413
    assert cliente.get("/api/estimar").status_code == 405
