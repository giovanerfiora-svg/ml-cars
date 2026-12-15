"""Diagnóstico reproduzível em ambiente sem tela."""

import argparse
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from mlcars.avaliacao import avaliar
from mlcars.dados import BASE, RAIZ, carregar_dados


def gerar_graficos_analise(base: Path, destino: Path):
    resumo, tabela = avaliar(carregar_dados(base))
    fig = Figure(figsize=(11, 4.7), layout="constrained")
    esquerda, direita = fig.subplots(1, 2)
    fig.suptitle(
        f"Previsões fora do treino  ·  {len(tabela)} vendas em {resumo['partes']} partes",
        fontsize=16,
        fontweight="bold",
        color="#16314b",
    )
    for eixo in (esquerda, direita):
        eixo.spines[["top", "right", "left"]].set_visible(False)
        eixo.grid(axis="y", color="#dbe4ea")
        eixo.set_axisbelow(True)
        eixo.tick_params(length=0, pad=7)
    real, previsto = tabela.preco / 1000, tabela.regressao / 1000
    limites = [min(real.min(), previsto.min()), max(real.max(), previsto.max())]
    esquerda.plot(limites, limites, "--", color="#667684", label="Previsão exata")
    esquerda.scatter(real, previsto, s=60, color="#1266ad", edgecolors="white")
    esquerda.set(xlabel="Preço observado (mil R$)", ylabel="Estimativa (mil R$)")
    esquerda.legend(frameon=False)
    direita.hist(tabela.residuo / 1000, bins=10, color="#087d72", edgecolor="white")
    direita.axvline(0, color="#16314b", linestyle="--")
    direita.yaxis.set_major_locator(MaxNLocator(integer=True))
    direita.set(xlabel="Preço observado menos estimativa (mil R$)", ylabel="Vendas")
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=160)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=BASE)
    parser.add_argument("--saida", type=Path, default=RAIZ / "assets" / "grafico_residuos.png")
    args = parser.parse_args()
    try:
        if args.dados.resolve() == args.saida.resolve():
            parser.error("Use outro arquivo para o gráfico.")
        gerar_graficos_analise(args.dados, args.saida)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
