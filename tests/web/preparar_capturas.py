"""Grava os progressos das capturas (critério 229), jogando as fases pela API.

    python3 tests/web/preparar_capturas.py <pasta>

Em <pasta>/progresso/ ficam selos-123.json, selos-1234.json e cinco-selos.json. Nada é escrito à
mão: cada selo é ganho jogando, e a rota de S2 vem da busca da própria API.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from urna_logica.interface.web.api import Api  # noqa: E402

CUSTODIA = ("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR", "RETIRAR", "ACEITAR")
ROTA_DE_S3 = "CECJIJKLGDF"
# Parte A: a resposta da chave e, nos dois primeiros pares, o estado que entra em F
PARES = (("diferente", 2), ("diferente", 2), ("diferente", None), ("mesma", None),
         ("mesma", None), ("diferente", None))
ROTACOES = ("ll", "rr", "lr", "rl")
ARQUIVOS = ("selos-123", "selos-1234", "cinco-selos")


def pedir(api, caminho, corpo=None):
    """Um POST à API, como o navegador faria; falha alto se a resposta não for 200 e aceita."""
    status, resposta = api.tratar("POST", caminho, {} if corpo is None else corpo)
    if status != 200 or not resposta["ok"]:
        raise RuntimeError(f"{caminho} {corpo}: {status} {resposta}")
    return resposta


def jogar(api, fase, tipo, **campos):
    return pedir(api, f"/api/fase/{fase}/acao", {"acao": {"tipo": tipo, **campos}})


def selo_1(api):
    pedir(api, "/api/fase/1/iniciar")
    jogar(api, 1, "ESCOLHER_CRITERIO", campos=["zona", "secao", "timestamp"])
    jogar(api, 1, "ESCOLHER_ALGORITMO", algoritmo="merge")
    jogar(api, 1, "ORDENAR")
    jogar(api, 1, "VALIDAR")


def selo_2(api):
    pedir(api, "/api/fase/2/iniciar")
    for tipo in CUSTODIA:
        jogar(api, 2, tipo)


def selo_3(api):
    busca = pedir(api, "/api/resolver", {"cenario": "s2", "algoritmo": "bfs"})
    pedir(api, "/api/fase/3/iniciar", {"cenario": "s2"})
    for destino in busca["rota"][1:]:
        jogar(api, 3, "MOVER", destino=destino)


def selo_4(api):
    pedir(api, "/api/fase/4/iniciar")
    for numero, (chave, estado) in enumerate(PARES):
        if numero:
            jogar(api, 4, "PROXIMO_PAR")
        jogar(api, 4, "RESPONDER_CHAVE", resposta=chave)
        if estado is not None:
            jogar(api, 4, "RESPONDER_F", estado=estado)
    jogar(api, 4, "ESCOLHER_PARTE", parte="B")
    for caso in ROTACOES:
        for _ in range(3):
            jogar(api, 4, "INSERIR_PROXIMA")
        jogar(api, 4, "IDENTIFICAR_ROTACAO", caso=caso.upper())


def auditar(api, ate_o_fim=True):
    """A Fase 5 pelo roteiro de T-INT-03; devolve a última resposta."""
    pedir(api, "/api/fase/5/iniciar")
    jogar(api, 5, "SELECIONAR", lote="Verídia-Centro")
    resposta = jogar(api, 5, "ORDENAR", algoritmo="merge",
                     criterio=["zona", "secao", "timestamp"])
    for tipo in CUSTODIA:
        resposta = jogar(api, 5, tipo)
    for destino in ROTA_DE_S3 if ate_o_fim else "":
        resposta = jogar(api, 5, "MOVER", destino=destino)
    return resposta


def preparar(pasta):
    """Joga numa Api nova, com a pasta de trabalho em `pasta`, e salva os três progressos."""
    anterior = os.getcwd()
    Path(pasta).mkdir(parents=True, exist_ok=True)
    os.chdir(pasta)
    try:
        api = Api()
        selo_1(api)
        selo_2(api)
        selo_3(api)
        pedir(api, "/api/progresso/salvar", {"nome": ARQUIVOS[0]})
        selo_4(api)
        pedir(api, "/api/progresso/salvar", {"nome": ARQUIVOS[1]})
        auditar(api)
        pedir(api, "/api/progresso/salvar", {"nome": ARQUIVOS[2]})
    finally:
        os.chdir(anterior)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("uso: python3 tests/web/preparar_capturas.py <pasta>")
    preparar(sys.argv[1])
    print(f"progressos gravados em {sys.argv[1]}/progresso/")
