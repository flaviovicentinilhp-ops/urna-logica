"""Fase 2, A Central de Triagem: a custódia das evidências (design §6).

Quatro estruturas do projeto e quatro transferências:

    ACEITAR   frente da fila de chegada  ->  fim da lista de custódia
    GUARDAR   frente da fila de chegada  ->  topo da pilha temporária (capacidade C)
    ARQUIVAR  frente da fila de chegada  ->  fim do arquivo (outra lista dupla)
    RETIRAR   topo da pilha temporária   ->  fim da lista de custódia

Toda regra é conferida antes de tirar o item da origem (princípio P2): uma recusa não mexe em
nada. Evidências, alvo e capacidade vêm do JSON (REQ-F2-10): nenhum deles está escrito aqui.
O estado é mutável (porta P38): `aplicar` muda as estruturas e devolve o mesmo objeto. O desfazer
é a operação inversa da transferência (DEC-05), com o registro que `aplicar` devolveu; o histórico é
de quem joga (a pilha da `SessaoManual`), não da custódia.
"""

import copy
import json
from pathlib import Path

from urna_logica.algoritmos.busca import bfs
from urna_logica.estruturas.fila import Fila
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha

ARQUIVO_CUSTODIA = Path(__file__).resolve().parents[1] / "dados" / "custodia_fase2.json"
OBRIGATORIOS = ("id", "evidencias", "alvo", "capacidade")

# De onde sai e para onde vai o item de cada transferência; a ordem é a das ações candidatas.
CAMINHOS = {
    "ACEITAR": ("fila", "lista"),
    "GUARDAR": ("fila", "pilha"),
    "ARQUIVAR": ("fila", "arquivo"),
    "RETIRAR": ("pilha", "lista"),
}
# Ponta por onde um item sai de cada estrutura e por onde entra nela (porta P42). A fila só é
# destino no desfazer, e então o item entra pela frente.
PONTA = {"fila": "frente", "pilha": "topo", "lista": "fim", "arquivo": "fim"}

MENSAGENS = {
    "titulo": "Fase 2 — A Central de Triagem",
    "abertura": ("Os registros foram organizados.\n"
                 "Agora precisamos movimentar as evidências sem quebrar a sequência de "
                 "processamento.\n"
                 "Atenção: algumas ações podem ser desfeitas; outras obedecem à ordem de chegada."),
    # Recusas
    "nao_e_a_proxima": "{item} não é a próxima da cadeia (esperada: {esperada})",
    "pilha_cheia": "pilha temporária cheia (capacidade {capacidade})",
    "topo_errado": "topo {topo} não é a esperada ({esperada})",
    "pilha_vazia": "pilha vazia",
    "fila_vazia": "fila vazia",
    "pertence_a_cadeia": "{item} pertence à cadeia; não pode ser arquivada",
    "cadeia_completa": "cadeia completa: {item} não entra na custódia",
    "ja_na_custodia": "{item} já está na custódia",
    "acao_desconhecida": "ação desconhecida: {tipo}",
    # Avisos e respostas
    "sem_jogadas": "sem jogadas: desfaça ou reinicie",
    "ha_solucao": "há solução",
    "sem_saida": "sem saída",
    "esperada_nenhuma": "esperada: nenhuma (cadeia completa)",
    "dominancia": "política de dominância não vale para a custódia: o estado não tem energia",
    "sucesso": "Cadeia de custódia confirmada. Selo 2 recuperado.",
    # Carga
    "campo_ausente": "campo ausente: {campo}",
    "evidencias_vazias": "evidências vazias",
    "evidencia_repetida": "evidência repetida: {id}",
    "alvo_repetido": "alvo com item repetido: {id}",
    "alvo_inexistente": "alvo cita evidência inexistente: {id}",
    "capacidade_invalida": "capacidade inválida: {valor}",
    "mal_formada": "custódia mal formada: {detalhe}",
    "ilegivel": "custódia ilegível: {detalhe}",
}


class ErroCustodia(Exception):
    """A custódia não pode ser montada; a mensagem diz o defeito (design §3.1)."""


class ErroTransferencia(Exception):
    """`aplicar` recebeu uma transferência que as regras recusam; a mensagem é o motivo."""


# As regras de cada transferência (REQ-F2-11): recebem as estruturas e devolvem (ok, mensagem).
# Ordem das conferências: origem vazia, item já na custódia, cadeia completa, esperada ou alvo.

