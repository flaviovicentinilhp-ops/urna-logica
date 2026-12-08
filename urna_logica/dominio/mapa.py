"""Fase 3: o mapa das seções como grafo, o estado e as regras R1 a R7 (design §7.1 a §7.4).

O grafo é não dirigido, em lista de adjacência: um vetor indexado pela posição do vértice na lista
em ordem crescente, cada entrada com os vizinhos também em ordem crescente. As coordenadas x e y do
JSON são só para desenhar; nenhuma regra as usa (AD-010). A ordem é sempre mantida por inserção.
"""

import json
from pathlib import Path
from typing import NamedTuple

from urna_logica.dominio.sessao import MENSAGENS as MENSAGENS_SESSAO

DADOS = Path(__file__).resolve().parents[1] / "dados"
OBRIGATORIOS = ("vertices", "arestas", "inicio", "destino", "energia_inicial")
LIMITES = (("x", 1200), ("y", 800))  # a caixa 0 0 1200 800 das telas
SELOS_DOS_CENARIOS = {"s2": 3}  # S0 e S1 são treino: não dão selo

MENSAGENS = {
    "sem_conexao": "sem conexão",
    "porta_fechada": "porta {porta} fechada (requer {requisito})",
    "energia_insuficiente": "energia insuficiente",
    "rota_fora_objetivo": "rota termina fora do objetivo",
    "rota_inicio": "rota não começa em {inicio}",
    "acao_desconhecida": "ação desconhecida: {tipo}",
    "cadeia_incompleta": "cadeia incompleta: faltam {faltam}",
    "sucesso": "Trilha reconstruída. Selo {selo} recuperado.",
    "treino": "Trilha reconstruída no mapa de treino: o Selo {selo} vem do mapa {cenario}.",
    "abertura": ("As evidências estão organizadas, mas a trilha entre os locais foi fragmentada. "
                 "Há caminhos alternativos, conexões interrompidas e passagens que dependem de "
                 "pistas já coletadas. Reconstrua a rota sem se perder no mapa."),
}


class ErroCenario(Exception):
    """O cenário não pode ser carregado; a mensagem diz o defeito (porta P8)."""


class EstadoMapa(NamedTuple):
    """Estado do jogo no mapa, imutável (porta P10)."""

    pos: str
    pistas: tuple  # pistas coletadas (P), em ordem crescente
    portas: tuple  # ids das portas liberadas (L), em ordem crescente
    k: int  # quantas evidências da cadeia já foram alcançadas, na ordem
    energia: int


def inserir_em_ordem(tupla, itens):
    """Nova tupla em ordem crescente, com os itens que faltavam postos por inserção. O(n·m)."""
    ordenados = list(tupla)
    for item in itens:
        posicao = 0
        while posicao < len(ordenados) and ordenados[posicao] < item:
            posicao += 1
        if posicao == len(ordenados) or ordenados[posicao] != item:
            ordenados.insert(posicao, item)
    return tuple(ordenados)


def formatar_chave(chave):
    """Chave sem espaços, como "(2,1,1,0,2)" (porta P15)."""
    return "(" + ",".join(str(campo) for campo in chave) + ")"


def _aresta(u, v):
    return (u, v) if u < v else (v, u)


def _mascara(itens, universo):
    """Número com o bit 2^i ligado para cada item que é o i-ésimo do universo ordenado."""
    return sum(1 << i for i, item in enumerate(universo) if item in itens)


def _da_mascara(mascara, universo):
    return tuple(item for i, item in enumerate(universo) if mascara >> i & 1)


