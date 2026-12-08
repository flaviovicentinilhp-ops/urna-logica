"""Conjunto de estados visitados do solver (porta P18): na AVL, por padrão (design §8.1)."""

from urna_logica.estruturas.avl import AVL
from urna_logica.estruturas.lista_dupla import ListaDupla


class Visitados:
    """Contrato dos visitados: cada chave de estado guarda o nó da árvore de busca que a criou.

    A chave é uma tupla; a energia é o último campo, o que permite perguntar por dominância.
    """

    def contem(self, chave):
        raise NotImplementedError

    def adicionar(self, chave, no):
        """Guarda o nó; devolve False, sem trocar o primeiro, se a chave já está."""
        raise NotImplementedError

    def dominado(self, chave):
        """Já há a mesma configuração (tudo menos a energia) com energia maior ou igual?"""
        raise NotImplementedError

    def tamanho(self):
        raise NotImplementedError

    def obter(self, chave):
        """Nó guardado para a chave, ou None."""
        raise NotImplementedError

    def metricas_indice(self):
        """Altura e rotações do índice, para as métricas da busca."""
        raise NotImplementedError


class VisitadosLista(Visitados):
    """Busca linear numa lista própria, O(n) por consulta: o ponto de comparação da AVL."""

    def __init__(self):
        self._pares = ListaDupla()  # (chave, nó), na ordem de chegada

    def _achar(self, chave):
        for par in self._pares.iterar():
            if par[0] == chave:
                return par
        return None

    def contem(self, chave):
        return self._achar(chave) is not None

    def adicionar(self, chave, no):
        if self._achar(chave) is not None:
            return False
        self._pares.inserir_fim((chave, no))
        return True

    def dominado(self, chave):
        return any(outra[:-1] == chave[:-1] and outra[-1] >= chave[-1]
                   for outra, _ in self._pares.iterar())

    def tamanho(self):
        return self._pares.tamanho()

    def obter(self, chave):
        par = self._achar(chave)
        return None if par is None else par[1]

    def metricas_indice(self):
        # Uma lista não tem altura nem rotações.
        return {"altura_avl": 0, "rotacoes": {"LL": 0, "RR": 0, "LR": 0, "RL": 0},
                "rotacoes_primitivas": 0}


class VisitadosAVL(Visitados):
    """Visitados sobre a AVL: consultar, marcar e perguntar por dominância em O(log n).

    A chave do estado é a chave da árvore e o valor é o `NoBusca`: a AVL é o índice da árvore de
    busca, e uma chave repetida conserva o primeiro nó, isto é, o primeiro pai (design §8.1).
    `ao_evento` é repassado à AVL, para a tela acompanhar as rotações.
    """

    def __init__(self, ao_evento=None):
        self._arvore = AVL(ao_evento)

    def contem(self, chave):
        return self._arvore.contem(chave)

    def adicionar(self, chave, no):
        return self._arvore.inserir(chave, no)  # False na chave repetida, sem trocar o nó

    def dominado(self, chave):
        # A energia é o último campo (design §8.2). A menor chave ≥ a pedida só tem a mesma
        # configuração se existe uma com energia que baste: basta olhar essa uma.
        achada = self._arvore.teto(chave)
        return achada is not None and achada[:-1] == chave[:-1]

    def tamanho(self):
        return self._arvore.tamanho()

    def obter(self, chave):
        return self._arvore.buscar(chave)[0]

    def metricas_indice(self):
        return {"altura_avl": self._arvore.altura(), "rotacoes": dict(self._arvore.rotacoes),
                "rotacoes_primitivas": self._arvore.rotacoes_primitivas}
