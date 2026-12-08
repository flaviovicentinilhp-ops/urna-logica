"""T01, o que vale para as três estruturas: erros, comparação com um modelo e documentação."""

import ast
import re
import subprocess
import sys
import unittest
from random import Random

from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao
from urna_logica.estruturas.erros import ErroEstruturaVazia, ErroNoInvalido
from urna_logica.estruturas.fila import Fila
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha

SEMENTES = range(1, 21)
PASSOS = 200
# Cada estrutura recebe suas operações; as repetições equilibram entradas e saídas, para a
# estrutura voltar muitas vezes a ficar vazia.
OPERACOES_FILA = ["enfileirar", "enfileirar", "devolver_frente",
                  "desenfileirar", "desenfileirar", "desenfileirar", "frente"]
OPERACOES_PILHA = ["empilhar", "empilhar", "desempilhar", "desempilhar", "topo"]
OPERACOES_LISTA = ["inserir_inicio", "inserir_fim", "inserir_apos",
                   "remover_inicio", "remover_fim", "remover_no"]


def sortear(sorteio, itens):
    return itens[int(sorteio.random() * len(itens))]


def usos_proibidos(texto, caminho):
    """Uso de `.deque` como atributo e importação de `queue`."""
    problemas = []
    for no in ast.walk(ast.parse(texto)):
        if isinstance(no, ast.Attribute) and no.attr == "deque":
            problemas.append(f"{caminho}:{no.lineno} usa .deque")
            continue
        if isinstance(no, ast.Import):
            nomes = [apelido.name for apelido in no.names]
        elif isinstance(no, ast.ImportFrom) and not no.level:
            nomes = [no.module]
        else:
            continue
        problemas += [f"{caminho}:{no.lineno} importa {nome}"
                      for nome in nomes if nome.split(".")[0] == "queue"]
    return problemas


