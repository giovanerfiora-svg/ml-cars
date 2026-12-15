import json
from shutil import copyfile

import pytest
from sklearn.linear_model import LinearRegression

from add_data import registrar
from mlcars.dados import ATRIBUTOS, BASE, carregar_dados
from mlcars.modelo import carregar_modelo, estimar, treinar
from predict import prever_lote


@pytest.fixture
def arquivos(tmp_path):
    return copyfile(BASE, tmp_path / "base.csv"), tmp_path / "modelo.json"


def test_json_reproduz_sklearn_e_recupera_cache(arquivos):
    base, destino = arquivos
    dados = carregar_dados(base)
    modelo = carregar_modelo(base, destino)
    original = LinearRegression().fit(dados[ATRIBUTOS], dados.preco)
    previsto = original.predict(dados[ATRIBUTOS])
    for linha, esperado in zip(dados[ATRIBUTOS].itertuples(index=False), previsto, strict=True):
        assert estimar(modelo, *linha) == pytest.approx(esperado, abs=0.0051)
    assert carregar_modelo(base, destino) == modelo
    pacote = json.loads(destino.read_text())
    pacote["modelo"]["intercepto"] = 999999
    destino.write_text(json.dumps(pacote))
    assert carregar_modelo(base, destino) == modelo
    destino.write_text("{")
    assert carregar_modelo(base, destino) == modelo


def test_invalida_cache_apos_mudanca_no_csv(arquivos):
    base, destino = arquivos
    anterior = carregar_modelo(base, destino)
    dados = carregar_dados(base)
    dados.loc[0, "preco"] += 1000
    dados.to_csv(base, index=False)
    assert carregar_modelo(base, destino) != anterior


def test_venda_duplicada_nao_altera_arquivos(arquivos):
    base, destino = arquivos
    registrar(base, destino, 2018, 50000, "1,4", 46000)
    antes = base.read_bytes(), destino.read_bytes()
    with pytest.raises(ValueError, match="duplicada"):
        registrar(base, destino, 2018, 50000, "1,4", 46000)
    assert antes == (base.read_bytes(), destino.read_bytes())
    assert carregar_modelo(base, destino)["avaliacao"]["vendas"] == len(carregar_dados()) + 1


def test_lote_nao_grava_resultado_parcial(tmp_path):
    entrada, saida = tmp_path / "entrada.csv", tmp_path / "saida.csv"
    modelo = treinar(carregar_dados())
    entrada.write_text("ano,km,potencia\n2019,40000,1.6\n2018,990000,1.0\n")
    with pytest.raises(ValueError, match="Linha 3"):
        prever_lote(modelo, entrada, saida)
    assert not saida.exists()
    entrada.write_text("ano,km,potencia\n2019,40000,1.6\n")
    prever_lote(modelo, entrada, saida)
    assert str(estimar(modelo, 2019, 40000, 1.6)) in saida.read_text()


@pytest.mark.parametrize("entrada", [(1900, 50000, 1.6), (2020, 0, 1.0), (2020, 40000, 5)])
def test_recusa_extrapolacao(entrada):
    with pytest.raises(ValueError, match="fora da amostra"):
        estimar(treinar(carregar_dados()), *entrada)
