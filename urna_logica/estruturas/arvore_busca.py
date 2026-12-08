"""Árvore de busca sem balanceamento: o contraste com a AVL (design §4.4 e §8.4).

Nada aqui usa recursão: com as chaves em ordem a árvore vira uma lista, e a profundidade passaria
do limite de recursão do Python.
"""


class _No:
    def __init__(self, chave):
        self.chave = chave
        self.esq = None
        self.dir = None


class ArvoreBusca:
    """Menores à esquerda, maiores à direita, sem rotação: a altura depende da ordem de chegada."""

    def __init__(self):
        self.raiz = None
        self._altura = 0

    def inserir(self, chave):
        """Desce até a vaga e pendura o nó; chave repetida devolve False. O(h)."""
        pai, no, nivel = None, self.raiz, 1  # nivel: o nível em que o nó novo vai ficar
        while no is not None:
            if chave == no.chave:
                return False
            pai, no = no, (no.esq if chave < no.chave else no.dir)
            nivel += 1
        if pai is None:
            self.raiz = _No(chave)
        elif chave < pai.chave:
            pai.esq = _No(chave)
        else:
            pai.dir = _No(chave)
        self._altura = max(self._altura, nivel)
        return True

    def altura(self):
        """Número de níveis (vazia 0, só a raiz 1), anotado nas inserções. O(1)."""
        return self._altura
