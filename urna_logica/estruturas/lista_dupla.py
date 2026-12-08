"""Lista duplamente ligada própria, com uma sentinela em cada ponta (design §4.3)."""

from urna_logica.estruturas.erros import ErroEstruturaVazia, ErroNoInvalido


class NoLista:
    """Nó da lista. `lista` é a lista dona do nó; fica None depois que ele é removido."""

    def __init__(self, valor=None):
        self.valor = valor
        self.anterior = None
        self.proximo = None
        self.lista = None


class ListaDupla:
    """Lista duplamente ligada com sentinelas.

    As sentinelas são dois nós sem dado, um antes do primeiro e outro depois do último. Assim todo
    nó de dado tem anterior e próximo, e inserir ou remover não tem caso especial de lista vazia.
    """

    def __init__(self):
        self._cabeca = NoLista()
        self._cauda = NoLista()
        self._cabeca.proximo = self._cauda
        self._cauda.anterior = self._cabeca
        self._tamanho = 0

    def inserir_inicio(self, valor):
        """Põe o valor no começo e devolve o nó criado. O(1)."""
        return self._inserir_depois(self._cabeca, valor)

    def inserir_fim(self, valor):
        """Põe o valor no final e devolve o nó criado. O(1)."""
        return self._inserir_depois(self._cauda.anterior, valor)

    def inserir_apos(self, no, valor):
        """Põe o valor logo depois do nó e devolve o nó criado. O(1)."""
        self._conferir_no(no)
        return self._inserir_depois(no, valor)

    def remover_inicio(self):
        """Tira e devolve o primeiro valor. O(1)."""
        self._conferir_nao_vazia()
        return self._remover(self._cabeca.proximo)

    def remover_fim(self):
        """Tira e devolve o último valor. O(1): o nó já conhece o anterior."""
        self._conferir_nao_vazia()
        return self._remover(self._cauda.anterior)

    def remover_no(self, no):
        """Tira o nó e devolve o valor dele. O(1)."""
        self._conferir_no(no)
        return self._remover(no)

    def buscar(self, valor):
        """Primeiro nó com o valor, ou None. O(n)."""
        no = self._cabeca.proximo
        while no is not self._cauda:
            if no.valor == valor:
                return no
            no = no.proximo
        return None

    def primeiro(self):
        """Primeiro valor, ou None na lista vazia. O(1)."""
        # Na lista vazia o vizinho é a outra sentinela, cujo valor é None.
        return self._cabeca.proximo.valor

    def ultimo(self):
        """Último valor, ou None na lista vazia. O(1)."""
        return self._cauda.anterior.valor

    def tamanho(self):
        return self._tamanho

    def iterar(self):
        """Valores do começo ao fim. O(n)."""
        no = self._cabeca.proximo
        while no is not self._cauda:
            yield no.valor
            no = no.proximo

    def iterar_reverso(self):
        """Valores do fim ao começo. O(n)."""
        no = self._cauda.anterior
        while no is not self._cabeca:
            yield no.valor
            no = no.anterior

    def copia(self):
        """Lista nova com os mesmos valores, na mesma ordem. O(n)."""
        nova = ListaDupla()
        for valor in self.iterar():
            nova.inserir_fim(valor)
        return nova

    def _inserir_depois(self, anterior, valor):
        no = NoLista(valor)
        no.lista = self
        no.anterior = anterior
        no.proximo = anterior.proximo
        anterior.proximo.anterior = no
        anterior.proximo = no
        self._tamanho += 1
        return no

    def _remover(self, no):
        no.anterior.proximo = no.proximo
        no.proximo.anterior = no.anterior
        no.anterior = no.proximo = no.lista = None
        self._tamanho -= 1
        return no.valor

    def _conferir_nao_vazia(self):
        if self._tamanho == 0:
            raise ErroEstruturaVazia("a lista está vazia")

    def _conferir_no(self, no):
        if getattr(no, "lista", None) is not self:
            raise ErroNoInvalido("o nó não pertence a esta lista")
