"""Apoio dos testes da Fase 2 (T07): ações, jogadas, retrato das estruturas e os estados."""

import json
import tempfile
from contextlib import contextmanager
from pathlib import Path

from urna_logica.dominio.fase2 import carregar_custodia

TRANSFERENCIAS = ("ACEITAR", "GUARDAR", "ARQUIVAR", "RETIRAR")
EVIDENCIAS = ("E1", "E2", "E3", "E4", "E5", "E6")
ALVO = ("E2", "E4", "E1", "E6")
# T-F2-02 e T-F2-03: as duas soluções mínimas.
SOLUCAO = ("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR", "RETIRAR", "ACEITAR")
SOLUCAO_ALTERNATIVA = ("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR", "ARQUIVAR",
                       "ACEITAR")
# T-F2-12: dois desfazer no meio da partida vencedora.
PARTIDA_COM_DESFAZER = ("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR", "ARQUIVAR",
                        "desfazer", "desfazer", "RETIRAR", "ARQUIVAR", "ACEITAR")


def acao(tipo):
    return {"tipo": tipo}


def jogar(fase, estado, *tipos):
    """Aplica as transferências, conferindo que `validar` aceita cada uma; devolve os registros."""
    registros = []
    for tipo in tipos:
        ok, motivo = fase.validar(estado, acao(tipo))
        assert ok, (tipo, motivo)
        _, registro = fase.aplicar(estado, acao(tipo))
        registros.append(registro)
    return registros


def apos(fase, *tipos):
    """Um estado novo da fase depois das transferências."""
    estado = fase.estado_inicial()
    jogar(fase, estado, *tipos)
    return estado


def retrato(estado):
    """(fila da frente ao fim, pilha da base ao topo, custódia, arquivo), como o plano escreve."""
    return (list(estado.fila.iterar()), list(estado.pilha.iterar())[::-1],
            list(estado.lista.iterar()), list(estado.arquivo.iterar()))


def caminhos_alcancaveis(fase):
    """Para cada estado alcançável, uma sequência mais curta de transferências até ele."""
    caminhos = [()]
    vistos = [retrato(fase.estado_inicial())]
    for caminho in caminhos:  # a lista cresce enquanto é percorrida: é a fronteira
        for tipo in TRANSFERENCIAS:
            estado = apos(fase, *caminho)
            if not fase.validar(estado, acao(tipo))[0]:
                continue
            fase.aplicar(estado, acao(tipo))
            if retrato(estado) not in vistos:
                vistos.append(retrato(estado))
                caminhos.append((*caminho, tipo))
    return caminhos


def dados_da_custodia(**trocas):
    """O arquivo padrão como o plano o escreve, com os campos trocados."""
    dados = {"id": "custodia-fase2", "nome": "A sequência de custódia",
             "evidencias": list(EVIDENCIAS), "alvo": list(ALVO), "capacidade": 3}
    return {**dados, **trocas}


def custodia(**trocas):
    """A Fase 2 carregada do arquivo padrão com os campos trocados."""
    return carregar_custodia(dados_da_custodia(**trocas))


@contextmanager
def arquivo_json(dados):
    """Grava `dados` num JSON temporário e entrega o caminho."""
    with tempfile.TemporaryDirectory() as pasta:
        caminho = Path(pasta) / "custodia.json"
        caminho.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
        yield caminho
