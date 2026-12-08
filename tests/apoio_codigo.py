"""Verificação estática: onde o jogo mostra ordem ou visitados, nada de sorted, sort ou conjunto."""

import ast

from tests.apoio_docs import RAIZ

NOMES = ("sorted", "set", "frozenset")
ATRIBUTOS = ("sort", "sorted", "frozenset")
# Textos que não podem aparecer, nem em comentário, nos módulos da ordenação (T06).
PROIBIDOS_NA_ORDENACAO = ("sorted(", ".sort(", "shuffle", "choice", "sample", "randrange",
                          "randint", "heapq", "bisect", "deque")


def usos_de_ordem_ou_conjunto(texto):
    """Ocorrências de sorted, .sort, set, frozenset e de literal ou compreensão de conjunto."""
    problemas = []
    for no in ast.walk(ast.parse(texto)):
        if isinstance(no, ast.Name) and no.id in NOMES:
            problemas.append(f"linha {no.lineno}: {no.id}")
        elif isinstance(no, ast.Attribute) and no.attr in ATRIBUTOS:
            problemas.append(f"linha {no.lineno}: .{no.attr}")
        elif isinstance(no, (ast.Set, ast.SetComp)):
            problemas.append(f"linha {no.lineno}: conjunto literal")
    return problemas


def usos_no_modulo(caminho):
    """O mesmo, no arquivo `caminho`, relativo a urna_logica/."""
    return usos_de_ordem_ou_conjunto((RAIZ / "urna_logica" / caminho).read_text(encoding="utf-8"))


def texto_do_modulo(caminho):
    """Texto-fonte de um módulo, com `caminho` relativo a urna_logica/."""
    return (RAIZ / "urna_logica" / caminho).read_text(encoding="utf-8")


def textos_proibidos(texto, proibidos=PROIBIDOS_NA_ORDENACAO):
    return [nome for nome in proibidos if nome in texto]
