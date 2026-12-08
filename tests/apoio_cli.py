"""Processos filhos dos testes: o jogo ou um trecho de Python, numa pasta temporária."""

import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager, nullcontext

from tests.apoio_docs import RAIZ


def rodar(*argumentos, entrada="", pasta=None):
    """O jogo num processo filho; `pasta` é a de trabalho (sem ela, uma temporária)."""
    ambiente = {**os.environ, "PYTHONPATH": str(RAIZ), "PYTHONIOENCODING": "utf-8"}
    with nullcontext(pasta) if pasta else tempfile.TemporaryDirectory() as onde:
        return subprocess.run(
            [sys.executable, "-m", "urna_logica", *argumentos], cwd=onde, env=ambiente,
            input=entrada, capture_output=True, text=True, encoding="utf-8", timeout=60)


def rodar_python(codigo, pasta=None, **variaveis):
    """Roda um trecho de Python num processo filho, com o projeto no caminho de importação."""
    ambiente = {**os.environ, "PYTHONPATH": str(RAIZ), "PYTHONIOENCODING": "utf-8", **variaveis}
    with nullcontext(pasta) if pasta else tempfile.TemporaryDirectory() as onde:
        return subprocess.run(
            [sys.executable, "-B", "-c", codigo], cwd=onde, env=ambiente,
            capture_output=True, text=True, encoding="utf-8", timeout=120)


@contextmanager
def pasta_de_trabalho():
    """Uma pasta temporária que vira a atual durante o bloco (o progresso é relativo a ela)."""
    anterior = os.getcwd()
    with tempfile.TemporaryDirectory() as pasta:
        os.chdir(pasta)
        try:
            yield pasta
        finally:
            os.chdir(anterior)