def pode_aceitar(fila, lista, alvo):
    """ACEITAR: a frente da fila entra na custódia só se for a esperada. O(n) pela busca."""
    if fila.vazia():
        return False, MENSAGENS["fila_vazia"]
    return _pode_entrar(fila.frente(), lista, alvo, "nao_e_a_proxima")


def pode_guardar(fila, pilha, capacidade):
    """GUARDAR: a frente da fila vai para a pilha temporária se houver vaga. O(1) (AD-018)."""
    if fila.vazia():
        return False, MENSAGENS["fila_vazia"]
    if pilha.tamanho() >= capacidade:
        return False, MENSAGENS["pilha_cheia"].format(capacidade=capacidade)
    return True, ""


def pode_retirar(pilha, lista, alvo):
    """RETIRAR: o topo da pilha entra na custódia só se for a esperada. O(n) pela busca."""
    if pilha.vazia():
        return False, MENSAGENS["pilha_vazia"]
    return _pode_entrar(pilha.topo(), lista, alvo, "topo_errado")


def pode_arquivar(fila, alvo):
    """ARQUIVAR: só vai para o arquivo quem não pertence à cadeia. O(n) no alvo."""
    if fila.vazia():
        return False, MENSAGENS["fila_vazia"]
    item = fila.frente()
    if item in alvo:
        return False, MENSAGENS["pertence_a_cadeia"].format(item=item)
    return True, ""


def _esperada(lista, alvo):
    """A próxima do alvo que falta na custódia, ou None com a cadeia completa. O(1)."""
    posicao = lista.tamanho()
    return alvo[posicao] if posicao < len(alvo) else None


def _pode_entrar(item, lista, alvo, recusa):
    """O item que ACEITAR ou RETIRAR querem pôr na custódia; `recusa` é a frase de quem pergunta."""
    if lista.buscar(item) is not None:
        return False, MENSAGENS["ja_na_custodia"].format(item=item)
    esperada = _esperada(lista, alvo)
    if esperada is None:
        return False, MENSAGENS["cadeia_completa"].format(item=item)
    if item != esperada:
        return False, MENSAGENS[recusa].format(item=item, topo=item, esperada=esperada)
    return True, ""


class Custodia:
    """O estado de uma partida: as quatro estruturas e o que as regras precisam saber."""

    def __init__(self, evidencias, alvo, capacidade, id_lote):
        self.evidencias = evidencias
        self.alvo = alvo
        self.capacidade = capacidade
        self.id_lote = id_lote
        self.fila = Fila()  # chegada: a primeira evidência fica na frente
        for evidencia in evidencias:
            self.fila.enfileirar(evidencia)
        self.pilha = Pilha()  # temporária, com no máximo `capacidade` itens
        self.lista = ListaDupla()  # custódia, na ordem do alvo
        self.arquivo = ListaDupla()  # descartes, na ordem de entrada
        # Contadores de operações, para a apresentação: só crescem.
        self.insercoes_lista = 0  # inserir_fim na custódia e no arquivo
        self.remocoes_lista = 0  # remover_fim na custódia e no arquivo
        self.devolucoes_frente = 0  # itens devolvidos à frente da fila pelo desfazer

    def esperada(self):
        return _esperada(self.lista, self.alvo)

    def vitoria(self):
        """Custódia igual ao alvo e tudo processado: fila e pilha vazias (design §9)."""
        return (self.fila.vazia() and self.pilha.vazia()
                and tuple(self.lista.iterar()) == self.alvo)

    def confirmacao(self):
        """(id_lote, evidencias, alvo, lista_final) depois da vitória; antes, None (porta P41)."""
        if not self.vitoria():
            return None
        return self.id_lote, self.evidencias, self.alvo, tuple(self.lista.iterar())

    def copia(self):
        """Estruturas novas com o mesmo conteúdo: o solver mexe na cópia. O(n)."""
        nova = copy.copy(self)
        nova.fila, nova.pilha = self.fila.copia(), self.pilha.copia()
        nova.lista, nova.arquivo = self.lista.copia(), self.arquivo.copia()
        return nova


