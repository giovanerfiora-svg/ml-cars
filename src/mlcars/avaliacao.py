"""Protocolo único para métricas, gráficos e comparação com a mediana."""

import hashlib

import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GroupKFold, cross_val_predict

from .dados import ATRIBUTOS, COLUNAS

PARTES = 5
SEMENTE = 42


def assinatura(dados: pd.DataFrame) -> str:
    csv = dados[COLUNAS].to_csv(index=False, lineterminator="\n")
    return hashlib.sha256(csv.encode()).hexdigest()


def particoes(dados: pd.DataFrame) -> list:
    grupos = dados.groupby(ATRIBUTOS).ngroup()
    if grupos.nunique() < PARTES:
        raise ValueError(f"São necessários pelo menos {PARTES} perfis distintos de veículos.")
    if dados.preco.nunique() < 2:
        raise ValueError("São necessários preços distintos para avaliar a regressão.")
    divisao = GroupKFold(n_splits=PARTES, shuffle=True, random_state=SEMENTE)
    return list(divisao.split(dados, groups=grupos))


def avaliar(dados: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    divisoes = particoes(dados)
    resultados = dados[["preco"]].copy()
    relatorio = {
        "sha256": assinatura(dados),
        "vendas": len(dados),
        "partes": PARTES,
        "semente": SEMENTE,
    }
    for nome, estimador in (
        ("regressao", LinearRegression()),
        ("mediana", DummyRegressor(strategy="median")),
    ):
        previsto = cross_val_predict(estimador, dados[ATRIBUTOS], dados.preco, cv=divisoes)
        resultados[nome] = previsto
        relatorio[nome] = {
            "mae": round(mean_absolute_error(dados.preco, previsto), 2),
            "rmse": round(root_mean_squared_error(dados.preco, previsto), 2),
            "r2": round(r2_score(dados.preco, previsto), 4),
            "mae_por_parte": [
                round(mean_absolute_error(dados.preco.iloc[teste], previsto[teste]), 2)
                for _, teste in divisoes
            ],
        }
    resultados["residuo"] = resultados.preco - resultados.regressao
    return relatorio, resultados
