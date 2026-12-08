"""Bubble, Merge e Quick Sort do projeto: ordenam o próprio vetor e contam o trabalho (design §5.4).

Contagem (DEC-19, a convenção de C(n) e M(n) de Ziviani, cap. 4):

- comparação: cada chamada a `comparar`;
- movimentação: cada atribuição de um registro, a uma posição do vetor, a uma do vetor auxiliar
  ou a uma variável temporária. Uma troca são 3; trocar uma posição com ela mesma não faz nada e
  não conta; a cópia do pivô conta 1.

`comparar(a, b)` devolve -1, 0 ou 1. O observador opcional `ao_evento` recebe um evento por
comparação e um por movimentação, com as células "v[i]", "aux[i]", "tmp" e "pivo" (AD-005):
refazendo os movimentos em ordem se chega ao vetor final. Ele não muda resultado nem contagem.
"""


class Contadores:
    """Comparações e movimentações acumuladas; quem chama cria um por execução."""

    def __init__(self):
        self.comparacoes = 0
        self.movimentacoes = 0


def comparar_valores(a, b):
    """-1, 0 ou 1 para textos e números."""
    return (a > b) - (a < b)


def comparador(criterio):
    """`comparar(a, b)` pelos campos do critério, na ordem de prioridade. O(c), c = nº de campos.

    O primeiro campo diferente decide; com todos iguais, os dois registros empatam.
    """
    def comparar(a, b):
        for campo in criterio:
            x, y = getattr(a, campo), getattr(b, campo)
            if x != y:
                return -1 if x < y else 1
        return 0
    return comparar


class _Passos:
    """Compara e troca contando cada passo (DEC-19) e avisando o observador, se houver."""

    def __init__(self, comparar, contadores, ao_evento):
        self._comparar = comparar
        self.contadores = Contadores() if contadores is None else contadores
        self.ao_evento = ao_evento

    def comparar(self, a, b, celula_a, celula_b):
        """Uma chamada a `comparar`: 1 comparação."""
        self.contadores.comparacoes += 1
        if self.ao_evento is not None:
            self.ao_evento({"t": "comparar", "a": _nome(celula_a), "b": _nome(celula_b)})
        return self._comparar(a, b)

    def moveu(self, de, para):
        """Uma atribuição de registro que acabou de ser feita: 1 movimentação."""
        self.contadores.movimentacoes += 1
        if self.ao_evento is not None:
            self.ao_evento({"t": "mover", "de": _nome(de), "para": _nome(para)})

    def trocar(self, v, i, j):
        """Troca v[i] e v[j] pela temporária: 3 movimentações; com i == j não faz nada."""
        if i == j:
            return
        temporaria = v[i]
        self.moveu(("v", i), "tmp")
        v[i] = v[j]
        self.moveu(("v", j), ("v", i))
        v[j] = temporaria
        self.moveu("tmp", ("v", j))


def _nome(celula):
    """("v", 3) vira "v[3]"; "tmp" e "pivo" ficam como estão."""
    if isinstance(celula, str):
        return celula
    vetor, i = celula
    return f"{vetor}[{i}]"


# Bubble Sort

def bubble_sort(v, comparar, contadores=None, ao_evento=None):
    """Bubble Sort no lugar, estável. O(n²) no pior e no médio caso; O(n) com o vetor em ordem.

    Cada passada compara os vizinhos e troca os que estão fora de ordem. Invariante: depois da
    passada p, as p + 1 últimas posições guardam os maiores, já no lugar final. Uma passada sem
    troca prova que o vetor está ordenado e encerra.
    """
    passos = _Passos(comparar, contadores, ao_evento)
    n = len(v)
    for passada in range(n - 1):
        trocou = False
        for j in range(n - 1 - passada):
            # Só troca se o da esquerda for estritamente maior: empatados não se ultrapassam.
            if passos.comparar(v[j], v[j + 1], ("v", j), ("v", j + 1)) > 0:
                passos.trocar(v, j, j + 1)
                trocou = True
        if not trocou:
            return


# Merge Sort

def merge_sort(v, comparar, contadores=None, ao_evento=None):
    """Merge Sort no lugar, estável, com um vetor auxiliar alocado uma única vez.

    Θ(n log n) em qualquer entrada, com memória Θ(n). As movimentações só dependem de n: cada
    intercalação copia o trecho para o auxiliar e o escreve de volta.
    """
    aux = [None] * len(v)
    _merge_sort(v, aux, 0, len(v) - 1, _Passos(comparar, contadores, ao_evento))


