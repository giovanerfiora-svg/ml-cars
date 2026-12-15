"""Contrato compartilhado pelo CSV, terminal e API."""

import csv
import math
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
BASE = RAIZ / "data" / "cars.csv"
ATRIBUTOS = ["ano", "km", "potencia"]
COLUNAS = [*ATRIBUTOS, "preco"]


def numero(valor: object, nome: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (str, int, float)):
        raise ValueError(f"Informe um número para {nome}.")
    try:
        resultado = float(valor.replace(",", ".") if isinstance(valor, str) else valor)
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"Informe um número para {nome}, sem separador de milhar.") from exc
    if not math.isfinite(resultado):
        raise ValueError(f"O campo {nome} deve ser finito.")
    return resultado


def veiculo(ano: object, km: object, potencia: object) -> dict:
    ano = numero(ano, "ano")
    km = numero(km, "km")
    litros = numero(potencia, "cilindrada")
    limite = date.today().year + 1
    if not ano.is_integer() or not 1886 <= ano <= limite:
        raise ValueError(f"Use um ano inteiro entre 1886 e {limite}.")
    if not 0 <= km <= 10_000_000:
        raise ValueError("A quilometragem deve ficar entre 0 e 10000000 km.")
    if not 0 < litros <= 20:
        raise ValueError("Informe a cilindrada em litros, maior que 0 e até 20.")
    return {"ano": int(ano), "km": km, "potencia": litros}


def venda(ano: object, km: object, potencia: object, preco: object) -> dict:
    registro = veiculo(ano, km, potencia)
    valor = numero(preco, "preço")
    if not 0 < valor <= 1_000_000_000:
        raise ValueError("Informe um preço positivo de até R$ 1 bilhão.")
    return {**registro, "preco": valor}


def carregar_dados(caminho_csv: Path | str = BASE, *, com_preco: bool = True) -> pd.DataFrame:
    colunas = COLUNAS if com_preco else ATRIBUTOS
    registros = []
    vistos = set()
    with Path(caminho_csv).open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo, strict=True)
        try:
            if next(leitor, None) != colunas:
                raise ValueError(f"Cabeçalho esperado: {','.join(colunas)}")
            for linha in leitor:
                if len(linha) != len(colunas):
                    raise ValueError(f"Esperadas {len(colunas)} colunas.")
                item = venda(*linha) if com_preco else veiculo(*linha)
                chave = tuple(item.values())
                if com_preco and chave in vistos:
                    raise ValueError("Venda duplicada.")
                vistos.add(chave)
                registros.append(item)
        except (ValueError, csv.Error) as exc:
            raise ValueError(f"Linha {leitor.line_num}: {exc}") from exc
    if not registros:
        raise ValueError("O arquivo não contém veículos.")
    return pd.DataFrame(registros, columns=colunas)
