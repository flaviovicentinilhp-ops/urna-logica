"""Fase 1, O Arquivo Embaralhado: as regras no contrato de fase (design §3.2 e §5).

O estado é imutável: cada ação devolve um estado novo, e quem muda o vetor (ordenar e
reembaralhar) trabalha numa cópia. Assim o registro de desfazer é só o vetor, a semente e o placar
de antes, e uma ação recusada não deixa rastro. Sucesso é a regra de auditoria, nunca o critério
que o jogador escolheu.
"""

import time
from typing import NamedTuple

from urna_logica.algoritmos.embaralhamento import embaralhar
from urna_logica.algoritmos.ordenacao import (ALGORITMOS, Contadores, comparar_valores,
                                              conservado, merge_sort, ordenar, primeiro_erro)
from urna_logica.dominio.registro import (ARQUIVO_FASE1, REGRA_AUDITORIA, Registro,
                                          carregar_registros)
from urna_logica.dominio.sessao import MENSAGENS as MENSAGENS_SESSAO

SEMENTE_INICIAL = 2026
MAXIMO_DE_CAMPOS = 4
NOMES_DOS_ALGORITMOS = tuple(ALGORITMOS)  # bubble, merge e quick, nessa ordem

MENSAGENS = {
    "abertura": ("Alerta: o arquivo de registros chegou fora de ordem. A sequência original foi "
                 "perdida. Antes de investigar, precisamos organizar os dados sem perder nenhum "
                 "registro."),
    "regra": ("A auditoria só aceita o lote quando os registros estiverem ordenados por zona, "
              "depois por seção e, em caso de empate, por horário."),
    "sucesso": ("Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. "
                "Selo 1 recuperado."),
    "condicao_do_selo": ("deixe o lote na ordem de auditoria (zona, seção, horário) e conservado, "
                         "isto é, sem perder nem duplicar registro; depois valide"),
    "fora_de_ordem": "{antes} ({valores_antes}) antes de {depois} ({valores_depois}): {rotulo}",
    "conservacao": "registros perdidos ou duplicados: {ids}",
    "criterio_vazio": "critério vazio",
    "criterio_longo": "critério com mais de 4 campos",
    "campo_desconhecido": "campo desconhecido: {campo}",
    "campo_repetido": "campo repetido: {campo}",
    "algoritmo_desconhecido": "algoritmo desconhecido: {nome} (use bubble, merge ou quick)",
    "sem_criterio": "escolha o critério antes de ordenar",
    "sem_algoritmo": "escolha o algoritmo antes de ordenar",
    "sem_criterio_para_comparar": "escolha o critério antes de comparar",
    "semente_invalida": "semente deve ser um inteiro maior ou igual a 0",
    "fase_concluida": MENSAGENS_SESSAO["fase_concluida"],
    "acao_desconhecida": "ação desconhecida: {tipo}",
}
# Como cada campo da regra de auditoria aparece para o jogador.
ROTULOS = {"zona": "zona", "secao": "seção", "timestamp": "horário"}


class EstadoFase1(NamedTuple):
    """Tudo o que a tela mostra (porta P33)."""

    vetor: list  # os registros na ordem atual
    seed: int  # a semente do último embaralhamento
    criterio: tuple  # campos em ordem de prioridade, ou None
    algoritmo: str  # "bubble", "merge", "quick" ou None
    ultima_ordenacao: dict  # {"comparacoes", "movimentacoes", "tempo_ms"} ou None
    ultima_comparacao: list  # um placar por algoritmo, ou None
    concluida: bool


class RegistroDesfazer(NamedTuple):
    """O que um ORDENAR ou um REEMBARALHAR mudou: os valores de antes (DEC-05)."""

    acao: dict
    vetor: list
    seed: int
    ultima_ordenacao: dict


