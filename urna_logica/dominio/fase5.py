"""Fase 5, A Auditoria Final: o lote e tudo o que se deriva dele (design §10).

A sessão passa por etapas: lote → ordenação (com a regra da Fase 1) → custódia (as regras da
Fase 2) → rota em S3 (as regras da Fase 3) → relatório. Nada da cadeia está escrito aqui: as
evidências são os registros DIVERGENTE do lote, pela chave total, e a cadeia são as evidências de
seção hospedada em S3, ordenadas por (horário, id) com o Merge Sort do projeto.
"""

from typing import NamedTuple

from urna_logica.algoritmos.ordenacao import comparador, conservado, merge_sort, ordenar
from urna_logica.dominio import fase1 as dominio_fase1
from urna_logica.dominio import fase2 as dominio_fase2
from urna_logica.dominio.mapa import DADOS, carregar_cenario, ler_cenario, validar_rota
from urna_logica.dominio.registro import (CABECALHO, CHAVE_TOTAL, ErroCarga, IdRepetido,
                                          Registro, ler_linhas, validar_linhas)
from urna_logica.dominio.sessao import MENSAGENS as MENSAGENS_SESSAO
from urna_logica.dominio.sessao import Resposta, SessaoManual

ARQUIVO_LOTES = DADOS / "lotes_fase5.csv"
CABECALHO_LOTES = f"lote,{CABECALHO}"
LOTE_PADRAO = "Verídia-Centro"  # o do `resolver s3` e das comparações entre as buscas
CAPACIDADE = 3  # da pilha temporária na custódia, como na Fase 2
EVIDENCIAS_ESPERADAS = 6
# Os sete itens do relatório de encerramento, na ordem do design §10.5.
ITENS = ("lote aceito", "lote na ordem de auditoria e conservado", "evidências derivadas = 6",
         "cadeia derivada pela regra", "confirmação de custódia", "lista de custódia = cadeia",
         "rota")
ACOES_DA_ETAPA = {"LOTE": ("SELECIONAR",), "ORDENACAO": ("ORDENAR",),
                  "CUSTODIA": tuple(dominio_fase2.CAMINHOS), "ROTA": ("MOVER",)}
NOMES_DAS_ETAPAS = {"LOTE": "lote", "ORDENACAO": "ordenação", "CUSTODIA": "custódia",
                    "ROTA": "rota", "ENCERRADA": "relatório"}

MENSAGENS = {
    "lote_desconhecido": "lote desconhecido: {nome}",
    "sem_evidencias": "lote sem registro DIVERGENTE",
    "nao_conserva": "vetor não conserva o lote",
    "fora_da_etapa": "ação fora da etapa: {tipo} (etapa atual: {etapa})",
    "titulo": "Fase 5 — A Auditoria Final",
    "abertura": ("Os quatro selos das fases anteriores foram recuperados.\n"
                 "Agora é preciso reconstruir a trilha completa, conferir as evidências e "
                 "demonstrar que o resultado do jogo decorre das regras e não de uma resposta "
                 "pré-programada."),
    "consistente": "consistente",
    "inconsistente": "inconsistente",
    "sucesso": "Auditoria consistente: a trilha foi refeita pelas regras. Selo 5 recuperado.",
    "pendente": "Auditoria inconsistente: o selo 5 fica pendente.",
    "travada": "Fase 5 travada: {faltantes}",
    "id_repetido_barra": "Um id repetido barra o lote.",
    # O que sustenta cada item certo do relatório (a tela mostra abaixo do nome dele)
    "detalhe_lote": "{lote}, sem id repetido",
    "detalhe_ordem": "{n} registros por zona, seção e horário",
    "detalhe_evidencias": "{primeira} a {ultima}, os registros DIVERGENTE",
    "detalhe_cadeia": "{cadeia}: seções do mapa, por horário",
    "detalhe_confirmacao": "emitida nesta sessão para {lote}",
    "detalhe_lista": "{lista}",
    "detalhe_rota": "refeita pelas regras: {movimentos} movimentos",
    # Motivos dos itens do relatório
    "poucas_evidencias": "evidências derivadas: {n} (esperado: {esperadas})",
    "outras_evidencias": "evidências diferentes das derivadas do lote",
    "cadeia_diferente": "cadeia {entregue} ≠ derivada {derivada}",
    "sem_confirmacao": "sem confirmação de custódia",
    "outro_lote": "confirmação de outro lote: {lote} (esperado: {esperado})",
    "confirmacao_diferente": "confirmação com {campo} diferente do derivado: {valor}",
    "falta_na_lista": "lista de custódia ≠ cadeia: falta {faltam}",
    "faltam_na_lista": "lista de custódia ≠ cadeia: faltam {faltam}",
    "lista_diferente": "lista de custódia ≠ cadeia: {lista} (esperado: {cadeia})",
    "movimento": "movimento {movimento}: {motivo}",
}


