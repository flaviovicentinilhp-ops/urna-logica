"""Busca em largura e em profundidade sobre o contrato `Fase` (design §7.5 a §7.8).

Os sucessores saem das regras da própria fase (`validar` e `aplicar`), as mesmas do jogo manual.
A fronteira é a `Fila` (BFS) ou a `Pilha` (DFS iterativa) do projeto, e toda decisão de "já visto"
passa pelo `Visitados` recebido; sem um, vale o da AVL (`VisitadosAVL`).

Políticas de visitados (design §8.2): na "exata", um sucessor é descartado se a mesma chave já foi
vista; na "dominancia", se a mesma configuração (a chave sem a energia) já foi vista com energia
maior ou igual. A dominância só vale para estados cuja chave termina na energia (os do mapa).
"""

import time
from dataclasses import dataclass

from urna_logica.algoritmos.visitados import VisitadosAVL
from urna_logica.estruturas.fila import Fila
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha

POLITICAS = ("exata", "dominancia")
SO_EXATA_NA_ITERATIVA = "a DFS iterativa só aceita a política exata"


@dataclass
class NoBusca:
    """Nó da árvore de busca: um estado descoberto, com o pai que o descobriu primeiro."""

    id: int  # ordem de descoberta, a partir de 0
    chave: tuple
    chave_pai: tuple
    pai: int
    acao: dict  # a ação que levou do pai a este estado
    profundidade: int
    ordem_descoberta: int
    ordem_visita: int  # None enquanto o estado não é visitado
    estado: object


def sucessores(fase, estado):
    """Pares (ação, estado novo) que `validar` aceita, na ordem das ações candidatas.

    O solver não tem regra própria: usa as mesmas `validar` e `aplicar` do jogo manual. Numa fase
    de estado mutável (a custódia), a ação roda numa cópia que a fase entrega (`copiar`), e o
    estado de origem fica intacto para as outras ações.
    """
    copiar = getattr(fase, "copiar", None)
    pares = []
    for acao in fase.acoes_candidatas(estado):
        ok, _ = fase.validar(estado, acao)
        if ok:
            novo, _ = fase.aplicar(estado if copiar is None else copiar(estado), acao)
            pares.append((acao, novo))
    return pares


class _Registro:
    """O que as três buscas anotam: árvore, ordens, contadores e eventos (porta P14)."""

    def __init__(self, fase, politica, visitados, ao_evento):
        if politica not in POLITICAS:
            raise ValueError(f"política desconhecida: {politica}")
        self.inicio_ns = time.perf_counter_ns()
        self.fase = fase
        self.visitados = VisitadosAVL() if visitados is None else visitados
        # A pergunta "já visto?" é a única coisa que a política muda.
        self.repetido = (self.visitados.dominado if politica == "dominancia"
                         else self.visitados.contem)
        self.ao_evento = ao_evento
        self.arvore = []
        self.ordem_descoberta = []
        self.ordem_visita = []
        self.expandidos = 0
        self.duplicados = 0

    def emitir(self, tipo, **campos):
        if self.ao_evento is not None:
            self.ao_evento({"t": tipo, **campos})

    def ja_visto(self, chave, pai):
        """Consulta os visitados; se o estado é repetido, conta o duplicado que `pai` gerou.

        Na política "dominancia" o repetido é o dominado: mesma configuração, energia maior ou igual.
        """
        if not self.repetido(chave):
            return False
        self.duplicados += 1
        self.emitir("duplicado", chave=chave, de=pai.id)
        return True

    def descobrir(self, estado, chave, pai=None, acao=None):
        """Marca o estado e cria o nó dele: a marca é feita na descoberta (DEC-18)."""
        numero = len(self.arvore)
        no = NoBusca(
            numero, chave, None if pai is None else pai.chave, None if pai is None else pai.id,
            acao, 0 if pai is None else pai.profundidade + 1, numero + 1, None, estado)
        self.visitados.adicionar(chave, no)
        self.arvore.append(no)
        self.ordem_descoberta.append(chave)
        self.emitir("descobrir", no=no.id, pai=no.pai, acao=acao, chave=chave,
                    profundidade=no.profundidade)
        return no

    def visitar(self, no):
        """Visitar é testar o objetivo: True se é ele; senão o nó será expandido."""
        self.ordem_visita.append(no.chave)
        no.ordem_visita = len(self.ordem_visita)
        self.emitir("visitar", no=no.id)
        if self.fase.objetivo(no.estado):
            self.emitir("objetivo", no=no.id)
            return True
        self.expandidos += 1
        self.emitir("expandir", no=no.id)
        return False

    def resultado(self, alvo, fronteira_final, max_fronteira=None, prof_max=None):
        """Monta o resultado da porta P17; `alvo` é o nó objetivo, ou None sem solução."""
        rota = ListaDupla()
        acoes = []
        no = alvo
        while no is not None:  # do objetivo para a origem, inserindo no começo
            rota.inserir_inicio(no.estado)
            if no.pai is not None:
                acoes.append(no.acao)
            no = None if no.pai is None else self.arvore[no.pai]
        acoes.reverse()
        sucesso = alvo is not None
        energia_gasta = getattr(self.fase, "energia_gasta", None)
        metricas = {
            "descobertos": len(self.arvore),
            "visitados": len(self.ordem_visita),
            "expandidos": self.expandidos,
            "duplicados": self.duplicados,
            "max_fronteira": max_fronteira,
            "prof_max": prof_max,
            "comprimento": len(acoes) if sucesso else None,
            "energia_gasta": energia_gasta(rota) if sucesso and energia_gasta else None,
            **self.visitados.metricas_indice(),
            "tempo_ms": (time.perf_counter_ns() - self.inicio_ns) / 1e6,
        }
        return {"sucesso": sucesso, "rota": rota, "acoes": acoes, "metricas": metricas,
                "ordem_visita": self.ordem_visita, "ordem_descoberta": self.ordem_descoberta,
                "arvore": self.arvore, "fronteira_final": fronteira_final}