class Mapa:
    """A fase do mapa no contrato `Fase` (porta P13). Monte com `carregar_cenario`."""

    dominancia_manual = True  # a partida avisa "JÁ EXPLORADO" (DEC-04)
    respostas_ocultas = False

    def __init__(self, dados, energia_inicial=None):
        for campo in OBRIGATORIOS:
            if campo not in dados:
                raise ErroCenario(f"campo obrigatório ausente: {campo}")
        self.id = dados.get("id", "")
        self.titulo = dados.get("nome", "")
        self._carregar_vertices(dados["vertices"])
        self._carregar_arestas(dados["arestas"])
        self._carregar_portas(dados.get("portas", []), dados.get("requisitos_entrada", {}))
        self.inicio = self._conhecido(dados["inicio"])
        self.destino = self._conhecido(dados["destino"])
        energia = dados["energia_inicial"] if energia_inicial is None else energia_inicial
        if type(energia) is not int or energia < 0:
            raise ErroCenario(f"energia inicial inválida: {energia}")
        self.energia_inicial = energia
        self.requisitos_objetivo = tuple(dados.get("requisitos_objetivo", []))
        self.cadeia = tuple(dados.get("cadeia", []))
        self.locais_cadeia = dict(dados.get("locais_cadeia", {}))
        for local in self.locais_cadeia.values():
            self._conhecido(local)

    # Carga

    def _carregar_vertices(self, lista):
        self._vertices = {}
        for vertice in lista:
            if "id" not in vertice:
                raise ErroCenario("campo obrigatório ausente: id")
            v = vertice["id"]
            if v in self._vertices:
                raise ErroCenario(f"vértice repetido: {v}")
            for eixo, limite in LIMITES:
                valor = vertice.get(eixo, 0)
                if type(valor) is not int or not 0 <= valor <= limite:
                    raise ErroCenario(f"coordenada fora da caixa: {v}")
            self._vertices[v] = dict(vertice)
        self.vertices = inserir_em_ordem((), self._vertices)
        self._indice = {v: i for i, v in enumerate(self.vertices)}
        self.pistas = inserir_em_ordem(
            (), [dados["pista"] for dados in self._vertices.values() if dados.get("pista")])

    def _carregar_arestas(self, lista):
        self.arestas = ()
        self._adjacencia = [() for _ in self.vertices]
        for u, v in lista:
            self._conhecido(u)
            self._conhecido(v)
            if u == v:
                raise ErroCenario(f"laço no vértice {u}")
            aresta = _aresta(u, v)
            if aresta in self.arestas:
                raise ErroCenario(f"aresta repetida: {aresta[0]}-{aresta[1]}")
            self.arestas = inserir_em_ordem(self.arestas, (aresta,))
            for de, para in ((u, v), (v, u)):  # não dirigido: cada ponta enxerga a outra
                i = self._indice[de]
                self._adjacencia[i] = inserir_em_ordem(self._adjacencia[i], (para,))

    def _carregar_portas(self, portas, requisitos_entrada):
        self._requisito = {}  # id da porta -> o que ela exige
        self._portas_da_aresta = {}  # aresta -> ids das portas, em ordem
        for porta in portas:
            u, v = porta["aresta"]
            aresta = _aresta(self._conhecido(u), self._conhecido(v))
            if aresta not in self.arestas:
                raise ErroCenario(f"porta em aresta inexistente: {aresta[0]}-{aresta[1]}")
            self._criar_porta(aresta, porta["requisito"])
        # Requisito de entrada em v é só um atalho: uma porta em toda aresta incidente a v.
        for vertice, requisito in requisitos_entrada.items():
            for vizinho in self.vizinhos(self._conhecido(vertice)):
                self._criar_porta(_aresta(vertice, vizinho), requisito)
        self.portas = inserir_em_ordem((), self._requisito)

    def _criar_porta(self, aresta, requisito):
        porta = f"{requisito}@{aresta[0]}{aresta[1]}"
        self._requisito[porta] = requisito
        self._portas_da_aresta[aresta] = inserir_em_ordem(
            self._portas_da_aresta.get(aresta, ()), (porta,))

    def _conhecido(self, v):
        if v not in self._vertices:
            raise ErroCenario(f"id desconhecido: {v}")
        return v

    # Consultas

    def vizinhos(self, v):
        """Vizinhos de v em ordem crescente. O(1) para achar a lista, O(grau) para percorrer."""
        return self._adjacencia[self._indice[v]]

    def vertice(self, v):
        """Cópia dos dados do vértice no cenário (nome, descrição, pista, coordenadas...)."""
        return dict(self._vertices[v])

    def portas_com_aresta(self):
        """(id, aresta, requisito) de cada porta, em ordem de id: o que a tela desenha."""
        aresta_da = {porta: aresta for aresta, portas in self._portas_da_aresta.items()
                     for porta in portas}
        return [(porta, aresta_da[porta], self._requisito[porta]) for porta in self.portas]

    def nome(self, v):
        return self._vertices[v].get("nome", v)

    def pista(self, v):
        return self._vertices[v].get("pista")

    def mecanismo(self, v):
        return self._vertices[v].get("mecanismo")

    # Contrato Fase

    def estado_inicial(self):
        pistas, portas, k, _ = self._chegar(self.inicio, (), (), 0)  # R2 vale no vértice inicial
        return EstadoMapa(self.inicio, pistas, portas, k, self.energia_inicial)

    def acoes_candidatas(self, estado):
        return [{"tipo": "MOVER", "destino": v} for v in self.vizinhos(estado.pos)]

    def validar(self, estado, acao):
        """R1 e R6, na ordem conexão, porta, energia, olhando só o estado de origem."""
        tipo = acao.get("tipo")
        if tipo != "MOVER":
            return False, MENSAGENS["acao_desconhecida"].format(tipo=tipo)
        destino = acao.get("destino")
        if destino not in self.vizinhos(estado.pos):
            return False, MENSAGENS["sem_conexao"]
        for porta in self._portas_da_aresta.get(_aresta(estado.pos, destino), ()):
            if porta not in estado.portas:
                return False, MENSAGENS["porta_fechada"].format(
                    porta=porta, requisito=self._requisito[porta])
        if estado.energia < 1:
            return False, MENSAGENS["energia_insuficiente"]
        return True, None

    def aplicar(self, estado, acao, ao_evento=None):
        """Move (pré-condição: `validar` aceitou). Devolve o estado novo e o anterior."""
        destino = acao["destino"]
        energia = estado.energia - 1  # R6: cada movimento custa 1
        pistas, portas, k, eventos = self._chegar(destino, estado.pistas, estado.portas, estado.k)
        if ao_evento is not None:
            ao_evento({"t": "andar", "de": estado.pos, "para": destino, "energia": energia})
            for evento in eventos:
                ao_evento(evento)
        return EstadoMapa(destino, pistas, portas, k, energia), estado

    def desfazer(self, estado, registro, ao_evento=None):
        """Volta ao estado anterior, que é o próprio registro (DEC-05). O(1)."""
        if ao_evento is not None:
            ao_evento({"t": "andar", "de": estado.pos, "para": registro.pos,
                       "energia": registro.energia})
        return registro

    def objetivo(self, estado):
        """R7: no destino, com as pistas exigidas e a cadeia completa."""
        return (estado.pos == self.destino and estado.k == len(self.cadeia)
                and all(pista in estado.pistas for pista in self.requisitos_objetivo))

    def aviso(self, estado):
        """Entrar no destino com a cadeia incompleta é permitido, mas não encerra (design §10.4)."""
        if (estado.pos != self.destino or estado.k >= len(self.cadeia)
                or not all(pista in estado.pistas for pista in self.requisitos_objetivo)):
            return None
        return MENSAGENS["cadeia_incompleta"].format(faltam=", ".join(self.cadeia[estado.k:]))

    def selo(self, sessao):
        """O selo do cenário, só se a trilha da partida, refeita do começo, for uma solução.

        A sessão já aceita só jogadas válidas; refazer a rota inteira com `validar_rota` é a
        segunda conferência (T-INT-02): um erro no histórico ou na trilha não vira selo.
        """
        selo = SELOS_DOS_CENARIOS.get(self.id)
        if selo is None or not validar_rota(self, [self.inicio, *sessao.trilha.iterar()])[0]:
            return None
        return selo

    def texto_da_conclusao(self):
        """O que a tela diz ao chegar ao objetivo: o selo deste cenário, ou de onde ele vem."""
        selo = SELOS_DOS_CENARIOS.get(self.id)
        if selo is not None:
            return MENSAGENS["sucesso"].format(selo=selo)
        cenario, selo = next(iter(SELOS_DOS_CENARIOS.items()))  # o mapa que dá o selo da fase
        return MENSAGENS["treino"].format(selo=selo, cenario=cenario.upper())

    def chave(self, estado):
        """(índice da posição, máscara de P, máscara de L, k, energia): a energia vem por último."""
        return (self._indice[estado.pos], _mascara(estado.pistas, self.pistas),
                _mascara(estado.portas, self.portas), estado.k, estado.energia)

    def estado_da_chave(self, chave):
        indice, pistas, portas, k, energia = chave
        return EstadoMapa(self.vertices[indice], _da_mascara(pistas, self.pistas),
                          _da_mascara(portas, self.portas), k, energia)

    def energia_gasta(self, rota):
        """Energia consumida numa rota de estados (`ListaDupla`)."""
        return rota.primeiro().energia - rota.ultimo().energia

    def rotulo(self, estado):
        """Texto do estado, como "(D,{AUT},e4)"; L só aparece com porta aberta por mecanismo."""
        pistas = "{" + ",".join(estado.pistas) + "}" if estado.pistas else "∅"
        partes = [estado.pos, pistas]
        if any(self._requisito[porta] not in estado.pistas for porta in estado.portas):
            partes.append("L={" + ",".join(estado.portas) + "}")
        if self.cadeia:
            partes.append(f"k{estado.k}")
        partes.append(f"e{estado.energia}")
        return "(" + ",".join(partes) + ")"

    def _chegar(self, v, pistas, portas, k):
        """R2: o que a chegada a v muda em P, L e k, e os eventos na ordem da porta P14."""
        eventos = []
        pista = self.pista(v)
        if pista is not None and pista not in pistas:
            pistas = inserir_em_ordem(pistas, (pista,))
            eventos.append({"t": "pista", "id": pista})
        mecanismo = self.mecanismo(v)
        fechadas = [porta for porta in self.portas if porta not in portas]
        por_mecanismo = [porta for porta in fechadas if self._requisito[porta] == mecanismo]
        if por_mecanismo:
            eventos.append({"t": "mecanismo", "id": mecanismo})
        por_pista = [porta for porta in fechadas if self._requisito[porta] in pistas]
        novas = inserir_em_ordem((), por_mecanismo + por_pista)
        eventos.extend({"t": "porta", "id": porta} for porta in novas)
        portas = inserir_em_ordem(portas, novas)
        if k < len(self.cadeia) and v == self.locais_cadeia.get(self.cadeia[k]):
            eventos.append({"t": "cadeia", "evidencia": self.cadeia[k], "k": k + 1})
            k += 1
        return pistas, portas, k, eventos