class Lote(NamedTuple):
    nome: str
    registros: tuple  # como no arquivo; um id repetido só é recusado na escolha do lote


class Conferencia(NamedTuple):
    """O relatório de encerramento: (item, certo, motivo) dos 7 itens e o veredito."""

    itens: tuple
    consistente: bool


class Evidencia(NamedTuple):
    rotulo: str  # "E1", "E2"...
    registro: Registro
    local: str  # o vértice de S3 que hospeda a seção, ou None: vai para o arquivo


def carregar_lotes(caminho=None):
    """Os lotes do arquivo por nome, na ordem em que aparecem; o formato é conferido. O(n)."""
    linhas = ler_linhas(ARQUIVO_LOTES if caminho is None else caminho)
    if not linhas or linhas[0][1] != CABECALHO_LOTES.split(","):
        raise ErroCarga(f"cabeçalho esperado: {CABECALHO_LOTES}")
    registros_por_lote = {}
    for numero, (nome, *campos) in linhas[1:]:
        registro = validar_linhas([(numero, campos)])[0]  # uma linha por vez: só o formato
        registros_por_lote.setdefault(nome, []).append(registro)
    return {nome: Lote(nome, tuple(registros)) for nome, registros in registros_por_lote.items()}


def registros_validos(lote):
    """Os registros do lote, com o validador da Fase 1: um id repetido recusa o lote (DEC-14)."""
    return validar_linhas([(linha, list(campos))
                           for linha, campos in enumerate(lote.registros, start=2)])


def motivo_da_auditoria(originais, vetor):
    """Por que o vetor não serve (não conserva o lote ou está fora da ordem), ou None. O(n log n)."""
    if not conservado(originais, vetor):
        return MENSAGENS["nao_conserva"]
    erro = dominio_fase1.diagnosticar(vetor)
    return None if erro is None else erro["mensagem"]


def hospedagem():
    """Seção -> local de S3, pelos campos "secao" dos vértices do cenário (design §10.2)."""
    return {vertice["secao"]: vertice["id"]
            for vertice in ler_cenario("s3")["vertices"] if vertice.get("secao")}


def derivar_evidencias(registros):
    """Os DIVERGENTE do lote, rotulados E1, E2... na ordem da chave total (sem empates). O(n log n).

    Os rótulos não dependem do algoritmo com que o jogador ordenou o lote (DEC-10).
    """
    divergentes = [registro for registro in registros if registro.status == "DIVERGENTE"]
    merge_sort(divergentes, comparador(CHAVE_TOTAL))
    locais = hospedagem()
    return tuple(Evidencia(f"E{numero}", registro, locais.get(registro.secao))
                 for numero, registro in enumerate(divergentes, start=1))


def derivar_cadeia(evidencias):
    """(rótulos, locais) das evidências hospedadas em S3, por (horário, id_registro). O(n log n)."""
    na_cadeia = [evidencia for evidencia in evidencias if evidencia.local is not None]
    comparar = comparador(("timestamp", "id_registro"))
    merge_sort(na_cadeia, lambda a, b: comparar(a.registro, b.registro))
    return (tuple(evidencia.rotulo for evidencia in na_cadeia),
            tuple(evidencia.local for evidencia in na_cadeia))


