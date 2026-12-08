"""Medições de Bubble, Merge e Quick por tamanho e tipo de entrada (REQ-F1-07, design §5.6).

Cada medição ordena uma cópia nova da entrada e cronometra só a chamada de ordenação (gerar,
embaralhar e copiar ficam fora); o tempo é a mediana de várias repetições. O arquivo
docs/relatorio/benchmark.json só é gravado no fim, e de uma vez (porta P36, AD-016).
"""

import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

from urna_logica.algoritmos.embaralhamento import embaralhar
from urna_logica.algoritmos.ordenacao import (ALGORITMOS, Contadores, comparador,
                                              comparar_valores, merge_sort, ordenar)
from urna_logica.dominio.registro import CHAVE_TOTAL, gerar_registros

TAMANHOS = (100, 1000, 2000, 5000)
REPETICOES = 5
SAIDA = "docs/relatorio/benchmark.json"  # a partir da pasta de onde o comando roda
SEMENTE = 3
LIMITE_DO_BUBBLE = 2000  # acima disso, cada execução leva segundos: o Bubble roda uma vez só


def entradas(n):
    """As quatro entradas de n registros, como (nome, vetor, critério).

    "aleatoria" usa a chave total (sem empates), "ordenada" é ela já em ordem, "inversa" é a
    ordenada de trás para frente e "poucos_valores" ordena a aleatória só pela zona (3 valores).
    """
    aleatoria = embaralhar(gerar_registros(n, SEMENTE), SEMENTE)
    ordenada = list(aleatoria)
    merge_sort(ordenada, comparador(CHAVE_TOTAL))
    return (("aleatoria", aleatoria, CHAVE_TOTAL),
            ("ordenada", ordenada, CHAVE_TOTAL),
            ("inversa", ordenada[::-1], CHAVE_TOTAL),
            ("poucos_valores", aleatoria, ("zona",)))


def medir(vetor, criterio, algoritmo, repeticoes):
    """(mediana em ms, contadores de uma execução), com uma cópia nova a cada repetição.

    A mesma entrada dá sempre as mesmas contagens; só o tempo varia.
    """
    tempos = []
    for _ in range(repeticoes):
        copia = list(vetor)
        contadores = Contadores()
        inicio = time.perf_counter()
        ordenar(copia, criterio, algoritmo, contadores)
        tempos.append((time.perf_counter() - inicio) * 1000)
    return mediana(tempos), contadores


def mediana(valores):
    """Valor do meio, depois de ordenar com o Merge Sort; com quantidade par, a média dos dois."""
    em_ordem = list(valores)
    merge_sort(em_ordem, comparar_valores)
    meio = len(em_ordem) // 2
    if len(em_ordem) % 2 == 1:
        return em_ordem[meio]
    return (em_ordem[meio - 1] + em_ordem[meio]) / 2


def executar(tamanhos=TAMANHOS, repeticoes=REPETICOES):
    """O ambiente e uma linha por tamanho, entrada e algoritmo, da mais rápida à mais lenta."""
    linhas = []
    for n in tamanhos:
        for nome, vetor, criterio in entradas(n):
            for algoritmo in ALGORITMOS:
                r = 1 if algoritmo == "bubble" and n > LIMITE_DO_BUBBLE else repeticoes
                tempo_ms, contadores = medir(vetor, criterio, algoritmo, r)
                linhas.append({"algoritmo": algoritmo, "n": n, "entrada": nome, "repeticoes": r,
                               "tempo_ms": tempo_ms, "comparacoes": contadores.comparacoes,
                               "movimentacoes": contadores.movimentacoes})
    # O Merge é estável: empates de tempo ficam na ordem em que foram medidos (REQ-F5-11).
    merge_sort(linhas, lambda a, b: comparar_valores(a["tempo_ms"], b["tempo_ms"]))
    return {"ambiente": ambiente(), "linhas": linhas}


def ambiente():
    """Processador, sistema e versão do Python em que se mediu (REQ-MET-01)."""
    return {"cpu": _processador(), "so": platform.platform(),
            "python": platform.python_version()}


def _processador():
    """Nome do processador; no macOS, `platform.processor()` sozinho só diz "arm" ou "i386"."""
    if sys.platform == "darwin":
        try:
            nome = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"],
                                  capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            nome = ""
        if nome:
            return nome
    return platform.processor() or platform.machine() or "desconhecido"


def tabela_markdown(resultado):
    """O ambiente e as linhas, prontos para colar no relatório."""
    maquina = resultado["ambiente"]
    texto = [
        f"Ambiente: CPU {maquina['cpu']} · SO {maquina['so']} · Python {maquina['python']}",
        "",
        "| algoritmo | n | entrada | repetições | tempo (ms) | comparações | movimentações |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    texto += [f"| {linha['algoritmo']} | {linha['n']} | {linha['entrada']} | "
              f"{linha['repeticoes']} | {linha['tempo_ms']:.3f} | {linha['comparacoes']} | "
              f"{linha['movimentacoes']} |" for linha in resultado["linhas"]]
    return "\n".join(texto)


def gravar(caminho, resultado):
    """Grava o JSON por inteiro num arquivo ao lado e só então troca: nunca fica pela metade."""
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    provisorio = destino.with_name(destino.name + ".tmp")
    try:
        provisorio.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
        os.replace(provisorio, destino)
    finally:
        provisorio.unlink(missing_ok=True)  # só sobra se a troca não aconteceu
