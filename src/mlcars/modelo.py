"""Treino e inferência com parâmetros lineares portáteis em JSON."""

import hashlib
import json
import math
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd
from sklearn.linear_model import LinearRegression

from .avaliacao import assinatura, avaliar
from .dados import ATRIBUTOS, BASE, RAIZ, carregar_dados, veiculo

MODELO = RAIZ / "models" / "regressao.json"
VERSAO = 1
NOMES = {"ano": "Ano", "km": "Quilometragem", "potencia": "Cilindrada em litros"}


@contextmanager
def escrita_atomica(destino: Path):
    """Publica só depois de fechar o arquivo, inclusive no Windows."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destino.parent, suffix=".tmp", delete=False) as arquivo:
        temporario = Path(arquivo.name)
    try:
        yield temporario
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)


def treinar(dados: pd.DataFrame) -> dict:
    relatorio, _ = avaliar(dados)
    modelo = LinearRegression().fit(dados[ATRIBUTOS], dados.preco)
    if modelo.rank_ != len(ATRIBUTOS):
        raise ValueError("Amostra sem variação independente nos três atributos.")
    return {
        "versao": VERSAO,
        "avaliacao": relatorio,
        "limites": {
            nome: [float(dados[nome].min()), float(dados[nome].max())] for nome in ATRIBUTOS
        },
        "intercepto": float(modelo.intercept_),
        "pesos": dict(zip(ATRIBUTOS, modelo.coef_.tolist(), strict=True)),
    }


def checksum(modelo: dict) -> str:
    conteudo = json.dumps(modelo, sort_keys=True, allow_nan=False)
    return hashlib.sha256(conteudo.encode()).hexdigest()


def salvar(modelo: dict, destino: Path):
    pacote = {"modelo": modelo, "sha256": checksum(modelo)}
    with escrita_atomica(destino) as arquivo:
        arquivo.write_text(json.dumps(pacote, indent=2) + "\n", encoding="utf-8")


def carregar_modelo(base: Path = BASE, destino: Path = MODELO, *, renovar=False) -> dict:
    if base.resolve() == destino.resolve():
        raise ValueError("O modelo e a base precisam de caminhos diferentes.")
    dados = carregar_dados(base)
    if not renovar:
        try:
            pacote = json.loads(destino.read_text(encoding="utf-8"))
            modelo = pacote["modelo"]
            if (
                pacote["sha256"] == checksum(modelo)
                and modelo["versao"] == VERSAO
                and modelo["avaliacao"]["sha256"] == assinatura(dados)
            ):
                return modelo
        except (FileNotFoundError, ValueError, KeyError, TypeError):
            pass  # Cache ausente ou corrompido. A fonte de verdade é a base validada.
    modelo = treinar(dados)
    salvar(modelo, destino)
    return modelo


def estimar(modelo: dict, ano: object, km: object, potencia: object) -> float:
    entrada = veiculo(ano, km, potencia)
    for nome, valor in entrada.items():
        minimo, maximo = modelo["limites"][nome]
        if not minimo <= valor <= maximo:
            raise ValueError(f"{NOMES[nome]} fora da amostra. Use de {minimo:g} a {maximo:g}.")
    valor = modelo["intercepto"] + sum(entrada[nome] * modelo["pesos"][nome] for nome in ATRIBUTOS)
    if not math.isfinite(valor) or valor < 0.01:
        raise ValueError("A regressão não gerou um preço válido para esse perfil.")
    return round(valor, 2)