class TestEstruturas(unittest.TestCase):
    # C31: erros próprios, independentes e documentados
    def test_c031(self):
        erros = {
            ErroEstruturaVazia: ("desenfileirar", "frente", "desempilhar", "topo",
                                 "remover_inicio", "remover_fim"),
            ErroNoInvalido: ("remover_no", "inserir_apos"),
        }
        for erro, operacoes in erros.items():
            with self.subTest(erro=erro.__name__):
                self.assertTrue(issubclass(erro, Exception))
                outros = [IndexError, KeyError, ValueError, *(e for e in erros if e is not erro)]
                for outro in outros:
                    self.assertFalse(issubclass(erro, outro), outro.__name__)
                for operacao in operacoes:
                    self.assertRegex(erro.__doc__ or "", rf"\b{operacao}\b")

    # C32: as três estruturas se comportam como um modelo feito com list
    def test_c032(self):
        casos = (
            ("fila", self.comparar_fila, ("desenfileirar", "frente")),
            ("pilha", self.comparar_pilha, ("desempilhar", "topo")),
            ("lista", self.comparar_lista, ("remover_inicio", "remover_fim")),
        )
        for nome, comparar, saidas in casos:
            vistas = set()  # (operação, estava vazia): os dois lados têm de acontecer
            for semente in SEMENTES:
                with self.subTest(estrutura=nome, semente=semente):
                    comparar(Random(semente), vistas)
            for operacao in saidas:
                self.assertIn((operacao, True), vistas)
                self.assertIn((operacao, False), vistas)

    def comparar_saida(self, estrutura, operacao, vazia, esperado):
        """A remoção ou consulta lança o erro se, e só se, o modelo está vazio."""
        if vazia:
            with self.assertRaises(ErroEstruturaVazia):
                getattr(estrutura, operacao)()
        else:
            self.assertEqual(getattr(estrutura, operacao)(), esperado())

    def comparar_fila(self, sorteio, vistas):
        fila, modelo = Fila(), []
        for novo in range(PASSOS):
            operacao = sortear(sorteio, OPERACOES_FILA)
            vazia = not modelo
            vistas.add((operacao, vazia))
            if operacao == "enfileirar":
                modelo.append(novo)
                self.assertIsNone(fila.enfileirar(novo))
            elif operacao == "devolver_frente":
                modelo.insert(0, novo)
                self.assertIsNone(fila.devolver_frente(novo))
            elif operacao == "desenfileirar":
                self.comparar_saida(fila, operacao, vazia, lambda: modelo.pop(0))
            else:
                self.comparar_saida(fila, operacao, vazia, lambda: modelo[0])
            self.assertEqual(list(fila.iterar()), modelo)
            self.assertEqual(fila.tamanho(), len(modelo))

    def comparar_pilha(self, sorteio, vistas):
        pilha, modelo = Pilha(), []  # o topo é o fim da lista do modelo
        for novo in range(PASSOS):
            operacao = sortear(sorteio, OPERACOES_PILHA)
            vazia = not modelo
            vistas.add((operacao, vazia))
            if operacao == "empilhar":
                modelo.append(novo)
                self.assertIsNone(pilha.empilhar(novo))
            elif operacao == "desempilhar":
                self.comparar_saida(pilha, operacao, vazia, modelo.pop)
            else:
                self.comparar_saida(pilha, operacao, vazia, lambda: modelo[-1])
            self.assertEqual(list(pilha.iterar()), modelo[::-1])
            self.assertEqual(pilha.tamanho(), len(modelo))

    def comparar_lista(self, sorteio, vistas):
        lista, modelo = ListaDupla(), []
        for novo in range(PASSOS):
            # inserir_apos e remover_no precisam de um valor que já esteja na lista
            opcoes = [op for op in OPERACOES_LISTA
                      if modelo or op not in ("inserir_apos", "remover_no")]
            operacao = sortear(sorteio, opcoes)
            vazia = not modelo
            vistas.add((operacao, vazia))
            if operacao == "inserir_inicio":
                modelo.insert(0, novo)
                self.assertEqual(lista.inserir_inicio(novo).valor, novo)
            elif operacao == "inserir_fim":
                modelo.append(novo)
                self.assertEqual(lista.inserir_fim(novo).valor, novo)
            elif operacao == "inserir_apos":
                alvo = sortear(sorteio, modelo)
                modelo.insert(modelo.index(alvo) + 1, novo)
                self.assertEqual(lista.inserir_apos(lista.buscar(alvo), novo).valor, novo)
            elif operacao == "remover_inicio":
                self.comparar_saida(lista, operacao, vazia, lambda: modelo.pop(0))
            elif operacao == "remover_fim":
                self.comparar_saida(lista, operacao, vazia, modelo.pop)
            else:
                alvo = sortear(sorteio, modelo)
                modelo.remove(alvo)
                self.assertEqual(lista.remover_no(lista.buscar(alvo)), alvo)
            self.assertEqual(list(lista.iterar()), modelo)
            self.assertEqual(list(lista.iterar_reverso()), modelo[::-1])
            self.assertEqual(lista.tamanho(), len(modelo))

    # C33: nada de deque como atributo nem de queue em estruturas/ e algoritmos/
    def test_c033(self):
        casos = (
            ("import collections\ncollections.deque()\n", 1),
            ("import queue\n", 1),
            ("from queue import Queue\n", 1),
            ("import collections\ncollections.Counter()\n", 0),
        )
        for texto, esperado in casos:
            with self.subTest(texto=texto):
                self.assertEqual(len(usos_proibidos(texto, "algoritmos/busca.py")), esperado)
        pacote = RAIZ / "urna_logica"
        arquivos = [*pacote.glob("estruturas/**/*.py"), *pacote.glob("algoritmos/**/*.py")]
        nomes = {arquivo.name for arquivo in arquivos}
        self.assertTrue({"fila.py", "pilha.py", "lista_dupla.py"} <= nomes, nomes)
        for arquivo in arquivos:
            caminho = arquivo.relative_to(pacote).as_posix()
            with self.subTest(modulo=caminho):
                self.assertEqual(usos_proibidos(arquivo.read_text(encoding="utf-8"), caminho), [])

    # C34: cada estrutura tem os próprios testes, listados como ok
    def test_c034(self):
        modulos = ["tests.test_fila", "tests.test_pilha", "tests.test_lista_dupla"]
        # Nas fatias de T05, a estrutura que já existe também precisa do módulo de testes.
        pacote = RAIZ / "urna_logica"
        if (pacote / "estruturas" / "avl.py").exists():
            modulos.append("tests.test_avl")
        if (pacote / "estruturas" / "arvore_busca.py").exists():
            modulos.append("tests.test_arvore_busca")
        visitados = pacote / "algoritmos" / "visitados.py"
        if visitados.exists() and "class VisitadosAVL" in visitados.read_text(encoding="utf-8"):
            modulos.append("tests.test_visitados")
        resultado = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", *modulos],
            cwd=RAIZ, capture_output=True, text=True, timeout=300,
        )
        for modulo in modulos:
            with self.subTest(modulo=modulo):
                self.assertRegex(
                    resultado.stderr, rf"(?m)\({re.escape(modulo)}\.\w+\.test_\w+\) \.\.\. ok$")

    # C35: nota de T01 (por que a lista é dupla, custos, onde está) e linha no registro
    def test_c035(self):
        secao = secao_apresentacao((NOTAS / "T01.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("dupla", "simples", "predecessor", "sentinela", "vazia", "o(1)", "o(n)"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao.lower())
        operacoes = {
            "Fila": ("enfileirar", "desenfileirar", "frente", "devolver_frente", "vazia",
                     "tamanho", "iterar", "copia"),
            "Pilha": ("empilhar", "desempilhar", "topo", "vazia", "tamanho", "iterar", "copia"),
            "ListaDupla": ("inserir_inicio", "inserir_fim", "inserir_apos", "remover_inicio",
                           "remover_fim", "remover_no", "buscar", "primeiro", "ultimo",
                           "iterar", "iterar_reverso", "tamanho", "copia"),
        }
        for estrutura, nomes in operacoes.items():
            for operacao in nomes:
                with self.subTest(estrutura=estrutura, custo_de=operacao):
                    self.assertRegex(secao, rf"(?m)^.*`{operacao}`.*O\(")
        for arquivo in ("fila.py", "pilha.py", "lista_dupla.py"):
            with self.subTest(arquivo=arquivo):
                self.assertIn(f"urna_logica/estruturas/{arquivo}", secao)
        linhas = linhas_da_tarefa("T01")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T01")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(linha[0].isdigit(), linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
