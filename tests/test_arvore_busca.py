"""T05 (S8): as invariantes da AVL em muitas árvores e o contraste com a árvore sem balanceamento."""

import math
import unittest
from random import Random

from tests.apoio_docs import NOTAS, linhas_da_tarefa, secao_apresentacao
from urna_logica.estruturas.arvore_busca import ArvoreBusca
from urna_logica.estruturas.avl import AVL

SEMENTES = range(1, 51)
# Parte inteira de 1,4405·log₂(n+2) − 0,3277, o limite de altura da AVL, para cada n.
TETOS = {10: 4, 100: 9, 1000: 14}


def permutacao(n, semente):
    """Fisher–Yates só com Random(semente).random(): igual em qualquer versão (DEC-21)."""
    sorteio = Random(semente)
    itens = list(range(n))
    for i in range(n - 1, 0, -1):
        j = int(sorteio.random() * (i + 1))
        itens[i], itens[j] = itens[j], itens[i]
    return itens


def montar(chaves, arvore=None):
    arvore = AVL() if arvore is None else arvore
    for chave in chaves:
        arvore.inserir(chave)
    return arvore


class TestArvoreBusca(unittest.TestCase):
    def _acusa(self, arvore, invariante, chave):
        ok, mensagem = arvore.verificar_invariantes()
        self.assertIs(ok, False)
        self.assertIn(invariante, mensagem)
        self.assertRegex(mensagem, rf"\bchave {chave}\b")

    # C147: 150 árvores aleatórias mantêm A1, A2 e A3 e respeitam o limite de altura
    def test_c147(self):
        for n, teto in TETOS.items():
            self.assertEqual(teto, math.floor(1.4405 * math.log2(n + 2) - 0.3277))
            for semente in SEMENTES:
                with self.subTest(n=n, semente=semente):
                    arvore = montar(permutacao(n, semente))
                    ok, mensagem = arvore.verificar_invariantes()
                    self.assertIs(ok, True, mensagem)
                    self.assertEqual(arvore.em_ordem(), list(range(n)))
                    self.assertEqual(arvore.tamanho(), n)
                    self.assertLessEqual(arvore.altura(), teto)

    # C148: 10 000 chaves em ordem crescente dão altura 14
    def test_c148(self):
        arvore = montar(range(10000))
        self.assertEqual((arvore.altura(), arvore.tamanho()), (14, 10000))

    # C149: altura guardada errada é acusada como A2
    def test_c149(self):
        arvore = montar((10, 20, 30))
        arvore.raiz.altura = 5
        self._acusa(arvore, "A2", 20)

    # C150: chave fora da ordem, mesmo certa em relação ao pai, é acusada como A1
    def test_c150(self):
        arvore = montar((20, 10, 30))
        arvore.raiz.esq.dir = montar((25,)).raiz
        arvore.raiz.esq.altura, arvore.raiz.altura = 2, 3
        self._acusa(arvore, "A1", 25)

    # C151: uma cadeia com as alturas verdadeiras é acusada como A3
    def test_c151(self):
        arvore = montar((1,))
        dois, tres = montar((2,)).raiz, montar((3,)).raiz
        arvore.raiz.dir, dois.dir = dois, tres
        arvore.raiz.altura, dois.altura = 3, 2
        self._acusa(arvore, "A3", 1)

    # C152: a cada retrato entregue ao observador, a árvore real já está válida
    def test_c152(self):
        sequencias = [[10, 20, 30, 40, 50, 25]]
        sequencias += [permutacao(100, semente) for semente in range(1, 6)]
        for numero, chaves in enumerate(sequencias):
            with self.subTest(sequencia=numero):
                resultados = []

                def conferir(evento):
                    if evento["t"] == "arvore":
                        resultados.append(arvore.verificar_invariantes())

                arvore = AVL(ao_evento=conferir)
                montar(chaves, arvore)
                self.assertEqual(len(resultados), len(chaves))
                self.assertEqual([msg for ok, msg in resultados if ok is not True], [])

    # C153: sem balanceamento a mesma sequência dá altura 5, e em ordem crescente vira uma lista
    def test_c153(self):
        chaves = (10, 20, 30, 40, 50, 25)
        sem_balanceamento = ArvoreBusca()
        for chave in chaves:
            self.assertIs(sem_balanceamento.inserir(chave), True)
        self.assertEqual(sem_balanceamento.altura(), 5)
        self.assertEqual(montar(chaves).altura(), 3)
        self.assertIs(sem_balanceamento.inserir(25), False)
        self.assertEqual(sem_balanceamento.altura(), 5)
        lista = ArvoreBusca()
        for chave in range(1000):
            lista.inserir(chave)  # passaria do limite de recursão se a inserção fosse recursiva
        self.assertEqual(lista.altura(), 1000)
        self.assertEqual(montar(range(1000)).altura(), 10)

    # C154: a nota ganha o custo, o limite, as alturas observadas e o contraste; há linha de S8
    def test_c154(self):
        secao = secao_apresentacao((NOTAS / "T05.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("O(h)", "h ≤ 1,4405·log₂(n+2) − 0,3277", "altura 14", "ArvoreBusca"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        for n in TETOS:
            maior = max(montar(permutacao(n, semente)).altura() for semente in SEMENTES)
            with self.subTest(n=n):
                self.assertRegex(secao, rf"n = {n}\b[^\n;]*altura máxima {maior}\b")
        self.assertRegex(secao, r"0…999[^\n]*\b1000\b[^\n]*\b10\b")
        linhas = [linha for linha in linhas_da_tarefa("T05") if linha[2].startswith("T05 (S8):")]
        self.assertTrue(linhas, "docs/uso_iag.md sem a linha de T05 (S8)")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(linha[0].isdigit(), linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