def montar_s3(cadeia, locais, energia_inicial=None):
    """S3 com a cadeia dada: o arquivo grava a cadeia vazia e quem a põe é a derivação (AD-009)."""
    dados = {**ler_cenario("s3"), "cadeia": list(cadeia),
             "locais_cadeia": dict(zip(cadeia, locais))}
    return carregar_cenario(dados, energia_inicial)


def cenario_s3(registros=None, energia_inicial=None):
    """S3 derivado dos registros; sem eles, do lote "Verídia-Centro"."""
    if registros is None:
        registros = registros_validos(carregar_lotes()[LOTE_PADRAO])
    return montar_s3(*derivar_cadeia(derivar_evidencias(registros)), energia_inicial)


def conferir(lote, vetor, evidencias, cadeia, confirmacao, rota):
    """Os 7 itens do relatório, cada um conferido contra o que se deriva do próprio lote.

    O veredito é "consistente" se e só se os 7 estão certos (design §10.5): um lote, uma custódia
    ou uma rota adulterados derrubam o item correspondente.
    """
    derivadas = derivar_evidencias(lote.registros)
    derivada, locais = derivar_cadeia(derivadas)
    motivos = (
        _motivo_do_lote(lote),
        motivo_da_auditoria(lote.registros, vetor),
        _motivo_das_evidencias(derivadas, evidencias),
        _motivo_da_cadeia(cadeia, derivada),
        _motivo_da_confirmacao(lote.nome, derivadas, derivada, confirmacao),
        _motivo_da_lista(confirmacao, derivada),
        _motivo_da_rota(derivada, locais, rota),
    )
    itens = tuple((item, motivo is None, motivo or "") for item, motivo in zip(ITENS, motivos))
    return Conferencia(itens, all(certo for _, certo, _ in itens))


def _motivo_do_lote(lote):
    try:
        registros_validos(lote)
    except ErroCarga as erro:
        return str(erro)
    return None


def _motivo_das_evidencias(derivadas, evidencias):
    if len(derivadas) != EVIDENCIAS_ESPERADAS:
        return MENSAGENS["poucas_evidencias"].format(n=len(derivadas),
                                                     esperadas=EVIDENCIAS_ESPERADAS)
    return None if tuple(evidencias) == derivadas else MENSAGENS["outras_evidencias"]


def _motivo_da_cadeia(cadeia, derivada):
    if tuple(cadeia) == derivada:
        return None
    return MENSAGENS["cadeia_diferente"].format(entregue=", ".join(cadeia),
                                                derivada=", ".join(derivada))


def _motivo_da_confirmacao(nome_do_lote, derivadas, cadeia, confirmacao):
    """O id do lote, as evidências e o alvo que a própria custódia confirmou."""
    if confirmacao is None:
        return MENSAGENS["sem_confirmacao"]
    lote, evidencias, alvo, _ = confirmacao
    if lote != nome_do_lote:
        return MENSAGENS["outro_lote"].format(lote=lote, esperado=nome_do_lote)
    rotulos = tuple(evidencia.rotulo for evidencia in derivadas)
    for campo, entregue, esperado in (("evidências", evidencias, rotulos), ("alvo", alvo, cadeia)):
        if tuple(entregue) != esperado:
            return MENSAGENS["confirmacao_diferente"].format(campo=campo,
                                                             valor=", ".join(entregue))
    return None


def _motivo_da_lista(confirmacao, cadeia):
    if confirmacao is None:
        return MENSAGENS["sem_confirmacao"]
    lista = tuple(confirmacao[3])
    if lista == cadeia:
        return None
    faltam = [rotulo for rotulo in cadeia if rotulo not in lista]
    if not faltam:
        return MENSAGENS["lista_diferente"].format(lista=", ".join(lista),
                                                   cadeia=", ".join(cadeia))
    modelo = "falta_na_lista" if len(faltam) == 1 else "faltam_na_lista"
    return MENSAGENS[modelo].format(faltam=", ".join(faltam))


