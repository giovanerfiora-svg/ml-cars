"""Avalia vendas independentes antes de incorporá-las à base de treino."""

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

from mlcars.avaliacao import assinatura
from mlcars.dados import ATRIBUTOS, BASE, carregar_dados
from mlcars.modelo import estimar, treinar


def validar(treino: pd.DataFrame, teste: pd.DataFrame) -> dict:
    if not treino.merge(teste, on=ATRIBUTOS).empty:
        raise ValueError(
            "Há perfis em comum entre treino e teste. Separe os grupos antes de medir."
        )
    modelo = treinar(treino)
    cobertos = teste.copy()
    for campo, (minimo, maximo) in modelo["limites"].items():
        cobertos = cobertos[cobertos[campo].between(minimo, maximo)]
    relatorio = {
        "treino_sha256": assinatura(treino),
        "teste_sha256": assinatura(teste),
        "total": len(teste),
        "avaliados": len(cobertos),
        "fora_da_faixa": len(teste) - len(cobertos),
        "cobertura": round(len(cobertos) / len(teste), 4),
        "metricas": None,
    }
    if not cobertos.empty:
        previstos = [
            estimar(modelo, *linha)
            for linha in cobertos[ATRIBUTOS].itertuples(index=False, name=None)
        ]
        mediana = [treino.preco.median()] * len(cobertos)
        relatorio["metricas"] = {
            "mae": round(mean_absolute_error(cobertos.preco, previstos), 2),
            "rmse": round(root_mean_squared_error(cobertos.preco, previstos), 2),
            "mae_mediana": round(mean_absolute_error(cobertos.preco, mediana), 2),
        }
    return relatorio


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=BASE)
    parser.add_argument("--teste", type=Path, required=True)
    args = parser.parse_args()
    try:
        resultado = validar(carregar_dados(args.dados), carregar_dados(args.teste))
        print(json.dumps(resultado, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
