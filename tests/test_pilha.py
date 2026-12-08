"""T-PIL (T01): a pilha encadeada própria."""

import unittest

from urna_logica.estruturas.erros import ErroEstruturaVazia
from urna_logica.estruturas.pilha import Pilha


def pilha_com(*valores):
    pilha = Pilha()
    for valor in valores:
        pilha.empilhar(valor)
    return pilha


class TestPilha(unittest.TestCase):
    # C18: desempilhar e topo na pilha vazia lançam o erro e não estragam a pilha
    def test_c018(self):
        for operacao in ("desempilhar", "topo"):
            with self.subTest(operacao=operacao):
                pilha = Pilha()
                with self.assertRaises(ErroEstruturaVazia):
                    getattr(pilha, operacao)()
                self.assertIs(pilha.vazia(), True)
                self.assertEqual(pilha.tamanho(), 0)
                pilha.empilhar(1)
                self.assertEqual(pilha.topo(), 1)

    # C19: um elemento (o método topo não pode ser escondido por um atributo)
    def test_c019(self):
        pilha = pilha_com(7)
        self.assertEqual(pilha.topo(), 7)
        self.assertEqual(pilha.desempilhar(), 7)
        self.assertIs(pilha.vazia(), True)

    # C20: ordem LIFO e topo sem remover
    def test_c020(self):
        pilha = pilha_com(1, 2, 3, 4, 5)
        for _ in range(2):
            self.assertEqual(pilha.topo(), 5)
            self.assertEqual(pilha.tamanho(), 5)
        self.assertEqual([pilha.desempilhar() for _ in range(5)], [5, 4, 3, 2, 1])

    # C21: iterar do topo para a base e cópia independente
    def test_c021(self):
        pilha = pilha_com(1, 2, 3)
        self.assertEqual(list(pilha.iterar()), [3, 2, 1])
        self.assertEqual(pilha.tamanho(), 3)
        copia = pilha.copia()
        self.assertEqual(list(copia.iterar()), [3, 2, 1])
        copia.desempilhar()
        self.assertEqual(pilha.topo(), 3)
        self.assertEqual(pilha.tamanho(), 3)
        self.assertEqual(list(copia.iterar()), [2, 1])

    # C22: a estrutura não tem capacidade
    def test_c022(self):
        pilha = Pilha()
        for valor in range(1000):
            pilha.empilhar(valor)
        self.assertEqual(pilha.tamanho(), 1000)
        self.assertEqual(pilha.topo(), 999)


if __name__ == "__main__":
    unittest.main()
