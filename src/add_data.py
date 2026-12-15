import argparse
from pathlib import Path

from mlcars.dados import BASE, carregar_dados, venda
from mlcars.modelo import MODELO, escrita_atomica, salvar, treinar


def registrar(base: Path, destino: Path, ano, km, potencia, preco):
    if base.resolve() == destino.resolve():
        raise ValueError("Escolha caminhos diferentes para a base e o modelo.")
    nova = venda(ano, km, potencia, preco)
    dados = carregar_dados(base)
    dados.loc[len(dados)] = nova
    with escrita_atomica(base) as arquivo:
        dados.to_csv(arquivo, index=False)
        modelo = treinar(carregar_dados(arquivo))
    # Se o cache falhar, a assinatura da base força novo treino na próxima consulta.
    try:
        salvar(modelo, destino)
    except OSError as exc:
        raise OSError("Venda salva. Falha ao atualizar o modelo, execute train.py.") from exc


def main():
    parser = argparse.ArgumentParser(description="Adiciona uma venda e retreina a regressão.")
    parser.add_argument("--dados", type=Path, default=BASE)
    parser.add_argument("--modelo", type=Path, default=MODELO)
    args = parser.parse_args()
    print(f"Arquivo que receberá a venda: {args.dados}")
    try:
        registrar(
            args.dados,
            args.modelo,
            input("Ano: "),
            input("Quilometragem: "),
            input("Cilindrada (L): "),
            input("Preço de venda (R$): "),
        )
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print("Venda salva e modelo atualizado.")


if __name__ == "__main__":
    main()