def bfs(fase, politica="exata", visitados=None, ao_evento=None):
    """Busca em largura: testa o objetivo ao retirar da fila e marca na descoberta (DEC-18)."""
    registro = _Registro(fase, politica, visitados, ao_evento)
    inicial = fase.estado_inicial()
    fronteira = Fila()
    fronteira.enfileirar(registro.descobrir(inicial, fase.chave(inicial)))
    maior = fronteira.tamanho()
    while not fronteira.vazia():
        no = fronteira.desenfileirar()
        if registro.visitar(no):
            return registro.resultado(no, [n.chave for n in fronteira.iterar()],
                                      max_fronteira=maior)
        for acao, estado in sucessores(fase, no.estado):
            chave = fase.chave(estado)
            if not registro.ja_visto(chave, no):
                fronteira.enfileirar(registro.descobrir(estado, chave, no, acao))
                maior = max(maior, fronteira.tamanho())
    return registro.resultado(None, [], max_fronteira=maior)


def dfs(fase, politica="exata", visitados=None, ao_evento=None):
    """Busca em profundidade recursiva: testa o objetivo ao entrar em cada chamada."""
    registro = _Registro(fase, politica, visitados, ao_evento)
    prof_max = 0

    def explorar(no):
        nonlocal prof_max
        prof_max = max(prof_max, no.profundidade)
        if registro.visitar(no):  # caso-base: sucesso (o estado é o objetivo)
            return no
        for acao, estado in sucessores(fase, no.estado):
            chave = fase.chave(estado)
            if registro.ja_visto(chave, no):
                continue
            achado = explorar(registro.descobrir(estado, chave, no, acao))  # chamada recursiva
            if achado is not None:
                return achado  # propaga o sucesso para quem chamou
        return None  # caso-base: falha (nenhum sucessor novo leva ao objetivo)

    inicial = fase.estado_inicial()
    alvo = explorar(registro.descobrir(inicial, fase.chave(inicial)))
    return registro.resultado(alvo, [], prof_max=prof_max)


def dfs_iterativa(fase, politica="exata", visitados=None, ao_evento=None):
    """Busca em profundidade com a pilha própria (AD-007).

    Marca ao DESEMPILHAR e empilha os sucessores em ordem reversa: assim visita na mesma ordem da
    recursiva. Marcar ao empilhar daria outra ordem. `fronteira_final` vai da base ao topo.
    Só aceita a política exata (design §11.1): com a marca na retirada, um estado dominado depois
    de entrar na pilha seria visitado mesmo assim.
    """
    if politica == "dominancia":
        raise ValueError(SO_EXATA_NA_ITERATIVA)
    registro = _Registro(fase, politica, visitados, ao_evento)
    inicial = fase.estado_inicial()
    fronteira = Pilha()  # (estado, chave, nó pai, ação)
    fronteira.empilhar((inicial, fase.chave(inicial), None, None))
    maior = fronteira.tamanho()
    prof_max = 0
    while not fronteira.vazia():
        estado, chave, pai, acao = fronteira.desempilhar()
        if pai is not None and registro.ja_visto(chave, pai):
            continue  # foi marcado por um caminho mais fundo depois de entrar na pilha
        no = registro.descobrir(estado, chave, pai, acao)
        prof_max = max(prof_max, no.profundidade)
        if registro.visitar(no):
            restantes = [item[1] for item in fronteira.iterar()]  # do topo à base
            restantes.reverse()
            return registro.resultado(no, restantes, maior, prof_max)
        novos = []
        for proxima, seguinte in sucessores(fase, estado):
            chave_seguinte = fase.chave(seguinte)
            if not registro.ja_visto(chave_seguinte, no):
                novos.append((seguinte, chave_seguinte, no, proxima))
        for item in reversed(novos):
            fronteira.empilhar(item)
            maior = max(maior, fronteira.tamanho())
    return registro.resultado(None, [], maior, prof_max)


