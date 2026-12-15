import argparse
from pathlib import Path

from mlcars.dados import BASE
from mlcars.modelo import MODELO, carregar_modelo


def main():
    parser = argparse.ArgumentParser(description="Treina e exporta a regressão em JSON.")
    parser.add_argument("--dados", type=Path, default=BASE)
    parser.add_argument("--modelo", type=Path, default=MODELO)
    args = parser.parse_args()
    try:
        modelo = carregar_modelo(args.dados, args.modelo, renovar=True)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Modelo salvo em {args.modelo} com {modelo['avaliacao']['vendas']} vendas.")
    print(f"Pesos: {modelo['pesos']}")


if __name__ == "__main__":
    main()
