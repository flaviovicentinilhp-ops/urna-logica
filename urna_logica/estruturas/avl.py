"""Árvore AVL própria (design §4.4): árvore de busca que se mantém balanceada.

Convenções (DEC-22):

- altura: nulo 0, folha 1;
- fator de balanceamento: fb = altura(esq) − altura(dir); em todo nó ele vale −1, 0 ou +1;
- o caso é nomeado pelo caminho da inserção a partir do nó desbalanceado: LL (esquerda,
  esquerda), RR (direita, direita), LR (esquerda, direita) e RL (direita, esquerda);
- rotação simples (LL e RR) conta 1 primitiva; rotação dupla (LR e RL) conta 2.

Não há remoção: o jogo só insere e consulta (EP §8.1).
"""


class _No:
    def __init__(self, chave, valor):
        self.chave = chave
        self.valor = valor
        self.esq = None
        self.dir = None
        self.altura = 1  # todo nó nasce folha


def _altura(no):
    return 0 if no is None else no.altura


def _fator(no):
    """Fator de balanceamento: positivo pende para a esquerda; negativo, para a direita."""
    return _altura(no.esq) - _altura(no.dir)


def _atualizar_altura(no):
    no.altura = 1 + max(_altura(no.esq), _altura(no.dir))


def _rot_dir(no):
    r"""Rotação simples à direita: o filho esquerdo sobe e `no` desce. O(1).

           no                filho
          /  \              /     \
      filho   C     ->     A       no
      /   \                       /  \
     A     B                     B    C

    A ordem das chaves (A < filho < B < no < C) não muda.
    """
    filho = no.esq
    no.esq = filho.dir
    filho.dir = no
    _atualizar_altura(no)  # primeiro quem desceu,
    _atualizar_altura(filho)  # depois quem subiu
    return filho


def _rot_esq(no):
    """Rotação simples à esquerda, o espelho de `_rot_dir`: o filho direito sobe. O(1)."""
    filho = no.dir
    no.dir = filho.esq
    filho.esq = no
    _atualizar_altura(no)
    _atualizar_altura(filho)
    return filho


def com_sinal(fb):
    """+1, 0 ou −1, com o sinal de menos tipográfico (U+2212)."""
    if fb > 0:
        return f"+{fb}"
    return f"−{-fb}" if fb < 0 else "0"


