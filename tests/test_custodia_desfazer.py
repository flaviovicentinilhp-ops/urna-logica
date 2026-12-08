"""T07 (S17): o desfazer da custódia é a operação inversa, com contadores e eventos."""

import ast
import unittest
from unittest import mock

from tests.apoio_codigo import texto_do_modulo
from tests.apoio_custodia import (EVIDENCIAS, PARTIDA_COM_DESFAZER, SOLUCAO, TRANSFERENCIAS, acao,
                                  apos, caminhos_alcancaveis, jogar, retrato)
from urna_logica.dominio.fase2 import carregar_custodia
from urna_logica.estruturas.fila import Fila
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha

INICIAL = (list(EVIDENCIAS), [], [], [])


def transferir(item, de, para, sai, entra):
    return {"t": "transferir", "item": item, "de": de, "para": para, "frente": entra == "frente",
            "sai": sai, "entra": entra}


def refazer(estruturas, evento):
    """Aplica um `transferir` a listas comuns e devolve o item que saiu da ponta `sai`."""
    origem = estruturas[evento["de"]]
    tirado = origem.pop(0) if evento["sai"] == "frente" else origem.pop()
    destino = estruturas[evento["para"]]
    if evento["entra"] == "frente":
        destino.insert(0, tirado)
    else:
        destino.append(tirado)
    return tirado


def contadores(estado):
    return estado.insercoes_lista, estado.remocoes_lista, estado.devolucoes_frente


class Partida:
    """O papel que a SessaoManual fará: os registros ficam numa Pilha."""

    def __init__(self, fase, ao_evento=None):
        self.fase = fase
        self.ao_evento = ao_evento
        self.estado = fase.estado_inicial()
        self.historico = Pilha()

    def jogar(self, *passos):
        for passo in passos:
            if passo == "desfazer":
                self.fase.desfazer(self.estado, self.historico.desempilhar(),
                                   ao_evento=self.ao_evento)
            else:
                _, registro = self.fase.aplicar(self.estado, acao(passo),
                                                ao_evento=self.ao_evento)
                self.historico.empilhar(registro)
        return self


