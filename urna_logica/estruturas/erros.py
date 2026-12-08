"""Erros próprios das estruturas (design §4.1: erro próprio e documentado)."""


class ErroEstruturaVazia(Exception):
    """A operação precisa de um elemento e a estrutura está vazia.

    Lançada por Fila.desenfileirar e Fila.frente, Pilha.desempilhar e Pilha.topo,
    ListaDupla.remover_inicio e ListaDupla.remover_fim.
    """


class ErroNoInvalido(Exception):
    """O nó não pertence a esta lista: é de outra lista, já foi removido ou nem é um nó.

    Lançada por ListaDupla.remover_no e ListaDupla.inserir_apos.
    """