def alcancaveis(fase, expandir_objetivo=True):
    """Estados alcançáveis na ordem de descoberta e o número de configurações (chave sem energia)."""
    visitados, configuracoes = VisitadosAVL(), VisitadosAVL()
    estados = []
    fronteira = Fila()

    def descobrir(estado):
        chave = fase.chave(estado)
        if visitados.adicionar(chave, estado):
            configuracoes.adicionar(chave[:-1], estado)
            estados.append(estado)
            fronteira.enfileirar(estado)

    descobrir(fase.estado_inicial())
    while not fronteira.vazia():
        estado = fronteira.desenfileirar()
        if expandir_objetivo or not fase.objetivo(estado):
            for _, novo in sucessores(fase, estado):
                descobrir(novo)
    return estados, configuracoes.tamanho()


def arvore_sem_visitados(fase, profundidade):
    """Nós por nível da árvore sem controle de visitados; estados-objetivo são folhas (§7.7)."""
    nivel = Fila()
    nivel.enfileirar(fase.estado_inicial())
    contagem = [nivel.tamanho()]
    for _ in range(profundidade):
        proximo = Fila()
        for estado in nivel.iterar():
            if not fase.objetivo(estado):
                for _, novo in sucessores(fase, estado):
                    proximo.enfileirar(novo)
        contagem.append(proximo.tamanho())
        nivel = proximo
    return contagem


class _Situacao:
    """O que a análise do espaço anota de cada estado alcançável."""

    def __init__(self, estado, distancia):
        self.estado = estado
        self.distancia = distancia  # ações do começo até aqui, pelo caminho mais curto
        self.caminhos = 0  # quantos caminhos mais curtos chegam aqui
        self.anteriores = []  # situações de onde se chega aqui com uma ação
        self.tem_acao = False
        self.chega_ao_objetivo = False


def analisar_espaco(fase):
    """O espaço de estados inteiro a partir do inicial, com as mesmas regras do jogo (§6.1).

    Devolve `alcancaveis`, `minimo_de_acoes`, `solucoes_minimas` (caminhos mais curtos até um
    objetivo), `sem_acao_valida` (nenhuma ação vale e não é objetivo) e `sem_saida` (nenhum caminho
    dali chega ao objetivo, contando os anteriores). Uma busca em largura para frente e outra para
    trás: O(estados × ações × log estados), pela AVL dos visitados.
    """
    visitados = VisitadosAVL()  # chave -> _Situacao
    todas = []
    fronteira = Fila()

    def descobrir(estado, distancia):
        situacao = _Situacao(estado, distancia)
        visitados.adicionar(fase.chave(estado), situacao)
        todas.append(situacao)
        fronteira.enfileirar(situacao)
        return situacao

    descobrir(fase.estado_inicial(), 0).caminhos = 1
    while not fronteira.vazia():
        atual = fronteira.desenfileirar()
        pares = sucessores(fase, atual.estado)
        atual.tem_acao = bool(pares)
        for _, estado in pares:
            proxima = visitados.obter(fase.chave(estado))
            if proxima is None:
                proxima = descobrir(estado, atual.distancia + 1)
            if proxima.distancia == atual.distancia + 1:  # mais um caminho mais curto até ela
                proxima.caminhos += atual.caminhos
            proxima.anteriores.append(atual)
    objetivos = [situacao for situacao in todas if fase.objetivo(situacao.estado)]
    _marcar_quem_chega(objetivos)
    minimo = min((situacao.distancia for situacao in objetivos), default=None)
    return {
        "alcancaveis": len(todas),
        "minimo_de_acoes": minimo,
        "solucoes_minimas": sum(s.caminhos for s in objetivos if s.distancia == minimo),
        "sem_acao_valida": sum(not s.tem_acao and not fase.objetivo(s.estado) for s in todas),
        "sem_saida": sum(not s.chega_ao_objetivo for s in todas),
    }


