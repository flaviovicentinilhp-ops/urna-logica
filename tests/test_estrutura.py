"""Teste estrutural (T00): pacotes, regra de dependência (RNF-02) e só biblioteca padrão."""

import ast
import os
import re
import subprocess
import sys
import unittest

from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao

PACOTE = RAIZ / "urna_logica"
# Ordem da regra de dependência: cada módulo importa só da própria camada e das de baixo.
CAMADAS = ("estruturas", "algoritmos", "dominio", "relatorios", "interface", "__main__")
# Definida na rodada aninhada do critério 4, para a suíte não se chamar de novo.
SUITE_ANINHADA = "URNA_SUITE_ANINHADA"


def nomes_importados(texto, caminho):
    """Nomes absolutos importados por um módulo; `caminho` é relativo a urna_logica/."""
    pacote = ["urna_logica", *caminho.split("/")[:-1]]
    for no in ast.walk(ast.parse(texto)):
        if isinstance(no, ast.Import):
            for apelido in no.names:
                yield apelido.name
        elif isinstance(no, ast.ImportFrom):
            modulo = no.module
            if no.level:  # import relativo: sobe level - 1 pacotes
                base = pacote[: len(pacote) - no.level + 1]
                modulo = ".".join(base + ([no.module] if no.module else []))
            for apelido in no.names:
                yield f"{modulo}.{apelido.name}"


def nivel(partes):
    """Posição na ordem de camadas; 0 para a raiz do pacote e para dados/."""
    nome = partes[0].removesuffix(".py") if partes else ""
    return CAMADAS.index(nome) + 1 if nome in CAMADAS else 0


def violacoes_de_camada(texto, caminho):
    """Importações do projeto que sobem de camada."""
    origem = nivel(caminho.split("/"))
    return [
        f"{caminho} importa {nome}, de camada acima"
        for nome in nomes_importados(texto, caminho)
        if nome.split(".")[0] == "urna_logica" and nivel(nome.split(".")[1:]) > origem
    ]


def violacoes_de_biblioteca(texto, caminho):
    """Importações fora da biblioteca padrão e as que trocariam as estruturas do EP."""
    problemas = []
    for nome in nomes_importados(texto, caminho):
        topo = nome.split(".")[0]
        if topo != "urna_logica" and topo not in sys.stdlib_module_names:
            problemas.append(f"{caminho} importa {nome}, fora da biblioteca padrão")
        elif topo in ("heapq", "bisect") or nome in ("collections.deque", "collections.*"):
            problemas.append(f"{caminho} importa {nome}, proibido: a estrutura é do projeto")
    return problemas


def modulos_do_projeto():
    """(caminho relativo a urna_logica/, texto) de cada .py do pacote."""
    for arquivo in sorted(PACOTE.rglob("*.py")):
        yield arquivo.relative_to(PACOTE).as_posix(), arquivo.read_text(encoding="utf-8")


def rodar_programa(*argumentos):
    return subprocess.run(
        [sys.executable, "-m", "urna_logica", *argumentos],
        cwd=RAIZ, capture_output=True, text=True, timeout=60,
    )