def _motivo_da_rota(cadeia, locais, rota):
    """Refaz a rota com as regras em S3 e a cadeia derivada: portas, ordem dos locais e energia."""
    ok, movimento, motivo, _ = validar_rota(montar_s3(cadeia, locais), rota)
    if ok:
        return None
    if movimento is None:
        return motivo
    return MENSAGENS["movimento"].format(movimento=movimento, motivo=motivo)


class SessaoFase5:
    """Uma auditoria: a etapa atual e o que as anteriores produziram.

    A custódia e a rota são partidas manuais (`SessaoManual`) com as regras da Fase 2 e do mapa,
    sem progresso: só o encerramento consistente concede o selo 5. Como na `SessaoManual`,
    `ao_registrar(acao, resultado)` é chamado em toda jogada, desfazer e reinício (porta P22).
    `caminho_lotes` troca o arquivo de lotes; o do jogo é `ARQUIVO_LOTES`.
    """

    def __init__(self, progresso=None, ao_registrar=None, caminho_lotes=None):
        self.progresso = progresso
        self.ao_registrar = ao_registrar
        self.lotes = carregar_lotes(caminho_lotes)
        self._comecar()

    def _comecar(self):
        self.etapa = "LOTE"
        self.lote = None  # o `Lote` escolhido
        self.registros = None  # os registros dele, já validados
        self.ordenacao = None  # a última ordenação tentada
        self.evidencias = None
        self.cadeia = None
        self.locais = None
        self.sessao_custodia = None
        self.confirmacao = None  # a própria custódia a emite ao vencer
        self.sessao_rota = None
        self.relatorio = None  # a `Conferencia` do encerramento
        self.concluida = False

    @property
    def estado(self):
        """O que a interface mostra, na forma da porta P49."""
        return {
            "etapa": self.etapa,
            "lotes": list(self.lotes),
            "lote": None if self.lote is None else {"nome": self.lote.nome,
                                                    "registros": list(self.registros)},
            "ordenacao": None if self.ordenacao is None else dict(self.ordenacao),
            "evidencias": None if self.evidencias is None else
                          [_evidencia_no_estado(evidencia) for evidencia in self.evidencias],
            "cadeia": None if self.cadeia is None else list(self.cadeia),
            "locais": None if self.locais is None else list(self.locais),
            "custodia": self._custodia_no_estado(),
            "rota": self._rota_no_estado(),
            "relatorio": None if self.relatorio is None else {
                "itens": [{"item": item, "ok": certo, "motivo": motivo}
                          for item, certo, motivo in self.relatorio.itens],
                "consistente": self.relatorio.consistente},
            "historico": self._historico(),
            "concluida": self.concluida,
        }

    def jogar(self, acao, ao_evento=None):
        return self._registrar(acao, self._tentar(acao, ao_evento))

    def _tentar(self, acao, ao_evento):
        tipo = acao.get("tipo")
        if self.concluida:
            return _bloqueada(MENSAGENS_SESSAO["fase_concluida"])
        if tipo not in ACOES_DA_ETAPA.get(self.etapa, ()):
            return _bloqueada(MENSAGENS["fora_da_etapa"].format(
                tipo=tipo, etapa=NOMES_DAS_ETAPAS[self.etapa]))
        if tipo == "SELECIONAR":
            return self._selecionar(acao.get("lote"))
        if tipo == "ORDENAR":
            return self._ordenar(acao.get("algoritmo"), acao.get("criterio"), ao_evento)
        if tipo == "MOVER":
            return self._mover(acao, ao_evento)
        return self._transferir(acao, ao_evento)

    def desfazer(self, ao_evento=None):
        """Desfaz a última ação da custódia ou da rota; nunca volta de etapa."""
        partida = {"CUSTODIA": self.sessao_custodia, "ROTA": self.sessao_rota}.get(self.etapa)
        if self.concluida:
            resposta = _bloqueada(MENSAGENS_SESSAO["fase_concluida"])
        elif partida is None:
            resposta = _bloqueada(MENSAGENS_SESSAO["nada_a_desfazer"])
        else:
            resposta = partida.desfazer(ao_evento)
        return self._registrar({"tipo": "DESFAZER"}, resposta)

    def rota_percorrida(self):
        """Os locais da rota em S3, do início até onde a ficha está."""
        return [self.sessao_rota.fase.inicio, *self.sessao_rota.trilha.iterar()]

    def reiniciar(self):
        """Volta à escolha do lote; os selos ficam."""
        self._comecar()
        return self._registrar({"tipo": "REINICIAR"}, Resposta("ACEITO", None, None))

    def saidas(self):
        """(ação, ok, motivo) das ações da etapa atual, como `jogar` responderia agora. Na
        ordenação o algoritmo e o critério são escolhas do jogador, então só há ORDENAR."""
        if self.etapa == "LOTE":
            motivos = ((nome, self._motivo_da_escolha(nome)) for nome in self.lotes)
            return [({"tipo": "SELECIONAR", "lote": nome}, motivo is None, motivo)
                    for nome, motivo in motivos]
        if self.etapa == "ORDENACAO":
            return [({"tipo": "ORDENAR"}, True, None)]
        if self.etapa == "CUSTODIA":
            return self.sessao_custodia.saidas()
        return self.sessao_rota.saidas() if self.etapa == "ROTA" else []

    def manchetes_dos_lotes(self):
        """Nome -> manchete dos lotes que um id repetido barra."""
        manchetes = {}
        for nome, lote in self.lotes.items():
            try:
                registros_validos(lote)
            except IdRepetido:
                manchetes[nome] = MENSAGENS["id_repetido_barra"]
            except ErroCarga:
                pass
        return manchetes

    def detalhes(self):
        """O que sustenta cada um dos 7 itens, na ordem de `ITENS`; só depois do relatório."""
        rotulos = [evidencia.rotulo for evidencia in self.evidencias]
        valores = {"lote": self.lote.nome, "n": len(self.registros),
                   "primeira": rotulos[0], "ultima": rotulos[-1],
                   "cadeia": ", ".join(self.cadeia),
                   "lista": " ⇄ ".join(self.confirmacao[3]),
                   "movimentos": len(self.rota_percorrida()) - 1}
        return tuple(MENSAGENS[f"detalhe_{chave}"].format(**valores) for chave in
                     ("lote", "ordem", "evidencias", "cadeia", "confirmacao", "lista", "rota"))

    def _motivo_da_escolha(self, nome):
        """Por que o lote não pode ser escolhido, ou None."""
        if nome not in self.lotes:
            return MENSAGENS["lote_desconhecido"].format(nome=nome)
        try:
            registros = registros_validos(self.lotes[nome])
        except ErroCarga as erro:
            return str(erro)
        if not any(registro.status == "DIVERGENTE" for registro in registros):
            return MENSAGENS["sem_evidencias"]
        return None

    def _selecionar(self, nome):
        motivo = self._motivo_da_escolha(nome)
        if motivo is not None:
            return _bloqueada(motivo)
        self.lote = self.lotes[nome]
        self.registros = registros_validos(self.lote)
        self.etapa = "ORDENACAO"
        return Resposta("ACEITO", None, None)

    def _ordenar(self, algoritmo, criterio, ao_evento):
        """Ordena uma cópia do lote; só a ordem de auditoria leva à custódia."""
        if algoritmo not in dominio_fase1.NOMES_DOS_ALGORITMOS:
            return _bloqueada(dominio_fase1.MENSAGENS["algoritmo_desconhecido"].format(
                nome=algoritmo))
        motivo = dominio_fase1.motivo_do_criterio(criterio)
        if motivo is not None:
            return _bloqueada(motivo)
        vetor = list(self.registros)
        ordenar(vetor, criterio, algoritmo, ao_evento=ao_evento)
        erro = dominio_fase1.diagnosticar(vetor)
        self.ordenacao = {"algoritmo": algoritmo, "criterio": list(criterio), "vetor": vetor,
                          "primeiro_erro": None if erro is None else erro["posicao"],
                          "conservado": conservado(self.registros, vetor)}
        motivo = motivo_da_auditoria(self.registros, vetor)
        if motivo is not None:
            return _bloqueada(motivo)
        self.evidencias = derivar_evidencias(self.registros)
        self.cadeia, self.locais = derivar_cadeia(self.evidencias)
        custodia = dominio_fase2.Fase2(
            evidencias=[evidencia.rotulo for evidencia in self.evidencias], alvo=self.cadeia,
            capacidade=CAPACIDADE, id_lote=self.lote.nome)
        self.sessao_custodia = SessaoManual(custodia)
        self.etapa = "CUSTODIA"
        return Resposta("ACEITO", None, None)

    def _transferir(self, acao, ao_evento):
        """Uma transferência da custódia; vencida, a rota em S3 começa."""
        resposta = self.sessao_custodia.jogar(acao, ao_evento)
        if resposta.resultado != "OBJETIVO":
            return resposta
        self.confirmacao = self.sessao_custodia.estado.confirmacao()
        self.sessao_rota = SessaoManual(montar_s3(self.cadeia, self.locais))
        self.etapa = "ROTA"
        return Resposta("ACEITO", None, None)

    def _mover(self, acao, ao_evento):
        resposta = self.sessao_rota.jogar(acao, ao_evento)
        if resposta.resultado == "OBJETIVO":
            self._encerrar(ao_evento)
        return resposta

    def _encerrar(self, ao_evento):
        """Emite o relatório; só o consistente concede o selo 5 e abre o Cofre."""
        self.relatorio = conferir(self.lote, self.ordenacao["vetor"], self.evidencias, self.cadeia,
                                  self.confirmacao, self.rota_percorrida())
        self.etapa, self.concluida = "ENCERRADA", True
        if not self.relatorio.consistente or self.progresso is None:
            return
        if self.progresso.conceder(5) and ao_evento is not None:
            ao_evento({"t": "selo", "i": 5})
            if self.progresso.cofre_aberto():
                ao_evento({"t": "cofre", "aberto": True})

    def _registrar(self, acao, resposta):
        if self.ao_registrar is not None:
            self.ao_registrar(acao, resposta.resultado)
        return resposta

    def _custodia_no_estado(self):
        if self.sessao_custodia is None:
            return None
        custodia = self.sessao_custodia.estado
        return {"fila": list(custodia.fila.iterar()), "pilha": list(custodia.pilha.iterar()),
                "lista": list(custodia.lista.iterar()),
                "arquivo": list(custodia.arquivo.iterar()), "capacidade": custodia.capacidade,
                "alvo": list(custodia.alvo), "esperada": custodia.esperada()}

    def _rota_no_estado(self):
        if self.sessao_rota is None:
            return None
        ficha = self.sessao_rota.estado
        return {"posicao": ficha.pos, "pistas": list(ficha.pistas), "portas": list(ficha.portas),
                "energia": ficha.energia, "k": ficha.k,
                "trilha": list(self.sessao_rota.trilha.iterar()),
                "alcancadas": list(self.cadeia[:ficha.k]), "faltam": list(self.cadeia[ficha.k:])}

    def _historico(self):
        """O que o desfazer ainda pode voltar na etapa atual, do mais recente ao mais antigo."""
        if self.etapa == "CUSTODIA":
            return [{"tipo": tipo, "item": item}
                    for tipo, item, _, _ in self.sessao_custodia.historico.iterar()]
        if self.sessao_rota is None:
            return []
        return [{"tipo": "MOVER", "destino": destino}
                for destino in self.sessao_rota.trilha.iterar_reverso()]


def _evidencia_no_estado(evidencia):
    registro = evidencia.registro
    return {"rotulo": evidencia.rotulo, "id_registro": registro.id_registro,
            "zona": registro.zona, "secao": registro.secao, "timestamp": registro.timestamp,
            "local": evidencia.local}


def _bloqueada(motivo):
    return Resposta("BLOQUEADO", motivo, None)