def carregar_cenario(fonte, energia_inicial=None):
    """Monta o mapa de um id ("s1"), de um caminho ou de um dicionário; tudo ou nada (porta P8)."""
    dados = fonte if isinstance(fonte, dict) else ler_cenario(fonte)
    try:
        return Mapa(dados, energia_inicial)
    except (AttributeError, KeyError, TypeError, ValueError) as erro:
        raise ErroCenario(f"cenário mal formado: {erro!r}") from erro


def ler_cenario(fonte):
    """O dicionário do JSON de um id ("s1") ou de um caminho, sem montar o mapa."""
    eh_id = (isinstance(fonte, str) and not fonte.endswith(".json")
             and "/" not in fonte and "\\" not in fonte)
    caminho = DADOS / f"cenario_{fonte}.json" if eh_id else Path(fonte)
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErroCenario(f"cenário não encontrado: {fonte}") from None
    except (OSError, ValueError) as erro:
        raise ErroCenario(f"cenário ilegível: {fonte} ({erro})") from erro


def validar_rota(fase, rota, exigir_objetivo=True):
    """Refaz a rota ("A-B-D-F" ou lista) pelas regras: (ok, movimento, motivo, estado final).

    Os movimentos contam a partir de 1; o movimento 0 é a rota que não começa no início.
    """
    passos = rota.split("-") if isinstance(rota, str) else list(rota)
    estado = fase.estado_inicial()
    if not passos or passos[0] != fase.inicio:
        return False, 0, MENSAGENS["rota_inicio"].format(inicio=fase.inicio), estado
    for movimento, destino in enumerate(passos[1:], start=1):
        if fase.objetivo(estado):
            return False, movimento, MENSAGENS_SESSAO["fase_concluida"], estado
        acao = {"tipo": "MOVER", "destino": destino}
        ok, motivo = fase.validar(estado, acao)
        if not ok:
            return False, movimento, motivo, estado
        estado, _ = fase.aplicar(estado, acao)
    if exigir_objetivo and not fase.objetivo(estado):
        return False, None, MENSAGENS["rota_fora_objetivo"], estado
    return True, None, None, estado