def _merge_sort(v, aux, lo, hi, passos):
    """Ordena v[lo..hi]: ordena cada metade por recursão e intercala as duas."""
    if lo >= hi:  # um elemento, ou nenhum, já está ordenado
        return
    meio = (lo + hi) // 2
    _merge_sort(v, aux, lo, meio, passos)
    _merge_sort(v, aux, meio + 1, hi, passos)
    _intercalar(v, aux, lo, meio, hi, passos)


def _intercalar(v, aux, lo, meio, hi, passos):
    """Junta v[lo..meio] e v[meio+1..hi], já ordenados, em v[lo..hi].

    Invariante: antes de escrever v[k], o trecho v[lo..k-1] está em ordem e tem os k - lo menores
    das duas metades.
    """
    for k in range(lo, hi + 1):
        aux[k] = v[k]
        passos.moveu(("v", k), ("aux", k))
    i, j = lo, meio + 1  # o próximo da metade esquerda e o próximo da direita
    for k in range(lo, hi + 1):
        # No empate sai o da esquerda, que já vinha antes: é isso que torna o Merge estável.
        da_esquerda = j > hi or (
            i <= meio and passos.comparar(aux[i], aux[j], ("aux", i), ("aux", j)) <= 0)
        if da_esquerda:
            origem, i = i, i + 1
        else:
            origem, j = j, j + 1
        v[k] = aux[origem]
        passos.moveu(("aux", origem), ("v", k))


# Quick Sort

def quick_sort(v, comparar, contadores=None, ao_evento=None):
    """Quick Sort no lugar, com partição em três faixas e pivô do meio (DEC-20). Não é estável.

    O(n log n) esperado e O(n²) no pior caso; Θ(n) quando todas as chaves são iguais. A pilha de
    recursão fica em O(log n).
    """
    _quick_sort(v, 0, len(v) - 1, _Passos(comparar, contadores, ao_evento))


def _quick_sort(v, lo, hi, passos):
    """Ordena v[lo..hi]: separa em menores, iguais e maiores que o pivô e ordena as duas pontas."""
    while lo < hi:
        meio = (lo + hi) // 2
        pivo = v[meio]  # cópia: a partição pode tirar o elemento do meio do lugar
        passos.moveu(("v", meio), "pivo")
        lt, i, gt = lo, lo, hi
        # Invariante: v[lo..lt-1] < pivô, v[lt..i-1] = pivô, v[i..gt] ainda não visto,
        # v[gt+1..hi] > pivô.
        while i <= gt:
            resultado = passos.comparar(v[i], pivo, ("v", i), "pivo")
            if resultado < 0:
                passos.trocar(v, lt, i)
                lt += 1
                i += 1
            elif resultado > 0:
                passos.trocar(v, i, gt)  # o que veio de gt ainda não foi visto: i não anda
                gt -= 1
            else:
                i += 1
        # Os iguais, v[lt..gt], já estão no lugar. A recursão vai para a ponta menor e o laço
        # continua na maior: cada chamada recebe no máximo metade do trecho.
        if lt - lo < hi - gt:
            _quick_sort(v, lo, lt - 1, passos)
            lo = gt + 1
        else:
            _quick_sort(v, gt + 1, hi, passos)
            hi = lt - 1


# Escolha por nome e conferências

ALGORITMOS = {"bubble": bubble_sort, "merge": merge_sort, "quick": quick_sort}


def ordenar(v, criterio, algoritmo, contadores=None, ao_evento=None):
    """Ordena `v` no lugar pelos campos de `criterio`, com "bubble", "merge" ou "quick"."""
    if algoritmo not in ALGORITMOS:
        raise ValueError(f"algoritmo desconhecido: {algoritmo}")
    ALGORITMOS[algoritmo](v, comparador(criterio), contadores, ao_evento)


def primeiro_erro(v, criterio):
    """Menor i com v[i] depois de v[i+1] pelo critério, ou None se o vetor está em ordem. O(n)."""
    comparar = comparador(criterio)
    for i in range(len(v) - 1):
        if comparar(v[i], v[i + 1]) > 0:
            return i
    return None


def conservado(original, v):
    """Os dois vetores têm os mesmos ids, com as mesmas repetições? O(n log n).

    O Merge Sort do projeto põe os ids em ordem e a comparação posição a posição acha qualquer
    registro perdido, trocado ou duplicado (REQ-F1-06).
    """
    antes = [registro.id_registro for registro in original]
    depois = [registro.id_registro for registro in v]
    merge_sort(antes, comparar_valores)
    merge_sort(depois, comparar_valores)
    return antes == depois
