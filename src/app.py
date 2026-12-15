"""Interface local de consulta. Usa um único snapshot por execução."""

import argparse
from pathlib import Path

from flask import Flask, render_template, request

from mlcars.dados import ATRIBUTOS, BASE
from mlcars.modelo import MODELO, carregar_modelo, estimar


def criar_app(base: Path = BASE, destino: Path = MODELO) -> Flask:
    app = Flask(__name__)
    app.config.update(MAX_CONTENT_LENGTH=4096, TRUSTED_HOSTS=["localhost", "127.0.0.1"])
    modelo = carregar_modelo(base, destino)
    resumo = modelo["avaliacao"]

    @app.get("/")
    def inicio():
        return render_template("index.html", limites=modelo["limites"], resumo=resumo)

    @app.get("/api/modelo")
    def metadados():
        return {"limites": modelo["limites"], "avaliacao": resumo, "versao": modelo["versao"]}

    @app.post("/api/estimar")
    def consultar():
        if not request.is_json:
            return {"erro": "Envie os dados como application/json."}, 415
        dados = request.get_json(silent=True)
        if not isinstance(dados, dict) or set(dados) != set(ATRIBUTOS):
            return {"erro": "Envie apenas ano, km e potencia."}, 400
        try:
            preco = estimar(modelo, **dados)
        except ValueError as exc:
            return {"erro": str(exc)}, 422
        return {
            "preco_estimado": preco,
            "moeda": "BRL",
            "mae": resumo["regressao"]["mae"],
            "base": resumo["sha256"],
        }

    @app.errorhandler(413)
    def corpo_grande(_):
        return {"erro": "Envie até 4096 bytes."}, 413

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=BASE)
    parser.add_argument("--modelo", type=Path, default=MODELO)
    parser.add_argument("--porta", type=int, default=8000)
    args = parser.parse_args()
    try:
        criar_app(args.dados, args.modelo).run(host="127.0.0.1", port=args.porta)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
