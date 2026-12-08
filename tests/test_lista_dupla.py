"""T-LIS (T01): a lista duplamente ligada própria."""

import unittest

from urna_logica.estruturas.erros import ErroEstruturaVazia, ErroNoInvalido
from urna_logica.estruturas.lista_dupla import ListaDupla


def lista_com(*valores):
    lista = ListaDupla()
    for valor in valores:
        lista.inserir_fim(valor)
    return lista


class TestListaDupla(unittest.TestCase):
    def conferir(self, lista, valores):
        """Ordem nos dois sentidos e tamanho."""
        self.assertEqual(list(lista.iterar()), valores)
        self.assertEqual(list(lista.iterar_reverso()), valores[::-1])
        self.assertEqual(lista.tamanho(), len(valores))

    # C23: inserir no início, no fim e depois de um nó, inclusive do último
    def test_c023(self):
        lista = ListaDupla()
        lista.inserir_fim(2)
        lista.inserir_inicio(1)
        lista.inserir_fim(4)
        lista.inserir_apos(lista.buscar(2), 3)
        self.conferir(lista, [1, 2, 3, 4])
        self.assertEqual(lista.primeiro(), 1)
        self.assertEqual(lista.ultimo(), 4)
        lista.inserir_apos(lista.buscar(4), 5)
        self.assertEqual(lista.ultimo(), 5)
        self.assertEqual(next(iter(lista.iterar_reverso())), 5)

    # C24: remover início, meio e fim
    def test_c024(self):
        lista = lista_com(1, 2, 3, 4, 5)
        self.assertEqual(lista.remover_inicio(), 1)
        self.assertEqual(lista.tamanho(), 4)
        self.assertEqual(lista.remover_no(lista.buscar(3)), 3)
        self.assertEqual(lista.tamanho(), 3)
        self.assertEqual(lista.remover_fim(), 5)
        self.assertEqual(lista.tamanho(), 2)
        self.conferir(lista, [2, 4])
        self.assertEqual(lista.primeiro(), 2)
        self.assertEqual(lista.ultimo(), 4)

    # C25: remover de lista vazia lança o erro e a lista continua utilizável
    def test_c025(self):
        for operacao in ("remover_inicio", "remover_fim"):
            with self.subTest(operacao=operacao):
                lista = ListaDupla()
                with self.assertRaises(ErroEstruturaVazia):
                    getattr(lista, operacao)()
                lista.inserir_fim(1)
                self.conferir(lista, [1])

    # C26: busca sem resultado e pontas de lista vazia dão None
    def test_c026(self):
        self.assertIsNone(ListaDupla().buscar(1))
        self.assertIsNone(lista_com(1, 2, 3).buscar(9))
        self.assertIsNone(ListaDupla().primeiro())
        self.assertIsNone(ListaDupla().ultimo())

    # C27: nó de outra lista ou já removido é recusado e nada muda
    def test_c027(self):
        usos = {
            "remover_no": lambda lista, no: lista.remover_no(no),
            "inserir_apos": lambda lista, no: lista.inserir_apos(no, 9),
        }
        for nome, usar in usos.items():
            with self.subTest(operacao=nome, no="de outra lista"):
                lista, outra = lista_com(1, 2, 3), lista_com(1, 2)
                with self.assertRaises(ErroNoInvalido):
                    usar(lista, outra.buscar(2))
                self.conferir(lista, [1, 2, 3])
                self.conferir(outra, [1, 2])
            removedores = {
                "remover_no": (2, lambda lista, no: lista.remover_no(no), [1, 3]),
                "remover_inicio": (1, lambda lista, no: lista.remover_inicio(), [2, 3]),
                "remover_fim": (3, lambda lista, no: lista.remover_fim(), [1, 2]),
            }
            for forma, (valor, remover, resto) in removedores.items():
                with self.subTest(operacao=nome, no=f"removido por {forma}"):
                    lista = lista_com(1, 2, 3)
                    no = lista.buscar(valor)
                    remover(lista, no)
                    with self.assertRaises(ErroNoInvalido):
                        usar(lista, no)
                    self.conferir(lista, resto)

    # C28: lista de um elemento fica vazia pelas duas pontas
    def test_c028(self):
        for operacao in ("remover_inicio", "remover_fim"):
            with self.subTest(operacao=operacao):
                lista = lista_com(7)
                self.assertEqual(getattr(lista, operacao)(), 7)
                self.assertIsNone(lista.primeiro())
                self.assertIsNone(lista.ultimo())
                self.assertEqual(lista.tamanho(), 0)

    # C29: inserir devolve o nó; consultar e remover devolvem o elemento
    def test_c029(self):
        lista = lista_com(4)
        no = lista.inserir_fim(5)
        self.assertIs(no, lista.buscar(5))
        lista.inserir_apos(no, 6)
        self.conferir(lista, [4, 5, 6])
        self.assertEqual(lista.remover_no(no), 5)
        self.conferir(lista, [4, 6])
        no_inicio = lista.inserir_inicio(1)
        self.assertIs(no_inicio, lista.buscar(1))
        self.assertIs(lista.inserir_apos(no_inicio, 2), lista.buscar(2))
        self.assertEqual(lista.primeiro(), 1)
        self.assertEqual(lista.ultimo(), 6)
        self.assertEqual(lista.remover_inicio(), 1)
        self.assertEqual(lista.remover_fim(), 6)

    # C30: a cópia é independente
    def test_c030(self):
        lista = lista_com(1, 2, 3)
        copia = lista.copia()
        copia.remover_fim()
        self.conferir(lista, [1, 2, 3])
        self.conferir(copia, [1, 2])


if __name__ == "__main__":
    unittest.main()