class Fase2:
    """A Fase 2 no contrato de fase (design §3.2). `carregar_custodia` monta a do jogo."""

    dominancia_manual = False  # só as fases de mapa avisam "JÁ EXPLORADO"
    respostas_ocultas = False
    _partida = None  # o estado de onde a dica parte; sem ele, o começo

    def __init__(self, *, evidencias, alvo, capacidade, id_lote, nome=""):
        _conferir(evidencias, alvo, capacidade)
        self.evidencias = tuple(evidencias)
        self.alvo = tuple(alvo)
        self.capacidade = capacidade
        self.id_lote = id_lote
        self.titulo = nome

    def estado_inicial(self):
        if self._partida is not None:
            return self._partida.copia()
        return Custodia(self.evidencias, self.alvo, self.capacidade, self.id_lote)

    def acoes_candidatas(self, estado):
        return [{"tipo": tipo} for tipo in CAMINHOS]

    def validar(self, estado, acao):
        """(ok, motivo), sem mudar nada e sem lançar erro por uma jogada inválida."""
        tipo = acao.get("tipo")
        if tipo == "ACEITAR":
            return pode_aceitar(estado.fila, estado.lista, estado.alvo)
        if tipo == "GUARDAR":
            return pode_guardar(estado.fila, estado.pilha, estado.capacidade)
        if tipo == "ARQUIVAR":
            return pode_arquivar(estado.fila, estado.alvo)
        if tipo == "RETIRAR":
            return pode_retirar(estado.pilha, estado.lista, estado.alvo)
        return False, MENSAGENS["acao_desconhecida"].format(tipo=tipo)

    def aplicar(self, estado, acao, ao_evento=None):
        """Move um item e devolve (estado, (ação, item, origem, destino)), o registro de desfazer.

        A regra é conferida antes de tirar o item da origem (P2): uma recusa lança
        `ErroTransferencia` sem ter mudado nada. O(1) além da regra.
        """
        ok, motivo = self.validar(estado, acao)
        if not ok:
            raise ErroTransferencia(motivo)
        tipo = acao["tipo"]
        origem, destino = CAMINHOS[tipo]
        item = estado.fila.desenfileirar() if origem == "fila" else estado.pilha.desempilhar()
        if destino == "pilha":
            estado.pilha.empilhar(item)
        else:
            getattr(estado, destino).inserir_fim(item)  # a custódia ou o arquivo
            estado.insercoes_lista += 1
        _emitir(ao_evento, item, origem, destino)
        return estado, (tipo, item, origem, destino)

    def desfazer(self, estado, registro, ao_evento=None):
        """A operação inversa da transferência mais recente (DEC-05, porta P37). O(1).

        O item sai do destino pela ponta em que entrou e volta à origem: ao topo da pilha, ou à
        FRENTE da fila, para a ordem de chegada ficar como era (no fim, ficaria errada).
        Pré-condição: `registro` é o último que `aplicar` devolveu e que ainda não foi desfeito.
        """
        _, item, origem, destino = registro
        if destino == "pilha":
            estado.pilha.desempilhar()
        else:
            getattr(estado, destino).remover_fim()
            estado.remocoes_lista += 1
        if origem == "fila":
            estado.fila.devolver_frente(item)
            estado.devolucoes_frente += 1
        else:
            estado.pilha.empilhar(item)
        _emitir(ao_evento, item, destino, origem)
        return estado

    def objetivo(self, estado):
        return estado.vitoria()

    def sem_jogadas(self, estado):
        """Nenhuma transferência vale e a fase não foi vencida (design §6.1)."""
        return not self.objetivo(estado) and not any(
            self.validar(estado, acao)[0] for acao in self.acoes_candidatas(estado))

    def aviso(self, estado):
        """O aviso da sessão depois de uma jogada aceita: não sobrou transferência válida."""
        return MENSAGENS["sem_jogadas"] if self.sem_jogadas(estado) else None

    def selo(self, sessao):
        return 2  # quem chama é a partida da Fase 2: a dica e o solver não têm sessão

    def dica(self, estado):
        """(True, "há solução") ou (False, "sem saída"): BFS a partir de `estado`, com as regras.

        A busca aplica as transferências em cópias, sem observador: o jogo não muda e nada entra no
        histórico. Visita no máximo os estados alcançáveis (32 com capacidade 3), 4 ações cada.
        """
        if bfs(self._a_partir_de(estado))["sucesso"]:
            return True, MENSAGENS["ha_solucao"]
        return False, MENSAGENS["sem_saida"]

    def _a_partir_de(self, estado):
        """A mesma fase, começando em `estado`: o problema que a dica resolve."""
        fase = copy.copy(self)
        fase._partida = estado
        return fase

    def copiar(self, estado):
        """O solver aplica cada ação numa cópia, para o estado de origem não mudar."""
        return estado.copia()

    def chave(self, estado):
        """(itens já tirados da fila, pilha da base ao topo, tamanho da custódia) (porta P39).

        Isso determina as quatro estruturas: a fila é o resto das evidências, a custódia é o começo
        do alvo e o arquivo, os tirados que não estão em nenhuma das duas. O(n).
        """
        desenfileirados = len(estado.evidencias) - estado.fila.tamanho()
        return desenfileirados, tuple(estado.pilha.iterar())[::-1], estado.lista.tamanho()

    def estado_da_chave(self, chave):
        """O estado de uma chave, para o solver mostrar a ordem de visita. O(n)."""
        desenfileirados, pilha, na_custodia = chave
        estado = Custodia(self.evidencias, self.alvo, self.capacidade, self.id_lote)
        for _ in range(desenfileirados):
            estado.fila.desenfileirar()
        for item in pilha:
            estado.pilha.empilhar(item)
        for item in self.alvo[:na_custodia]:
            estado.lista.inserir_fim(item)
        for item in self.evidencias[:desenfileirados]:
            if item not in pilha and item not in self.alvo[:na_custodia]:
                estado.arquivo.inserir_fim(item)
        return estado

    def rotulo(self, estado):
        """A chave do estado em texto: (desenfileirados,[pilha da base ao topo],custódia)."""
        desenfileirados, pilha, na_custodia = self.chave(estado)
        return f"({desenfileirados},[{' '.join(pilha)}],{na_custodia})"

    def rotulo_da_acao(self, estado, acao):
        """A transferência com o item que ela move a partir de `estado`, como GUARDAR(item)."""
        tipo = acao["tipo"]
        origem, _ = CAMINHOS[tipo]
        item = estado.fila.frente() if origem == "fila" else estado.pilha.topo()
        return f"{tipo}({item})"


