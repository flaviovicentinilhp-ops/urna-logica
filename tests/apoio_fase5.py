"""Roteiro da auditoria completa e os atalhos que os testes da Fase 5 compartilham."""

from tests.apoio_lote import ordenar, selecionar
from urna_logica.dominio.fase5 import SessaoFase5
from urna_logica.dominio.progresso import Progresso
from urna_logica.dominio.sessao import Resposta

ACEITO = Resposta("ACEITO", None, None)
OBJETIVO = Resposta("OBJETIVO", None, None)
CUSTODIA = ("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR", "RETIRAR", "ACEITAR")
ROTA = ("C", "E", "C", "J", "I", "J", "K", "L", "G", "D", "F")
ROTA_COMPLETA = "A-C-E-C-J-I-J-K-L-G-D-F"


def bloqueado(motivo):
    return Resposta("BLOQUEADO", motivo, None)


def progresso_com(*selos):
    progresso = Progresso()
    for selo in selos:
        progresso.conceder(selo)
    return progresso


def transferir(tipo):
    return {"tipo": tipo}


def mover(destino):
    return {"tipo": "MOVER", "destino": destino}


def acoes_ate(etapa):
    """As ações que levam uma auditoria nova até o começo da etapa pedida."""
    acoes = {"ORDENACAO": [selecionar()], "CUSTODIA": [ordenar()],
             "ROTA": [transferir(tipo) for tipo in CUSTODIA],
             "ENCERRADA": [mover(destino) for destino in ROTA]}
    pedidas = []
    for nome, lista in acoes.items():
        pedidas += lista
        if nome == etapa:
            return pedidas
    return []


def jogar(sessao, *acoes, ao_evento=None):
    """Aplica as ações, nenhuma recusada, e devolve a última resposta."""
    resposta = None
    for acao in acoes:
        resposta = sessao.jogar(acao, ao_evento=ao_evento)
        assert resposta.resultado != "BLOQUEADO", (acao, resposta)
    return resposta


def auditoria(etapa="LOTE", progresso=None, **argumentos):
    """Uma `SessaoFase5` no começo da etapa pedida."""
    sessao = SessaoFase5(progresso, **argumentos)
    jogar(sessao, *acoes_ate(etapa))
    assert sessao.estado["etapa"] == etapa, sessao.estado["etapa"]
    return sessao
