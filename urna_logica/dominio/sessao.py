"""A partida manual de uma fase: jogar, desfazer e reiniciar pelas regras dela (design §3.2).

A sessão não tem regra de jogo própria: pergunta à fase (`validar`, `aplicar`, `desfazer`,
`objetivo`) e guarda o histórico numa `Pilha` e a trilha numa `ListaDupla`. Nas fases com
`dominancia_manual` (o mapa), guarda ainda numa AVL todo estado ocupado desde o último reiniciar e
avisa "JÁ EXPLORADO" quando o novo é dominado por um deles (DEC-04, design §8.2).
"""

from typing import NamedTuple

from urna_logica.algoritmos.visitados import VisitadosAVL
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha

MENSAGENS = {
    "nada_a_desfazer": "nada a desfazer",
    "fase_concluida": "fase concluída",
    "ja_explorado": "JÁ EXPLORADO",
}


class Resposta(NamedTuple):
    resultado: str  # "ACEITO", "BLOQUEADO" ou "OBJETIVO"
    motivo: str  # por que foi bloqueado, ou None
    aviso: str  # observação sobre uma jogada aceita, ou None


class SessaoManual:
    """Uma partida: o estado atual, o que pode ser desfeito e a trilha percorrida (porta P13).

    `ao_registrar(acao, resultado)` é chamado em toda jogada, desfazer e reinício (porta P22).
    """

    def __init__(self, fase, progresso=None, ao_registrar=None):
        self.fase = fase
        self.progresso = progresso
        self.ao_registrar = ao_registrar
        self._comecar()

    def _comecar(self):
        self.estado = self.fase.estado_inicial()
        self.historico = Pilha()  # registros de desfazer; no mapa, o estado anterior
        self.trilha = ListaDupla()  # destino de cada movimento aceito, sem o vértice inicial
        self.concluida = False
        self._explorados = None  # a memória do aviso; o desfazer não apaga nada dela
        if getattr(self.fase, "dominancia_manual", False):
            self._explorados = VisitadosAVL()
            self._explorados.adicionar(self.fase.chave(self.estado), self.estado)

    def jogar(self, acao, ao_evento=None):
        return self._registrar(acao, self._tentar(acao, ao_evento))

    def desfazer(self, ao_evento=None):
        """Volta a última jogada. O(1) no mapa: o registro é o estado anterior (DEC-05)."""
        if self.concluida:
            resposta = _bloqueada(MENSAGENS["fase_concluida"])
        elif self.historico.vazia():
            resposta = _bloqueada(MENSAGENS["nada_a_desfazer"])
        else:
            registro = self.historico.desempilhar()
            self.estado = self.fase.desfazer(self.estado, registro, ao_evento=ao_evento)
            if self.trilha.tamanho():  # no mapa, cada registro é um passo da trilha
                self.trilha.remover_fim()
            resposta = Resposta("ACEITO", None, None)
        return self._registrar({"tipo": "DESFAZER"}, resposta)

    def reiniciar(self):
        """Volta ao começo desta fase; os selos e as outras fases ficam como estão."""
        self._comecar()
        return self._registrar({"tipo": "REINICIAR"}, Resposta("ACEITO", None, None))

    def saidas(self):
        """(ação, ok, motivo) de cada ação candidata, como `validar` responde agora.

        Nas fases com `respostas_ocultas` (o quiz), ok e motivo vêm None: `validar` entregaria a
        resposta certa.
        """
        saidas = []
        for acao in self.fase.acoes_candidatas(self.estado):
            if self.concluida:
                ok, motivo = False, MENSAGENS["fase_concluida"]
            elif getattr(self.fase, "respostas_ocultas", False):
                ok, motivo = None, None
            else:
                ok, motivo = self.fase.validar(self.estado, acao)
            saidas.append((acao, ok, motivo))
        return saidas

    def _tentar(self, acao, ao_evento):
        if self.concluida:
            return _bloqueada(MENSAGENS["fase_concluida"])
        ok, motivo = self.fase.validar(self.estado, acao)
        if not ok:
            return _bloqueada(motivo)  # estado, histórico e trilha intactos
        self.estado, registro = self.fase.aplicar(self.estado, acao, ao_evento=ao_evento)
        explorado = False
        if registro is not None:  # ação que não muda nada não entra no histórico
            self.historico.empilhar(registro)
            if acao.get("tipo") == "MOVER":
                self.trilha.inserir_fim(acao["destino"])
            explorado = self._explorar()
        if not self.fase.objetivo(self.estado):
            return Resposta("ACEITO", None, self._aviso(explorado))
        self.concluida = True
        self._conceder_selo(ao_evento)
        return Resposta("OBJETIVO", None, None)

    def _explorar(self):
        """Marca o estado novo; True se a configuração já tinha sido ocupada com energia ≥."""
        if self._explorados is None:
            return False
        chave = self.fase.chave(self.estado)
        explorado = self._explorados.dominado(chave)  # antes de inserir o novo
        self._explorados.adicionar(chave, self.estado)
        return explorado

    def _aviso(self, explorado):
        """O aviso de uma jogada aceita: o da dominância e o que a fase tiver para dizer."""
        avisos = [MENSAGENS["ja_explorado"]] if explorado else []
        avisar = getattr(self.fase, "aviso", None)  # Fase 2: sem jogadas; S3: cadeia incompleta
        texto = None if avisar is None else avisar(self.estado)
        if texto:
            avisos.append(texto)
        return "; ".join(avisos) or None

    def _conceder_selo(self, ao_evento):
        selo = self.fase.selo(self)
        if selo is None or self.progresso is None:
            return
        if self.progresso.conceder(selo) and ao_evento is not None:
            ao_evento({"t": "selo", "i": selo})

    def _registrar(self, acao, resposta):
        if self.ao_registrar is not None:
            self.ao_registrar(acao, resposta.resultado)
        return resposta


def _bloqueada(motivo):
    return Resposta("BLOQUEADO", motivo, None)