def _emitir(ao_evento, item, de, para):
    """O evento `transferir` do design §11.5 (AD-005), para a tela animar."""
    if ao_evento is not None:
        ao_evento({"t": "transferir", "item": item, "de": de, "para": para,
                   "frente": PONTA[para] == "frente", "sai": PONTA[de], "entra": PONTA[para]})


def carregar_custodia(fonte=None):
    """A Fase 2 do arquivo do jogo, de outro caminho ou de um dicionário; tudo ou nada."""
    if isinstance(fonte, dict):
        dados = fonte
    else:
        dados = _ler(ARQUIVO_CUSTODIA if fonte is None else Path(fonte))
    for campo in OBRIGATORIOS:
        if campo not in dados:
            raise ErroCustodia(MENSAGENS["campo_ausente"].format(campo=campo))
    return Fase2(evidencias=dados["evidencias"], alvo=dados["alvo"],
                 capacidade=dados["capacidade"], id_lote=dados["id"], nome=dados.get("nome", ""))


def _ler(caminho):
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError) as erro:
        raise ErroCustodia(MENSAGENS["ilegivel"].format(detalhe=erro)) from erro
    if not isinstance(dados, dict):
        raise ErroCustodia(MENSAGENS["mal_formada"].format(detalhe="o arquivo não é um objeto"))
    return dados


def _conferir(evidencias, alvo, capacidade):
    """Evidências, alvo e capacidade, nesta ordem; o primeiro defeito lança `ErroCustodia`."""
    _conferir_textos("evidencias", evidencias)
    if not evidencias:
        raise ErroCustodia(MENSAGENS["evidencias_vazias"])
    repetida = _primeiro_repetido(evidencias)
    if repetida is not None:
        raise ErroCustodia(MENSAGENS["evidencia_repetida"].format(id=repetida))
    _conferir_textos("alvo", alvo)
    repetida = _primeiro_repetido(alvo)
    if repetida is not None:
        raise ErroCustodia(MENSAGENS["alvo_repetido"].format(id=repetida))
    for item in alvo:
        if item not in evidencias:
            raise ErroCustodia(MENSAGENS["alvo_inexistente"].format(id=item))
    if type(capacidade) is not int or capacidade < 1:  # type, e não isinstance: True não serve
        raise ErroCustodia(MENSAGENS["capacidade_invalida"].format(valor=capacidade))


def _conferir_textos(campo, itens):
    """A tela só sabe mostrar uma lista de textos: outra coisa é arquivo mal formado."""
    if not isinstance(itens, (list, tuple)) or not all(isinstance(item, str) for item in itens):
        detalhe = f"{campo} deve ser uma lista de textos"
        raise ErroCustodia(MENSAGENS["mal_formada"].format(detalhe=detalhe))


def _primeiro_repetido(itens):
    """O primeiro item que reaparece, ou None. O(n²), com n de poucas evidências."""
    for posicao, item in enumerate(itens):
        if item in itens[:posicao]:
            return item
    return None
