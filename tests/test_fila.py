"""T-FIL (T01): a fila encadeada própria."""

import unittest

from urna_logica.estruturas.erros import ErroEstruturaVazia
from urna_logica.estruturas.fila import Fila


def fila_com(*valores):
    fila = Fila()
    for valor in valores:
        fila.enfileirar(valor)
    return fila


class TestFila(unittest.TestCase):
    def conferir_invariante(self, fila, n):
        """inicio None <=> fim None <=> n = 0; n nós de inicio até fim; fim.proximo None."""
        self.assertEqual(fila.inicio is None, n == 0)
        self.assertEqual(fila.fim is None, n == 0)
        nos, ultimo, no = 0, None, fila.inicio
        while no is not None and nos <= n:  # o limite evita laço sem fim num encadeamento errado
            nos, ultimo, no = nos + 1, no, no.proximo
        self.assertEqual(nos, n)
        self.assertIs(ultimo, fila.fim)
        if n:
            self.assertIsNone(fila.fim.proximo)

    # C8: fila nova está vazia
    def test_c008(self):
        fila = Fila()
        self.assertIs(fila.vazia(), True)
        self.assertEqual(fila.tamanho(), 0)

    # C9: desenfileirar e frente na fila vazia lançam o erro e não estragam a fila
    def test_c009(self):
        for operacao in ("desenfileirar", "frente"):
            with self.subTest(operacao=operacao):
                fila = Fila()
                with self.assertRaises(ErroEstruturaVazia):
                    getattr(fila, operacao)()
                self.assertIs(fila.vazia(), True)
                self.assertEqual(fila.tamanho(), 0)
                self.assertIsNone(fila.inicio)
                self.assertIsNone(fila.fim)
                fila.enfileirar(1)
                self.assertEqual(fila.frente(), 1)

    # C10: um elemento
    def test_c010(self):
        fila = fila_com(1)
        self.assertEqual(fila.frente(), 1)
        self.assertEqual(fila.tamanho(), 1)
        self.assertEqual(fila.desenfileirar(), 1)
        self.assertIs(fila.vazia(), True)

    # C11: ordem FIFO e tamanho
    def test_c011(self):
        fila = Fila()
        for valor in (1, 2, 3, 4, 5):
            fila.enfileirar(valor)
            self.assertEqual(fila.tamanho(), valor)
        saidas, tamanhos = [], []
        for _ in range(5):
            saidas.append(fila.desenfileirar())
            tamanhos.append(fila.tamanho())
        self.assertEqual(saidas, [1, 2, 3, 4, 5])
        self.assertEqual(tamanhos, [4, 3, 2, 1, 0])

    # C12: intercalar e reusar a fila depois de esvaziar
    def test_c012(self):
        fila = Fila()
        fila.enfileirar(1)
        fila.enfileirar(2)
        self.assertEqual(fila.desenfileirar(), 1)
        fila.enfileirar(3)
        self.assertEqual(fila.desenfileirar(), 2)
        self.assertEqual(fila.desenfileirar(), 3)
        self.assertIs(fila.vazia(), True)
        self.assertIsNone(fila.inicio)
        self.assertIsNone(fila.fim)
        fila.enfileirar(4)
        self.assertEqual(fila.frente(), 4)
        self.assertEqual(fila.tamanho(), 1)

    # C13: a cópia é independente
    def test_c013(self):
        original = fila_com(1, 2, 3)
        copia = original.copia()
        copia.desenfileirar()
        copia.enfileirar(9)
        self.assertEqual(list(original.iterar()), [1, 2, 3])
        self.assertEqual(original.tamanho(), 3)
        self.assertEqual(list(copia.iterar()), [2, 3, 9])
        original.enfileirar(7)
        self.assertEqual(list(copia.iterar()), [2, 3, 9])

    # C14: devolver_frente põe na frente
    def test_c014(self):
        fila = fila_com(2, 3)
        fila.devolver_frente(1)
        self.assertEqual([fila.desenfileirar() for _ in range(3)], [1, 2, 3])

    # C15: devolver_frente em fila vazia acerta início e fim
    def test_c015(self):
        fila = Fila()
        fila.devolver_frente(9)
        self.assertEqual(fila.frente(), 9)
        self.assertEqual(fila.tamanho(), 1)
        self.assertIs(fila.inicio, fila.fim)
        self.assertIsNone(fila.fim.proximo)
        fila.enfileirar(10)
        self.assertEqual([fila.desenfileirar(), fila.desenfileirar()], [9, 10])

    # C16: iterar vai da frente para o fim sem tirar
    def test_c016(self):
        fila = fila_com(1, 2, 3)
        self.assertEqual(list(fila.iterar()), [1, 2, 3])
        self.assertEqual(fila.tamanho(), 3)

    # C17: o invariante vale depois de cada operação de T-FIL-03, 04 e 06
    def test_c017(self):
        enf, des, dev = "enfileirar", "desenfileirar", "devolver_frente"
        roteiros = {
            "T-FIL-03": [(enf, v) for v in (1, 2, 3, 4, 5)] + [(des,)] * 5,
            "T-FIL-04": [(enf, 1), (enf, 2), (des,), (enf, 3), (des,), (des,), (enf, 4)],
            "T-FIL-06 com itens": [(enf, 2), (enf, 3), (dev, 1), (des,), (des,), (des,)],
            "T-FIL-06 vazia": [(dev, 9), (enf, 10), (des,), (des,)],
        }
        for nome, roteiro in roteiros.items():
            with self.subTest(roteiro=nome):
                fila, n = Fila(), 0
                self.conferir_invariante(fila, n)
                for operacao, *argumentos in roteiro:
                    getattr(fila, operacao)(*argumentos)
                    n += -1 if operacao == des else 1
                    self.conferir_invariante(fila, n)


if __name__ == "__main__":
    unittest.main()