class TestCustodiaDesfazer(unittest.TestCase):
    def setUp(self):
        self.fase = carregar_custodia()

    # C269: o item sai pela ponta onde entrou e volta à origem
    def test_c269(self):
        partida = Partida(self.fase).jogar(*PARTIDA_COM_DESFAZER[:6])
        partida.jogar("desfazer")
        self.assertEqual(retrato(partida.estado)[0], ["E5", "E6"])
        self.assertEqual(retrato(partida.estado)[3], ["E3"])
        partida.jogar("desfazer")
        self.assertEqual(retrato(partida.estado), (["E5", "E6"], ["E1"], ["E2", "E4"], ["E3"]))

    # C270: desfazer GUARDAR devolve a evidência à frente da fila, não ao fim
    def test_c270(self):
        partida = Partida(self.fase).jogar("GUARDAR", "desfazer")
        self.assertEqual(retrato(partida.estado), INICIAL)
        self.assertEqual(partida.estado.fila.frente(), "E1")

    # C271: três desfazer voltam ao começo, com remover_fim e devolver_frente
    def test_c271(self):
        partida = Partida(self.fase).jogar("GUARDAR", "ACEITAR", "ARQUIVAR")
        estado = partida.estado
        chamadas = []
        remover_fim, devolver_frente = ListaDupla.remover_fim, Fila.devolver_frente

        def espiar_remover(lista):
            chamadas.append("arquivo" if lista is estado.arquivo else
                            "custodia" if lista is estado.lista else "outra")
            return remover_fim(lista)

        def espiar_devolver(fila, item):
            chamadas.append(f"frente {item}")
            return devolver_frente(fila, item)

        with mock.patch.object(ListaDupla, "remover_fim", espiar_remover), \
                mock.patch.object(Fila, "devolver_frente", espiar_devolver):
            partida.jogar("desfazer", "desfazer", "desfazer")
        self.assertEqual(chamadas, ["arquivo", "frente E3", "custodia", "frente E2", "frente E1"])
        self.assertEqual(retrato(estado), INICIAL)
        self.assertTrue(partida.historico.vazia())
        self.assertEqual(contadores(estado), (2, 2, 3))

    # C272: a partida de T-F2-12 vence com 8 inserções, 2 remoções e 1 devolução à frente
    def test_c272(self):
        self.assertEqual(contadores(self.fase.estado_inicial()), (0, 0, 0))
        partida = Partida(self.fase).jogar(*PARTIDA_COM_DESFAZER)
        self.assertTrue(self.fase.objetivo(partida.estado))
        self.assertEqual(contadores(partida.estado), (8, 2, 1))

    # C273: nos 40 pares válidos, aplicar e desfazer reproduz as quatro estruturas
    def test_c273(self):
        pares = 0
        for caminho in caminhos_alcancaveis(self.fase):
            for tipo in TRANSFERENCIAS:
                estado = apos(self.fase, *caminho)
                if not self.fase.validar(estado, acao(tipo))[0]:
                    continue
                pares += 1
                antes = retrato(estado)
                registro = jogar(self.fase, estado, tipo)[0]
                self.assertIs(self.fase.desfazer(estado, registro), estado)
                with self.subTest(caminho=caminho, tipo=tipo):
                    self.assertEqual(retrato(estado), antes)
        self.assertEqual(pares, 40)

    # C274: só o desfazer devolve à frente, e sem desfazer a fila sai na ordem de chegada
    def test_c274(self):
        arvore = ast.parse(texto_do_modulo("dominio/fase2.py"))

        def chamadas_em(no):
            return sum(isinstance(filho, ast.Call) and isinstance(filho.func, ast.Attribute)
                       and filho.func.attr == "devolver_frente" for filho in ast.walk(no))

        desfazer = [no for no in ast.walk(arvore)
                    if isinstance(no, ast.FunctionDef) and no.name == "desfazer"]
        self.assertEqual(chamadas_em(arvore), 1)
        self.assertEqual([chamadas_em(no) for no in desfazer], [1])
        desenfileirar = Fila.desenfileirar
        for caminho in caminhos_alcancaveis(self.fase):
            saidas = []

            def espiar(fila):
                item = desenfileirar(fila)
                saidas.append(item)
                return item

            with mock.patch.object(Fila, "desenfileirar", espiar):
                apos(self.fase, *caminho)
            with self.subTest(caminho=caminho):
                self.assertEqual(saidas, list(EVIDENCIAS[:len(saidas)]))

    # C275: cada transferência emite um `transferir` com as pontas certas
    def test_c275(self):
        eventos = []
        Partida(self.fase, eventos.append).jogar("GUARDAR")
        self.assertEqual(eventos, [transferir("E1", "fila", "pilha", "frente", "topo")])
        self.assertIs(eventos[0]["frente"], False)
        casos = (
            (("GUARDAR", "ACEITAR"), transferir("E2", "fila", "lista", "frente", "fim")),
            (("GUARDAR", "ACEITAR", "ARQUIVAR"),
             transferir("E3", "fila", "arquivo", "frente", "fim")),
            (("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR"),
             transferir("E1", "pilha", "lista", "topo", "fim")),
        )
        for passos, esperado in casos:
            with self.subTest(passos=passos):
                eventos = []
                Partida(self.fase, eventos.append).jogar(*passos)
                self.assertEqual(len(eventos), len(passos))
                self.assertEqual(eventos[-1], esperado)
        eventos = []
        Partida(self.fase, eventos.append).jogar(*SOLUCAO)
        self.assertEqual([(e["item"], e["de"], e["para"]) for e in eventos], [
            ("E1", "fila", "pilha"), ("E2", "fila", "lista"), ("E3", "fila", "arquivo"),
            ("E4", "fila", "lista"), ("E5", "fila", "arquivo"), ("E1", "pilha", "lista"),
            ("E6", "fila", "lista")])
        self.assertEqual([e["frente"] for e in eventos], [False] * 7)
        self.assertEqual([e["t"] for e in eventos], ["transferir"] * 7)

    # C276: o desfazer emite o `transferir` inverso, com `frente` só na volta à fila
    def test_c276(self):
        casos = (
            (("GUARDAR",), transferir("E1", "pilha", "fila", "topo", "frente")),
            (("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR"),
             transferir("E1", "lista", "pilha", "fim", "topo")),
        )
        for passos, esperado in casos:
            with self.subTest(passos=passos):
                eventos = []
                partida = Partida(self.fase, eventos.append).jogar(*passos)
                del eventos[:]
                partida.jogar("desfazer")
                self.assertEqual(eventos, [esperado])
        eventos = []
        partida = Partida(self.fase, eventos.append).jogar("GUARDAR", "ACEITAR", "ARQUIVAR")
        del eventos[:]
        partida.jogar("desfazer", "desfazer", "desfazer")
        self.assertEqual(eventos, [
            transferir("E3", "arquivo", "fila", "fim", "frente"),
            transferir("E2", "lista", "fila", "fim", "frente"),
            transferir("E1", "pilha", "fila", "topo", "frente")])
        self.assertEqual([e["frente"] for e in eventos], [True, True, True])

    # C277: refazer os eventos sobre o estado inicial dá as mesmas estruturas a cada passo
    def test_c277(self):
        for passos in (SOLUCAO, PARTIDA_COM_DESFAZER):
            with self.subTest(passos=passos):
                eventos = []
                partida = Partida(self.fase, eventos.append)
                fila, pilha, lista, arquivo = (list(itens) for itens in INICIAL)
                estruturas = {"fila": fila, "pilha": pilha, "lista": lista, "arquivo": arquivo}
                for passo in passos:
                    antes = len(eventos)
                    partida.jogar(passo)
                    self.assertEqual(len(eventos), antes + 1, passo)
                    self.assertEqual(refazer(estruturas, eventos[-1]), eventos[-1]["item"])
                    self.assertEqual((fila, pilha, lista, arquivo), retrato(partida.estado))

    # C278: com ou sem observador, a partida é a mesma
    def test_c278(self):
        eventos = []
        com = Partida(self.fase, eventos.append).jogar(*PARTIDA_COM_DESFAZER)
        sem = Partida(self.fase).jogar(*PARTIDA_COM_DESFAZER)
        self.assertEqual(len(eventos), len(PARTIDA_COM_DESFAZER))
        self.assertEqual(retrato(sem.estado), retrato(com.estado))
        self.assertEqual(list(sem.historico.iterar()), list(com.historico.iterar()))
        self.assertEqual(contadores(sem.estado), contadores(com.estado))
        self.assertEqual(contadores(sem.estado), (8, 2, 1))


if __name__ == "__main__":
    unittest.main()
