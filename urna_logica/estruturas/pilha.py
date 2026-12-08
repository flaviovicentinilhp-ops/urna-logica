"""Pilha encadeada própria, com ponteiro para o topo (design §4.2)."""

from urna_logica.estruturas.erros import ErroEstruturaVazia


class _No:
    def __init__(self, valor, proximo=None):
        self.valor = valor
        self.proximo = proximo


class Pilha:
    """LIFO: sai primeiro quem entrou por último.

    Não tem capacidade máxima: o limite da pilha temporária é regra da Fase 2.
    """

    def __init__(self):
        self._topo = None  # não pode se chamar "topo": esconderia o método topo()
        self._tamanho = 0

    def empilhar(self, valor):
        """Põe o valor no topo. O(1)."""
        self._topo = _No(valor, self._topo)
        self._tamanho += 1

    def desempilhar(self):
        """Tira e devolve o valor do topo. O(1)."""
        valor = self.topo()
        self._topo = self._topo.proximo
        self._tamanho -= 1
        return valor

    def topo(self):
        """Devolve o valor do topo sem tirar. O(1)."""
        if self._topo is None:
            raise ErroEstruturaVazia("a pilha está vazia")
        return self._topo.valor

    def vazia(self):
        return self._tamanho == 0

    def tamanho(self):
        return self._tamanho

    def iterar(self):
        """Valores do topo para a base, sem tirar. O(n)."""
        no = self._topo
        while no is not None:
            yield no.valor
            no = no.proximo

    def copia(self):
        """Pilha nova com os mesmos valores, na mesma ordem. O(n)."""
        invertida = Pilha()
        for valor in self.iterar():
            invertida.empilhar(valor)
        nova = Pilha()
        for valor in invertida.iterar():  # inverter de novo devolve a ordem original
            nova.empilhar(valor)
        return nova