class Fase1:
    """A Fase 1 no contrato de fase; `caminho` é o CSV (por padrão, o do pacote)."""

    dominancia_manual = False  # só as fases de mapa avisam "JÁ EXPLORADO"
    respostas_ocultas = False

    def __init__(self, caminho=None):
        self.caminho = ARQUIVO_FASE1 if caminho is None else caminho
        self._arquivo = None

    def registros(self):
        """Os registros na ordem do arquivo, lidos na primeira vez; um defeito lança ErroCarga."""
        if self._arquivo is None:
            self._arquivo = carregar_registros(self.caminho)
        return self._arquivo

    def estado_inicial(self):
        vetor = embaralhar(list(self.registros()), SEMENTE_INICIAL)
        return EstadoFase1(vetor, SEMENTE_INICIAL, None, None, None, None, False)

    def acoes_candidatas(self, estado):
        return [{"tipo": "ORDENAR"}, {"tipo": "VALIDAR"}, {"tipo": "COMPARAR_ALGORITMOS"}]

    def validar(self, estado, acao):
        """(ok, motivo); nunca lança erro por uma jogada inválida."""
        motivo = self._motivo_da_recusa(estado, acao)
        return motivo is None, motivo

    def _motivo_da_recusa(self, estado, acao):
        if estado.concluida:
            return MENSAGENS["fase_concluida"]
        tipo = acao.get("tipo")
        if tipo == "ESCOLHER_CRITERIO":
            return motivo_do_criterio(acao.get("campos"))
        if tipo == "ESCOLHER_ALGORITMO":
            nome = acao.get("algoritmo")
            if nome in NOMES_DOS_ALGORITMOS:
                return None
            return MENSAGENS["algoritmo_desconhecido"].format(nome=nome)
        if tipo == "ORDENAR":
            if estado.criterio is None:
                return MENSAGENS["sem_criterio"]
            return MENSAGENS["sem_algoritmo"] if estado.algoritmo is None else None
        if tipo == "COMPARAR_ALGORITMOS":
            return MENSAGENS["sem_criterio_para_comparar"] if estado.criterio is None else None
        if tipo == "VALIDAR":
            return self._motivo_da_auditoria(estado.vetor)
        if tipo == "REEMBARALHAR":
            seed = acao.get("seed")
            if type(seed) is int and seed >= 0:  # type, e não isinstance: True não é semente
                return None
            return MENSAGENS["semente_invalida"]
        return MENSAGENS["acao_desconhecida"].format(tipo=tipo)

    def _motivo_da_auditoria(self, vetor):
        """Nenhum registro perdido ou duplicado e, depois, a regra de auditoria (design §5.3)."""
        if not conservado(self.registros(), vetor):
            ids = ", ".join(_ids_com_contagem_diferente(self.registros(), vetor))
            return MENSAGENS["conservacao"].format(ids=ids)
        erro = diagnosticar(vetor)
        return None if erro is None else erro["mensagem"]

    def aplicar(self, estado, acao, ao_evento=None):
        """(estado novo, registro de desfazer); o registro é None quando o vetor não muda.

        Pré-condição: `validar` aceitou a ação.
        """
        tipo = acao["tipo"]
        if tipo == "ESCOLHER_CRITERIO":
            return estado._replace(criterio=tuple(acao["campos"])), None
        if tipo == "ESCOLHER_ALGORITMO":
            return estado._replace(algoritmo=acao["algoritmo"]), None
        if tipo == "COMPARAR_ALGORITMOS":
            return estado._replace(ultima_comparacao=_comparar_os_tres(estado, ao_evento)), None
        if tipo == "VALIDAR":
            return estado._replace(concluida=True), None
        anterior = RegistroDesfazer(acao, estado.vetor, estado.seed, estado.ultima_ordenacao)
        if tipo == "ORDENAR":
            vetor = list(estado.vetor)  # ordena o vetor atual; o do registro fica como estava
            placar = _medir(vetor, estado.criterio, estado.algoritmo, ao_evento)
            novo = estado._replace(vetor=vetor, ultima_ordenacao=placar)
        elif tipo == "REEMBARALHAR":  # sempre a partir da ordem do arquivo: reproduzível
            vetor = embaralhar(list(self.registros()), acao["seed"])
            novo = estado._replace(vetor=vetor, seed=acao["seed"], ultima_ordenacao=None)
        else:
            raise ValueError(MENSAGENS["acao_desconhecida"].format(tipo=tipo))
        return novo._replace(ultima_comparacao=None), anterior

    def desfazer(self, estado, registro, ao_evento=None):
        """Volta o vetor, a semente e o placar de antes; as escolhas ficam (DEC-05). O(1)."""
        return estado._replace(vetor=registro.vetor, seed=registro.seed,
                               ultima_ordenacao=registro.ultima_ordenacao, ultima_comparacao=None)

    def objetivo(self, estado):
        return estado.concluida

    def selo(self, sessao):
        return 1


