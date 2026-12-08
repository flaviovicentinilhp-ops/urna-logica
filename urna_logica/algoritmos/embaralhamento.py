"""Embaralhamento de Fisher–Yates com semente (design §5.2; CLRS cap. 5, RANDOMLY-PERMUTE).

Só consome `random()`: no CPython, a mesma semente dá a mesma sequência de `random()` em qualquer
versão, o que não é garantido para os outros sorteios do módulo (DEC-21).
"""

import random


def embaralhar(v, seed, fabrica_rng=random.Random):
    """Permuta `v` no próprio lugar e devolve o mesmo objeto. Θ(n): uma troca por posição.

    De trás para frente, cada posição i recebe um elemento sorteado entre os que ainda estão em
    0..i: invariante que torna as n! permutações igualmente prováveis.
    """
    sortear = fabrica_rng(seed).random
    for i in range(len(v) - 1, 0, -1):
        j = int(sortear() * (i + 1))  # 0 <= j <= i
        v[i], v[j] = v[j], v[i]
    return v