class TestEstrutura(unittest.TestCase):
    # C1: os pacotes do design §2 e tests/ têm __init__.py
    def test_c001(self):
        pastas = [PACOTE, *(PACOTE / nome for nome in (
            "estruturas", "algoritmos", "dominio", "interface", "interface/web",
            "relatorios", "dados")), RAIZ / "tests"]
        for pasta in pastas:
            with self.subTest(pasta=pasta.relative_to(RAIZ).as_posix()):
                self.assertTrue((pasta / "__init__.py").is_file())

    # C2: nenhuma importação sobe de camada
    def test_c002(self):
        texto = "from urna_logica.dominio import mapa\n"
        with self.subTest(caso="estruturas importando dominio"):
            violacoes = violacoes_de_camada(texto, "estruturas/fila.py")
            self.assertEqual(len(violacoes), 1)
            self.assertIn("estruturas/fila.py", violacoes[0])
            self.assertIn("urna_logica.dominio", violacoes[0])
        with self.subTest(caso="interface importando dominio"):
            self.assertEqual(violacoes_de_camada(texto, "interface/cli.py"), [])
        casos = (
            ("from ..dominio import mapa\n", "estruturas/fila.py", 1),
            ("from . import fila\n", "estruturas/pilha.py", 0),
            ("from urna_logica.estruturas.fila import Fila\n", "algoritmos/busca.py", 0),
            ("from urna_logica import interface\n", "dominio/mapa.py", 1),
            ("import urna_logica.interface.cli\n", "relatorios/metricas.py", 1),
            ("from urna_logica.relatorios import metricas\n", "interface/cli.py", 0),
            ("from urna_logica.interface import cli\n", "__main__.py", 0),
        )
        for texto, caminho, esperado in casos:
            with self.subTest(texto=texto.strip(), caminho=caminho):
                self.assertEqual(len(violacoes_de_camada(texto, caminho)), esperado)
        modulos = list(modulos_do_projeto())
        self.assertTrue(modulos, "nenhum módulo em urna_logica/")
        for caminho, texto in modulos:
            with self.subTest(modulo=caminho):
                self.assertEqual(violacoes_de_camada(texto, caminho), [])

    # C3: só biblioteca padrão e urna_logica, sem deque, heapq e bisect
    def test_c003(self):
        casos = (
            ("import numpy\n", 1),
            ("from collections import deque\n", 1),
            ("import json\n", 0),
            ("import heapq\n", 1),
            ("from bisect import insort\n", 1),
            ("from urna_logica.estruturas.fila import Fila\n", 0),
        )
        for texto, esperado in casos:
            with self.subTest(texto=texto.strip()):
                self.assertEqual(len(violacoes_de_biblioteca(texto, "dominio/mapa.py")), esperado)
        modulos = list(modulos_do_projeto())
        self.assertTrue(modulos, "nenhum módulo em urna_logica/")
        for caminho, texto in modulos:
            with self.subTest(modulo=caminho):
                self.assertEqual(violacoes_de_biblioteca(texto, caminho), [])

    # C4: a suíte inteira sai com 0, "OK" e ao menos 1 teste rodado
    def test_c004(self):
        if os.environ.get(SUITE_ANINHADA):
            self.skipTest("rodada aninhada: o critério 4 não se chama de novo")
        resultado = subprocess.run(
            [sys.executable, "-m", "unittest"], cwd=RAIZ, capture_output=True, text=True,
            env={**os.environ, SUITE_ANINHADA: "1"}, timeout=600,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertRegex(resultado.stderr, r"(?m)^OK\b")
        rodados = re.search(r"(?m)^Ran (\d+) tests? in ", resultado.stderr)
        self.assertIsNotNone(rodados, resultado.stderr)
        self.assertGreaterEqual(int(rodados.group(1)), 1)

    # C5: --ajuda imprime o uso e sai com 0
    def test_c005(self):
        resultado = rodar_programa("--ajuda")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = resultado.stdout.splitlines()
        self.assertTrue(
            any(linha.startswith("uso: python3 -m urna_logica") for linha in linhas), linhas)

    # C6: argumento desconhecido vai para o stderr e o programa sai com 2
    def test_c006(self):
        resultado = rodar_programa("xyz")
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("comando desconhecido: xyz", resultado.stderr)

    # C7: nota de T00 e linha de T00 no registro de IAG
    def test_c007(self):
        secao = secao_apresentacao((NOTAS / "T00.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("regra de dependência", "estruturas", "algoritmos", "dominio",
                        "interface", "biblioteca padrão", "tests/test_estrutura.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao.lower())
        linhas = linhas_da_tarefa("T00")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T00")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(linha[0].isdigit(), linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
