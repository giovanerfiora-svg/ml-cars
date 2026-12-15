import pandas as pd
import pytest

from mlcars.dados import COLUNAS, carregar_dados
from mlcars.modelo import estimar, treinar
from validate import validar


def test_teste_independente_com_cobertura_parcial():
    base = carregar_dados()
    teste = pd.DataFrame([[2018, 54200, 1.6, 55000], [2019, 600000, 1.3, 8100]], columns=COLUNAS)
    relatorio = validar(base, teste)
    assert relatorio["total"] == 2
    assert relatorio["avaliados"] == relatorio["fora_da_faixa"] == 1
    assert relatorio["cobertura"] == 0.5
    esperado = abs(55000 - estimar(treinar(base), 2018, 54200, 1.6))
    assert relatorio["metricas"]["mae"] == pytest.approx(esperado)
    assert relatorio["metricas"]["mae_mediana"] == abs(55000 - base.preco.median())


def test_sem_cobertura_nao_reporta_erro_zero():
    teste = pd.DataFrame([[2019, 600000, 1.3, 8100]], columns=COLUNAS)
    relatorio = validar(carregar_dados(), teste)
    assert relatorio["cobertura"] == 0
    assert relatorio["metricas"] is None


def test_recusa_contaminacao_mesmo_com_preco_diferente():
    base = carregar_dados()
    with pytest.raises(ValueError, match="perfis em comum"):
        validar(base, base.iloc[:1].assign(preco=60000))
