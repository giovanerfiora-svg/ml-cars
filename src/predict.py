import argparse
from pathlib import Path

from mlcars.dados import BASE, carregar_dados
from mlcars.modelo import MODELO, carregar_modelo, escrita_atomica, estimar


def reais(valor: float) -> str:
    return "R$ " + f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))


def prever_lote(modelo: dict, entrada: Path, saida: Path):
    dados = carregar_dados(entrada, com_preco=False)
    valores = []
    for linha, item in enumerate(dados.itertuples(index=False), start=2):
        try:
            valores.append(estimar(modelo, *item))
        except ValueError as exc:
            raise ValueError(f"Linha {linha}: {exc}") from exc
    dados["preco_estimado"] = valores
    with escrita_atomica(saida) as arquivo:
        dados.to_csv(arquivo, index=False)


def main():
    parser = argparse.ArgumentParser(
        description="Estime preços em reais, individualmente ou em lote."
    )
    parser.add_argument("--dados", type=Path, default=BASE)
    parser.add_argument("--modelo", type=Path, default=MODELO)
    parser.add_argument("--ano")
    parser.add_argument("--km")
    parser.add_argument("--potencia", help="Cilindrada em litros, por exemplo 1,6.")
    parser.add_argument("--entrada", type=Path, help="CSV com ano,km,potencia.")
    parser.add_argument("--saida", type=Path, help="Novo CSV com preços estimados.")
    args = parser.parse_args()
    parametros = [args.ano, args.km, args.potencia]
    informados = sum(valor is not None for valor in parametros)
    if args.entrada or args.saida:
        if informados or not (args.entrada and args.saida):
            parser.error("Para lotes use --entrada e --saida sem dados individuais.")
        if args.saida.exists() or args.saida.resolve() == args.modelo.resolve():
            parser.error("Use um novo caminho de saída.")
        if args.entrada.resolve() == args.modelo.resolve():
            parser.error("Use caminhos diferentes para a entrada e o modelo.")
    elif informados == 0:
        parametros = [input("Ano: "), input("Quilometragem: "), input("Cilindrada (L): ")]
    elif informados != 3:
        parser.error("Informe --ano, --km e --potencia juntos.")
    try:
        modelo = carregar_modelo(args.dados, args.modelo)
        if args.entrada:
            prever_lote(modelo, args.entrada, args.saida)
            print(f"Estimativas salvas em {args.saida}")
        else:
            print(f"Estimativa experimental: {reais(estimar(modelo, *parametros))}")
        print(f"Erro absoluto médio na validação: {reais(modelo['avaliacao']['regressao']['mae'])}")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
