import pandas as pd
import pytest

from mlcars.avaliacao import avaliar, particoes
from mlcars.dados import ATRIBUTOS, carregar_dados


def test_mesmo_perfil_sempre_na_mesma_parte():
    dados = carregar_dados()
    dados = pd.concat([dados, dados.iloc[:1].assign(preco=10000)], ignore_index=True)
    grupos = dados.groupby(ATRIBUTOS).ngroup()
    indices = []
    for treino, teste in particoes(dados):
        assert set(grupos.iloc[treino]).isdisjoint(grupos.iloc[teste])
        indices.extend(teste)
    assert sorted(indices) == list(range(len(dados)))


def test_mediana_usa_apenas_treino_e_resultados_sao_reproduziveis():
    dados = carregar_dados()
    resumo, tabela = avaliar(dados)
    assert resumo == avaliar(dados)[0]
    assert resumo["regressao"]["mae"] == round(tabela.residuo.abs().mean(), 2)
    for treino, teste in particoes(dados):
        assert (tabela.mediana.iloc[teste] == dados.preco.iloc[treino].median()).all()


def test_rejeita_base_sem_variacao():
    dados = carregar_dados()
    with pytest.raises(ValueError, match="perfis"):
        avaliar(dados.iloc[:4])
    with pytest.raises(ValueError, match="preços"):
        avaliar(dados.assign(preco=123))
