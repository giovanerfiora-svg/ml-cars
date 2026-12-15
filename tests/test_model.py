import pytest

from mlcars.dados import COLUNAS, carregar_dados, veiculo, venda


def test_base_independe_do_diretorio_atual(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dados = carregar_dados()
    assert list(dados) == COLUNAS
    assert (dados.preco > 0).all()


def test_entrada_brasileira():
    assert venda(2019, 0, "1,6", "51000,50") == {
        "ano": 2019,
        "km": 0,
        "potencia": 1.6,
        "preco": 51000.5,
    }


@pytest.mark.parametrize("valor", [None, True, "", "nan", "-inf", [], "1.000,00", -1])
def test_quilometragem_invalida(valor):
    with pytest.raises(ValueError):
        veiculo(2020, valor, 1.6)


@pytest.mark.parametrize(
    "linha",
    [
        "2020.1,20000,1.0,20000",
        "2020,20000,0,25000",
        "2020,20000,160,25000",
        "2020,20000,1.6,0",
        "2020,20000,1.6,",
        "2020,20000,1.6,25000,extra",
        "2020,20000,1.6,25000\n2020,20000,1.6,25000",
    ],
)
def test_rejeita_registros_invalidos(tmp_path, linha):
    arquivo = tmp_path / "vendas.csv"
    arquivo.write_text("ano,km,potencia,preco\n" + linha, encoding="utf-8")
    with pytest.raises(ValueError, match="Linha"):
        carregar_dados(arquivo)


@pytest.mark.parametrize("texto", ["", "ano,km,preco,potencia", "ano,km,potencia,preco\n"])
def test_arquivo_sem_dados_validos(tmp_path, texto):
    arquivo = tmp_path / "vendas.csv"
    arquivo.write_text(texto, encoding="utf-8")
    with pytest.raises(ValueError):
        carregar_dados(arquivo)
