import argparse
import json
from pathlib import Path

from mlcars.avaliacao import avaliar
from mlcars.dados import BASE, carregar_dados


def main():
    parser = argparse.ArgumentParser(description="Validação cruzada por perfil de veículo.")
    parser.add_argument("--dados", type=Path, default=BASE)
    parser.add_argument("--json", type=Path, help="Destino do relatório de métricas.")
    args = parser.parse_args()
    try:
        relatorio, _ = avaliar(carregar_dados(args.dados))
        if args.json:
            if args.json.resolve() == args.dados.resolve():
                parser.error("Use outro arquivo para o relatório.")
            args.json.write_text(json.dumps(relatorio, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(relatorio, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