def diagnosticar(v):
    """O primeiro par fora da regra de auditoria e o campo que quebrou a ordem, ou None (P34).

    Os valores mostrados vão do primeiro campo da regra até o que quebrou: os anteriores são
    iguais nos dois registros, e é por isso que o campo seguinte decide. O(n).
    """
    posicao = primeiro_erro(v, REGRA_AUDITORIA)
    if posicao is None:
        return None
    antes, depois = v[posicao], v[posicao + 1]
    quebrou = 0  # há um campo diferente, senão os dois estariam empatados
    while getattr(antes, REGRA_AUDITORIA[quebrou]) == getattr(depois, REGRA_AUDITORIA[quebrou]):
        quebrou += 1
    campo = REGRA_AUDITORIA[quebrou]
    ate_o_erro = REGRA_AUDITORIA[:quebrou + 1]
    mensagem = MENSAGENS["fora_de_ordem"].format(
        antes=antes.id_registro,
        valores_antes="/".join(getattr(antes, nome) for nome in ate_o_erro),
        depois=depois.id_registro,
        valores_depois="/".join(getattr(depois, nome) for nome in ate_o_erro),
        rotulo=ROTULOS[campo],
    )
    return {"posicao": posicao, "antes": antes.id_registro, "depois": depois.id_registro,
            "campo": campo, "mensagem": mensagem}


def motivo_do_criterio(campos):
    """De 1 a 4 campos distintos do registro, conferidos nesta ordem; None se estiver certo."""
    if not isinstance(campos, (list, tuple)) or not campos:
        return MENSAGENS["criterio_vazio"]
    if len(campos) > MAXIMO_DE_CAMPOS:
        return MENSAGENS["criterio_longo"]
    for i, campo in enumerate(campos):
        if campo not in Registro._fields:
            return MENSAGENS["campo_desconhecido"].format(campo=campo)
        if campo in campos[:i]:
            return MENSAGENS["campo_repetido"].format(campo=campo)
    return None


def _medir(vetor, criterio, algoritmo, ao_evento):
    """Ordena `vetor` no lugar e devolve comparações, movimentações e tempo em milissegundos."""
    contadores = Contadores()
    inicio = time.perf_counter()
    ordenar(vetor, criterio, algoritmo, contadores, ao_evento)
    tempo_ms = (time.perf_counter() - inicio) * 1000
    return {"comparacoes": contadores.comparacoes, "movimentacoes": contadores.movimentacoes,
            "tempo_ms": tempo_ms}


def _comparar_os_tres(estado, ao_evento):
    """Bubble, Merge e Quick, cada um numa cópia do vetor atual: o vetor da fase não muda."""
    placar = []
    for algoritmo in NOMES_DOS_ALGORITMOS:
        medida = _medir(list(estado.vetor), estado.criterio, algoritmo,
                        _na_raia(ao_evento, algoritmo))
        placar.append({"algoritmo": algoritmo, **medida})
    return placar


def _na_raia(ao_evento, raia):
    """O observador que marca cada evento com o algoritmo que o gerou."""
    if ao_evento is None:
        return None
    return lambda evento: ao_evento({**evento, "raia": raia})


def _ids_com_contagem_diferente(original, vetor):
    """Os ids que aparecem um número de vezes diferente nos dois, em ordem crescente. O(n log n)."""
    saldo = {}  # id -> quantas vezes a mais ele está no original
    for registro in original:
        saldo[registro.id_registro] = saldo.get(registro.id_registro, 0) + 1
    for registro in vetor:
        saldo[registro.id_registro] = saldo.get(registro.id_registro, 0) - 1
    diferentes = [ident for ident, quantas in saldo.items() if quantas != 0]
    merge_sort(diferentes, comparar_valores)
    return diferentes