def _marcar_quem_chega(objetivos):
    """Marca de onde algum objetivo é alcançável: busca em largura de trás para frente."""
    fronteira = Fila()
    for situacao in objetivos:
        situacao.chega_ao_objetivo = True
        fronteira.enfileirar(situacao)
    while not fronteira.vazia():
        for anterior in fronteira.desenfileirar().anteriores:
            if not anterior.chega_ao_objetivo:
                anterior.chega_ao_objetivo = True
                fronteira.enfileirar(anterior)


def linhas_da_arvore(arvore, rotulo):
    """A árvore de busca em pré-ordem, um nó por linha, com 2 espaços por nível."""
    filhos = [[] for _ in arvore]
    for no in arvore[1:]:
        filhos[no.pai].append(no)  # na ordem de descoberta
    linhas = []
    pilha = Pilha()
    if arvore:
        pilha.empilhar(arvore[0])
    while not pilha.vazia():
        no = pilha.desempilhar()
        linhas.append("  " * no.profundidade + rotulo(no.estado))
        for filho in reversed(filhos[no.id]):
            pilha.empilhar(filho)
    return linhas


def nos_por_nivel(arvore):
    contagem = []
    for no in arvore:  # o pai vem antes do filho: os níveis aparecem um de cada vez
        if no.profundidade == len(contagem):
            contagem.append(0)
        contagem[no.profundidade] += 1
    return contagem


def medir(busca, fase, r=5, relogio=time.perf_counter_ns):
    """Mediana, em ms, do tempo de r execuções de `busca(fase)` (design §7.8)."""
    tempos = []  # mantidos em ordem crescente por inserção
    for _ in range(r):
        antes = relogio()
        busca(fase)
        duracao = (relogio() - antes) / 1e6
        posicao = 0
        while posicao < len(tempos) and tempos[posicao] < duracao:
            posicao += 1
        tempos.insert(posicao, duracao)
    meio = r // 2
    return tempos[meio] if r % 2 else (tempos[meio - 1] + tempos[meio]) / 2


def _inserir_em_ordem(lista, item):
    posicao = 0
    while posicao < len(lista) and lista[posicao] < item:
        posicao += 1
    if posicao == len(lista) or lista[posicao] != item:
        lista.insert(posicao, item)


class ProblemaGrafo:
    """Um grafo simples no contrato `Fase` (o estado é o vértice), para testar as buscas.

    `arestas` são pares (u, v) ou triplas (u, v, peso); com `dirigido`, cada uma é um arco u→v.
    """

    dominancia_manual = False
    respostas_ocultas = False

    def __init__(self, arestas, inicio, destino, vertices=(), dirigido=False):
        self.inicio, self.destino = inicio, destino
        self._vizinhos = {v: [] for v in (inicio, destino, *vertices)}
        self._pesos = {}
        for u, v, *peso in arestas:
            self._ligar(u, v, peso[0] if peso else 1)
            if not dirigido:
                self._ligar(v, u, peso[0] if peso else 1)
        self.vertices = []
        for v in self._vizinhos:
            _inserir_em_ordem(self.vertices, v)

    def _ligar(self, u, v, peso):
        self._pesos[u, v] = peso
        self._vizinhos.setdefault(v, [])
        _inserir_em_ordem(self._vizinhos.setdefault(u, []), v)

    def estado_inicial(self):
        return self.inicio

    def acoes_candidatas(self, estado):
        return [{"tipo": "MOVER", "destino": v} for v in self._vizinhos[estado]]

    def validar(self, estado, acao):
        if acao.get("destino") in self._vizinhos[estado]:
            return True, None
        return False, "sem conexão"

    def aplicar(self, estado, acao, ao_evento=None):
        return acao["destino"], estado

    def desfazer(self, estado, registro, ao_evento=None):
        return registro

    def objetivo(self, estado):
        return estado == self.destino

    def selo(self, sessao):
        return None

    def chave(self, estado):
        return (self.vertices.index(estado),)

    def estado_da_chave(self, chave):
        return self.vertices[chave[0]]

    def rotulo(self, estado):
        return estado

    def energia_gasta(self, rota):
        """Custo da rota: a soma dos pesos das arestas."""
        caminho = list(rota.iterar())
        return sum(self._pesos[par] for par in zip(caminho, caminho[1:]))
