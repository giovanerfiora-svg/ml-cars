import subprocess
import sys

import pandas as pd

from mlcars.dados import RAIZ


def executar(pasta, *parametros):
    return subprocess.run(
        [sys.executable, str(RAIZ / "src" / "predict.py"), "--modelo", "modelo.json", *parametros],
        cwd=pasta,
        capture_output=True,
        check=False,
    )


def test_terminal_e_lote_fora_do_repositorio(tmp_path):
    individual = executar(tmp_path, "--ano", "2019", "--km", "55000", "--potencia", "1,6")
    assert individual.returncode == 0, individual.stderr
    entrada = RAIZ / "examples" / "veiculos.csv"
    parametros = ("--entrada", str(entrada), "--saida", "resultado.csv")
    lote = executar(tmp_path, *parametros)
    assert lote.returncode == 0, lote.stderr
    resultado = tmp_path / "resultado.csv"
    tabela = pd.read_csv(resultado)
    assert len(tabela) == len(pd.read_csv(entrada))
    assert tabela.preco_estimado.gt(0).all()
    anterior = resultado.read_bytes()
    assert executar(tmp_path, *parametros).returncode == 2
    assert resultado.read_bytes() == anterior