class AVL:
    """Árvore de busca com |fb| ≤ 1 em todo nó: busca e inserção em O(log n).

    `raiz` é o nó do topo (`chave`, `valor`, `esq`, `dir`, `altura`), ou None.
    `ao_evento`, opcional, recebe um dicionário por passo da inserção (AD-005): `inserir`; se
    houver rotação, `desbalanceado` e `rotacao`; no fim, `arvore`. Chave repetida: `inserir` e
    `repetida`. Com ou sem observador, a árvore e os contadores são os mesmos.
    """

    def __init__(self, ao_evento=None):
        self.raiz = None
        self.rotacoes = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
        self.rotacoes_primitivas = 0
        self._tamanho = 0
        self._ao_evento = ao_evento

    def inserir(self, chave, valor=None):
        """Insere e rebalanceia. Chave repetida: devolve False e nada muda. O(log n)."""
        tamanho_antes = self._tamanho
        self.raiz = self._inserir(self.raiz, chave, valor, [])
        if self._tamanho == tamanho_antes:
            self._emitir("repetida", chave=chave)
            return False
        if self._ao_evento is not None:
            self._emitir("arvore", nos=self.retrato())
        return True

    def _inserir(self, no, chave, valor, caminho):
        """Insere na subárvore de `no` e devolve a nova raiz dela (design §4.4)."""
        if no is None:  # achou a vaga
            self._emitir("inserir", chave=chave, caminho=caminho)
            self._tamanho += 1
            return _No(chave, valor)
        caminho.append(no.chave)
        if chave < no.chave:
            no.esq = self._inserir(no.esq, chave, valor, caminho)
        elif chave > no.chave:
            no.dir = self._inserir(no.dir, chave, valor, caminho)
        else:  # chave repetida: fica o primeiro valor
            self._emitir("inserir", chave=chave, caminho=caminho)
            return no
        # Na volta da recursão: acerta a altura e, se o nó desbalanceou, gira.
        _atualizar_altura(no)
        return self._rebalancear(no, chave)

    def _rebalancear(self, no, chave):
        """Se `no` ficou com |fb| = 2, faz a rotação do caso e devolve a nova raiz da subárvore."""
        fb = _fator(no)
        if fb == 2 and chave < no.esq.chave:  # LL: entrou à esquerda do filho esquerdo
            self._anotar_rotacao("LL", no, fb, primitivas=1)
            return _rot_dir(no)
        if fb == -2 and chave > no.dir.chave:  # RR: entrou à direita do filho direito
            self._anotar_rotacao("RR", no, fb, primitivas=1)
            return _rot_esq(no)
        if fb == 2 and chave > no.esq.chave:  # LR: entrou à direita do filho esquerdo
            self._anotar_rotacao("LR", no, fb, primitivas=2)
            no.esq = _rot_esq(no.esq)
            return _rot_dir(no)
        if fb == -2 and chave < no.dir.chave:  # RL: entrou à esquerda do filho direito
            self._anotar_rotacao("RL", no, fb, primitivas=2)
            no.dir = _rot_dir(no.dir)
            return _rot_esq(no)
        return no  # |fb| ≤ 1: já está balanceado

    def _anotar_rotacao(self, caso, no, fb, primitivas):
        """Conta a rotação e avisa o observador com a árvore ainda desbalanceada."""
        self.rotacoes[caso] += 1
        self.rotacoes_primitivas += primitivas
        if self._ao_evento is not None:
            self._emitir("desbalanceado", no=no.chave, fb=fb, nos=self.retrato())
            self._emitir("rotacao", caso=caso, no=no.chave)

    def _emitir(self, tipo, **campos):
        if self._ao_evento is not None:
            self._ao_evento({"t": tipo, **campos})

    def _achar(self, chave):
        """(nó da chave ou None, quantos nós foram comparados). O(log n)."""
        no, passos = self.raiz, 0
        while no is not None:
            passos += 1
            if chave == no.chave:
                break
            no = no.esq if chave < no.chave else no.dir
        return no, passos

    def buscar(self, chave):
        """Devolve (valor, passos); o valor é None se a chave não está. O(log n)."""
        no, passos = self._achar(chave)
        return (None if no is None else no.valor), passos

    def contem(self, chave):
        """A chave está na árvore, mesmo que o valor dela seja None? O(log n)."""
        return self._achar(chave)[0] is not None

    def teto(self, chave):
        """Menor chave maior ou igual a `chave`, ou None. Desce uma vez só: O(log n)."""
        no, candidata = self.raiz, None
        while no is not None:
            if no.chave == chave:
                return no.chave
            if no.chave > chave:
                candidata = no.chave  # serve; à esquerda pode haver uma menor que ainda sirva
                no = no.esq
            else:
                no = no.dir
        return candidata

    def tamanho(self):
        return self._tamanho

    def altura(self):
        """Número de níveis: 0 na árvore vazia. O(1)."""
        return _altura(self.raiz)

    def em_ordem(self):
        """Chaves em ordem crescente: esquerda, nó, direita. O(n)."""
        chaves = []

        def percorrer(no):
            if no is not None:
                percorrer(no.esq)
                chaves.append(no.chave)
                percorrer(no.dir)

        percorrer(self.raiz)
        return chaves

    def retrato(self):
        """Pré-ordem de {chave, h, fb, esq, dir}, com os filhos indicados pela chave. O(n).

        h e fb saem da forma atual, e não da altura guardada: no meio de uma inserção os
        ancestrais do nó desbalanceado ainda não foram recalculados (AD-005).
        """
        nos = []

        def fotografar(no):
            if no is None:
                return 0
            registro = {"chave": no.chave, "h": 0, "fb": 0,
                        "esq": None if no.esq is None else no.esq.chave,
                        "dir": None if no.dir is None else no.dir.chave}
            nos.append(registro)
            esquerda, direita = fotografar(no.esq), fotografar(no.dir)
            registro["h"], registro["fb"] = 1 + max(esquerda, direita), esquerda - direita
            return registro["h"]

        fotografar(self.raiz)
        return nos

    def verificar_invariantes(self):
        """(True, texto) se A1, A2 e A3 valem em todos os nós; senão (False, defeito). O(n).

        A1: ordem de árvore de busca (cada chave no intervalo que os ancestrais deixam);
        A2: a altura guardada é a verdadeira; A3: |fb| ≤ 1. As alturas são medidas de novo,
        sem confiar nas guardadas.
        """

        def conferir(no, minimo, maximo):
            """(altura medida, primeiro defeito ou None) da subárvore de `no`."""
            if no is None:
                return 0, None
            if ((minimo is not None and no.chave <= minimo)
                    or (maximo is not None and no.chave >= maximo)):
                return 0, f"A1: a chave {no.chave} está fora da ordem de busca"
            esquerda, defeito = conferir(no.esq, minimo, no.chave)
            if defeito:
                return 0, defeito
            direita, defeito = conferir(no.dir, no.chave, maximo)
            if defeito:
                return 0, defeito
            altura = 1 + max(esquerda, direita)
            if no.altura != altura:
                return 0, f"A2: a chave {no.chave} guarda altura {no.altura}, mas mede {altura}"
            if abs(esquerda - direita) > 1:
                return 0, f"A3: a chave {no.chave} tem fb {com_sinal(esquerda - direita)}"
            return altura, None

        defeito = conferir(self.raiz, None, None)[1]
        if defeito:
            return False, defeito
        return True, "A1, A2 e A3 valem"

    def desenhar(self, nos=None):
        """A árvore em texto: um nó por linha, em pré-ordem, com h e fb; 4 espaços por nível.

        `—` marca a vaga vazia que tem irmão. Com `nos`, desenha o retrato guardado num evento.
        """
        if nos is None:
            nos = self.retrato()
        if not nos:
            return ""
        restantes = iter(nos)  # a pré-ordem traz cada subárvore inteira antes da seguinte
        linhas = []

        def escrever(nivel):
            no = next(restantes)
            dados = f"h {no['h']}, fb {com_sinal(no['fb'])}"
            linhas.append(f"{'    ' * nivel}{no['chave']} ({dados})")
            if no["esq"] is None and no["dir"] is None:
                return
            for filho in (no["esq"], no["dir"]):
                if filho is None:
                    linhas.append("    " * (nivel + 1) + "—")
                else:
                    escrever(nivel + 1)

        escrever(0)
        return "\n".join(linhas)
