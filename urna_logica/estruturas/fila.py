"""Fila encadeada própria, com ponteiros para o início e para o fim (design §4.1)."""

from urna_logica.estruturas.erros import ErroEstruturaVazia


class _No:
    def __init__(self, valor, proximo=None):
        self.valor = valor
        self.proximo = proximo


class Fila:
    """FIFO: sai primeiro quem entrou primeiro.

    Invariante: inicio é None se, e só se, fim é None e a fila tem 0 elementos;
    fim.proximo é sempre None.
    """

    def __init__(self):
        self.inicio = None
        self.fim = None
        self._tamanho = 0

    def enfileirar(self, valor):
        """Põe o valor no fim. O(1)."""
        no = _No(valor)
        if self.fim is None:
            self.inicio = no
        else:
            self.fim.proximo = no
        self.fim = no
        self._tamanho += 1

    def desenfileirar(self):
        """Tira e devolve o valor da frente. O(1)."""
        valor = self.frente()
        self.inicio = self.inicio.proximo
        if self.inicio is None:
            self.fim = None
        self._tamanho -= 1
        return valor

    def frente(self):
        """Devolve o valor da frente sem tirar. O(1)."""
        if self.inicio is None:
            raise ErroEstruturaVazia("a fila está vazia")
        return self.inicio.valor

    def devolver_frente(self, valor):
        """Repõe na frente o item que saiu; só o desfazer da Fase 2 usa (DEC-05). O(1)."""
        self.inicio = _No(valor, self.inicio)
        if self.fim is None:
            self.fim = self.inicio
        self._tamanho += 1

    def vazia(self):
        return self._tamanho == 0

    def tamanho(self):
        return self._tamanho

    def iterar(self):
        """Valores da frente para o fim, sem tirar. O(n)."""
        no = self.inicio
        while no is not None:
            yield no.valor
            no = no.proximo

    def copia(self):
        """Fila nova com os mesmos valores, na mesma ordem. O(n)."""
        nova = Fila()
        for valor in self.iterar():
            nova.enfileirar(valor)
        return nova
