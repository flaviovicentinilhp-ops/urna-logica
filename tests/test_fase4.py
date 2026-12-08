"""T09: a Fase 4, com os estados que parecem iguais, as rotações da AVL e o Selo 4."""

import ast
import io
import json
import os
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_codigo import texto_do_modulo, usos_no_modulo
from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao
from tests.test_sessao import ACEITO, OBJETIVO, bloqueado, resultados, retrato
from urna_logica.algoritmos.busca import bfs
from urna_logica.dominio import fase4 as dominio_fase4
from urna_logica.dominio.fase4 import Fase4
from urna_logica.dominio.mapa import ErroCenario, carregar_cenario, validar_rota
from urna_logica.dominio.progresso import Progresso
from urna_logica.dominio.sessao import Resposta, SessaoManual
from urna_logica.interface import cli, telas

QUIZ = RAIZ / "urna_logica" / "dados" / "fase4_quiz.json"
EP = RAIZ / "outputs" / "oraculo" / "ep.txt"
CASOS = ("LL", "RR", "LR", "RL")
PARES = [  # id, cenário, rota A, rota B, pergunta de F
    ("p1", "s1", "A-B-A-C-E", "A-B-D-C-E", True),
    ("p2", "s2", "A-H-A-H-A-H-A-H", "A-H-A-B-D-B-A-H", True),
    ("p3", "s2", "A-B-A", "A-H-A", False),
    ("p4", "s1", "A-B-D", "A-C-D", False),
    ("p5", "s1", "A-B-D-C-E-C", "A-C-E-C-D-C", False),
    ("p6", "s2", "A-B-A-C-E-C", "A-C-E-C", False),
]
# O que cada par responde: a chave e, nos dois primeiros, qual estado entra em F.
RESPOSTAS = [("diferente", 2), ("diferente", 2), ("diferente", None), ("mesma", None),
             ("mesma", None), ("diferente", None)]
REPETIDA = "estado já registrado — não será expandido"
IDENTIFIQUE = "identifique a rotação: LL, RR, LR ou RL"


def acao(tipo, **campos):
    return {"tipo": tipo, **campos}


def chave(resposta):
    return acao("RESPONDER_CHAVE", resposta=resposta)


def qual(estado):
    return acao("RESPONDER_F", estado=estado)


def identificar(caso):
    return acao("IDENTIFICAR_ROTACAO", caso=caso)


PROXIMO = acao("PROXIMO_PAR")
INSERIR = acao("INSERIR_PROXIMA")
PARTE_A = acao("ESCOLHER_PARTE", parte="A")
PARTE_B = acao("ESCOLHER_PARTE", parte="B")
# As quatro sequências de três chaves, cada uma com a sua rotação.
QUATRO_SEQUENCIAS = [passo for caso in CASOS for passo in (INSERIR, INSERIR, INSERIR,
                                                           identificar(caso))]
# As chaves da BFS de S0: RR na 6ª inserção, LR na 8ª e a 10ª repetida.
QUINTA = [*[INSERIR] * 6, identificar("RR"), INSERIR, INSERIR, identificar("LR"),
          *[INSERIR] * 3]


def resolver_pares(quantos):
    acoes = []
    for numero, (resposta, estado) in enumerate(RESPOSTAS[:quantos]):
        if numero:
            acoes.append(PROXIMO)
        acoes.append(chave(resposta))
        if estado:
            acoes.append(qual(estado))
    return acoes


def jogar(partida, acoes, ao_evento=None):
    """Joga a lista de ações, que têm de ser todas aceitas; devolve a última resposta."""
    resposta = None
    for passo in acoes:
        resposta = partida.jogar(passo, ao_evento=ao_evento)
        assert resposta.resultado != "BLOQUEADO", (passo, resposta)
    return resposta


def nova(*acoes, progresso=None, fase=None):
    partida = SessaoManual(Fase4() if fase is None else fase, progresso)
    jogar(partida, acoes)
    return partida


def visao(partida, parte="parte_b"):
    return partida.fase.visao(partida.estado)[parte]


def medidas(nos):
    """{chave: (h, fb)} de um retrato."""
    return {no["chave"]: (no["h"], no["fb"]) for no in nos}


def quiz_com(**mudancas_em_p1):
    """O quiz do pacote com o par p1 alterado, gravado num arquivo temporário."""
    dados = json.loads(QUIZ.read_text(encoding="utf-8"))
    dados["pares"][0].update(mudancas_em_p1)
    pasta = tempfile.TemporaryDirectory()
    caminho = Path(pasta.name) / "quiz.json"
    caminho.write_text(json.dumps(dados), encoding="utf-8")
    return caminho, pasta


class TestFase4(unittest.TestCase):
    def assertBloqueia(self, partida, passo, motivo):
        """A jogada é recusada com `motivo`, sem mudar o estado nem o histórico."""
        antes = retrato(partida)
        self.assertEqual(partida.jogar(passo), bloqueado(motivo))
        self.assertEqual(retrato(partida), antes)

    # C351: o arquivo traz os seis pares e as cinco sequências, sem resposta nenhuma
    def test_c351(self):
        dados = json.loads(QUIZ.read_text(encoding="utf-8"))
        self.assertEqual(list(dados), ["pares", "sequencias"])
        campos = ["id", "cenario", "rota_a", "rota_b", "pergunta_f"]
        self.assertEqual([list(par) for par in dados["pares"]], [campos] * 6)
        self.assertEqual([tuple(par.values()) for par in dados["pares"]], PARES)
        self.assertEqual(dados["sequencias"], [[30, 20, 10], [10, 20, 30], [30, 10, 20],
                                               [10, 30, 20], {"busca": "bfs", "cenario": "s0"}])
        self.assertEqual([par.id for par in Fase4().pares], [par[0] for par in PARES])

    # C352: uma rota inválida impede a carga, dizendo onde está o defeito
    def test_c352(self):
        caminho, pasta = quiz_com(rota_b="A-C-E-F")
        with pasta, self.assertRaises(ErroCenario) as erro:
            Fase4(caminho)
        self.assertEqual(str(erro.exception), "par p1: rota_b inválida no movimento 3: "
                                              "porta AUT@EF fechada (requer AUT)")

    # C353: estados, chaves, componentes diferentes e destinos calculados pelas regras
    def test_c353(self):
        with mock.patch.object(dominio_fase4, "validar_rota", wraps=validar_rota) as replay:
            fase = Fase4()
        self.assertEqual(replay.call_count, 12)
        self.assertTrue(all(chamada.kwargs == {"exigir_objetivo": False}
                            for chamada in replay.call_args_list))
        esperado = {
            "p1": ([(4, 2, 0, 0, 2), (4, 3, 3, 0, 2)], [1, 2], [["C"], ["C", "F"]]),
            "p2": ([(7, 0, 4, 0, 1), (7, 1, 7, 0, 1)], [1, 2], [["A"], ["A", "F"]]),
            "p3": ([(0, 0, 0, 0, 6), (0, 0, 4, 0, 6)], [2], [["B", "C", "H"]] * 2),
            "p4": ([(3, 1, 3, 0, 4)] * 2, [], [["B", "C", "F"]] * 2),
            "p5": ([(2, 3, 3, 0, 1)] * 2, [], [["A", "D", "E"]] * 2),
            "p6": ([(2, 2, 56, 0, 3), (2, 2, 56, 0, 5)], [4], [["A", "E", "G"]] * 2),
        }
        for par in fase.pares:
            with self.subTest(par=par.id):
                chaves, difere, destinos = esperado[par.id]
                self.assertEqual(list(par.chaves), chaves)
                self.assertEqual(list(par.difere), difere)
                self.assertEqual([list(lista) for lista in par.movimentos], destinos)

    # C354: a BFS de S1 reconhece o segundo (D,{AUT},e4) como duplicado
    def test_c354(self):
        eventos = []
        resultado = bfs(carregar_cenario("s1"), ao_evento=eventos.append)
        mesma = (3, 1, 3, 0, 4)
        self.assertIn({"t": "duplicado", "chave": mesma, "de": 2}, eventos)
        self.assertEqual(resultado["arvore"][2].estado.pos, "C")
        nos = [no.id for no in resultado["arvore"] if no.chave == mesma]
        self.assertEqual(len(nos), 1)
        self.assertEqual([e for e in eventos if e["t"] == "expandir" and e["no"] == nos[0]],
                         [{"t": "expandir", "no": nos[0]}])

    # C355: a fase abre no par 1 de 6, com as chaves escondidas e a abertura do enunciado
    def test_c355(self):
        partida = nova()
        parte = visao(partida, "parte_a")
        self.assertEqual(partida.estado.parte, "A")
        self.assertEqual((parte["indice"], parte["total"], parte["cenario"]), (1, 6, "s1"))
        self.assertEqual(parte["rotas"], ["A-B-A-C-E", "A-B-D-C-E"])
        self.assertEqual([estado["rotulo"] for estado in parte["estados"]],
                         ["(E,{SEQ},e2)", "(E,{AUT,SEQ},e2)"])
        self.assertEqual(parte["pergunta"], "mesma chave?")
        self.assertIsNone(parte["chaves"])
        self.assertIsNone(parte["difere"])
        self.assertIsNone(parte["movimentos"])

        tela = telas.tela_cofre(partida, [])
        for trecho in ("FASE 4 · O COFRE DOS ESTADOS", "O estado que parece igual",
                       "Par 1 de 6", "(E,{SEQ},e2)", "(E,{AUT,SEQ},e2)", "A-B-A-C-E",
                       "A-B-D-C-E", "mesma chave?"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, tela)
        self.assertNotIn("(4,2,0,0,2)", tela)
        self.assertEqual(partida.jogar(chave("diferente")), ACEITO)

        if not (RAIZ / "outputs" / "oraculo" / "ep.txt").exists():
            self.skipTest("o enunciado do EP não é distribuído neste repositório")
        texto = EP.read_text(encoding="utf-8")
        secao = texto[texto.index("8. Fase 4 — O Cofre dos Estados"):]
        abertura = secao.split("Mensagem de abertura:")[1].split("\n\n")[0]
        self.assertEqual(dominio_fase4.MENSAGENS["abertura"], " ".join(abertura.split()))
        saida = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO("1\n4\n")), redirect_stdout(saida):
            self.assertEqual(cli.principal(["--texto"]), 0)
        self.assertIn(dominio_fase4.MENSAGENS["abertura"], saida.getvalue())
        self.assertIn("FASE 4 · O COFRE DOS ESTADOS", saida.getvalue())

    # C356: a resposta certa revela chaves, diferenças e movimentos; depois vem a pergunta de F
    def test_c356(self):
        partida = nova()
        self.assertEqual(partida.jogar(chave("diferente")), ACEITO)
        parte = visao(partida, "parte_a")
        self.assertEqual(parte["chaves"], [(4, 2, 0, 0, 2), (4, 3, 3, 0, 2)])
        self.assertEqual(parte["difere"], [1, 2])
        self.assertEqual(parte["movimentos"], [["C"], ["C", "F"]])
        self.assertEqual(parte["pergunta"], "qual permite entrar em F?")
        self.assertIn("AUT", parte["estados"][1]["pistas"])
        self.assertEqual(partida.jogar(qual(2)), ACEITO)
        self.assertEqual(visao(partida, "parte_a")["acertos"], ["p1"])
        self.assertIsNone(visao(partida, "parte_a")["pergunta"])
        jogar(partida, [PROXIMO, chave("diferente"), qual(2), PROXIMO])
        self.assertEqual(partida.jogar(chave("diferente")), ACEITO)  # p3 não pergunta por F
        self.assertIsNone(visao(partida, "parte_a")["pergunta"])
        self.assertEqual(visao(partida, "parte_a")["acertos"], ["p1", "p2", "p3"])

    # C357: a resposta errada explica com as chaves e os movimentos, sem mudar nada
    def test_c357(self):
        partida = nova()
        self.assertBloqueia(partida, chave("mesma"),
                            "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]")
        self.assertEqual(partida.jogar(chave("diferente")), ACEITO)
        self.assertBloqueia(partida, qual(1), "só o estado 2 entra em F: saídas [C] × [C, F]")
        self.assertEqual(partida.jogar(qual(2)), ACEITO)
        self.assertEqual(visao(partida, "parte_a")["acertos"], ["p1"])

        quarto = nova(*resolver_pares(3), PROXIMO)
        self.assertBloqueia(quarto, chave("diferente"), "iguais: (3,1,3,0,4) × (3,1,3,0,4); "
                                                        "saídas [B, C, F] × [B, C, F]")
        self.assertEqual(quarto.jogar(chave("mesma")), ACEITO)
        self.assertEqual(visao(quarto, "parte_a")["acertos"], ["p1", "p2", "p3", "p4"])

    # C358: a resposta certa sai das regras, e as saídas não a entregam
    def test_c358(self):
        partida = nova()
        self.assertEqual(partida.saidas(), [(chave("mesma"), None, None),
                                            (chave("diferente"), None, None)])
        jogar(partida, [chave("diferente")])
        self.assertEqual(partida.saidas(), [(qual(1), None, None), (qual(2), None, None)])
        pendente = nova(PARTE_B, INSERIR, INSERIR, INSERIR)
        self.assertEqual(pendente.saidas(), [(identificar(caso), None, None) for caso in CASOS])

        caminho, pasta = quiz_com(rota_a="A-B-D-C-E", rota_b="A-B-A-C-E")
        with pasta:
            trocada = nova(chave("diferente"), fase=Fase4(caminho))
        self.assertBloqueia(trocada, qual(2), "só o estado 1 entra em F: saídas [C, F] × [C]")
        self.assertEqual(trocada.jogar(qual(1)), ACEITO)

    # C359: cada ação fora de hora tem a sua recusa
    def test_c359(self):
        partida = nova()
        self.assertBloqueia(partida, PROXIMO, "responda o par atual primeiro")
        self.assertBloqueia(partida, qual(1), "responda a pergunta atual: mesma chave?")
        self.assertBloqueia(partida, INSERIR, "abra a Parte B")
        self.assertBloqueia(partida, identificar("LL"), "abra a Parte B")
        jogar(partida, [chave("diferente"), qual(2)])
        for passo in (chave("diferente"), qual(2)):
            self.assertBloqueia(partida, passo, "par já respondido: peça o próximo par")

        completa = nova(*resolver_pares(6))
        self.assertBloqueia(completa, PROXIMO, "não há mais pares")

        parte_b = nova(PARTE_B)
        for passo in (chave("mesma"), qual(1), PROXIMO):
            self.assertBloqueia(parte_b, passo, "abra a Parte A")
        self.assertBloqueia(parte_b, identificar("LL"), "nenhuma rotação pendente")
        jogar(parte_b, [INSERIR, INSERIR, INSERIR])
        self.assertBloqueia(parte_b, INSERIR, IDENTIFIQUE)

        toda = nova(PARTE_B, *QUATRO_SEQUENCIAS, *QUINTA)
        self.assertBloqueia(toda, INSERIR, "todas as sequências já foram inseridas")

    # C360: as quatro sequências dão LL, RR, LR e RL, e todas terminam em 20 com altura 2
    def test_c360(self):
        partida = nova()
        self.assertEqual(partida.jogar(PARTE_B), ACEITO)
        casos = (([30, 20, 10], 30, "LL"), ([10, 20, 30], 10, "RR"),
                 ([30, 10, 20], 30, "LR"), ([10, 30, 20], 10, "RL"))
        for numero, (chaves, desbalanceado, caso) in enumerate(casos, start=1):
            with self.subTest(sequencia=chaves):
                jogar(partida, [INSERIR])
                parte = visao(partida)
                self.assertEqual((parte["sequencia"], parte["chaves"], parte["inseridas"]),
                                 (numero, chaves, 1))
                self.assertEqual([no["chave"] for no in parte["arvore"]], chaves[:1])  # vazia antes
                jogar(partida, [INSERIR, INSERIR])
                self.assertEqual(visao(partida)["pendente"]["no"], desbalanceado)
                eventos = []
                self.assertEqual(partida.jogar(identificar(caso), ao_evento=eventos.append),
                                 ACEITO)
                self.assertIn({"t": "rotacao", "caso": caso, "no": desbalanceado}, eventos)
                raiz = visao(partida)["arvore"][0]
                self.assertEqual((raiz["chave"], raiz["h"]), (20, 2))
        self.assertEqual(visao(partida)["identificadas"], list(CASOS))

    # C361: a árvore desbalanceada fica guardada, e só a identificação é aceita
    def test_c361(self):
        partida = nova(PARTE_B, *QUATRO_SEQUENCIAS[:12], INSERIR, INSERIR)
        eventos = []
        self.assertEqual(partida.jogar(INSERIR, ao_evento=eventos.append), ACEITO)
        self.assertEqual([evento["t"] for evento in eventos], ["inserir", "desbalanceado"])
        pendente = partida.estado.pendente
        self.assertEqual((pendente["no"], pendente["fb"]), (10, -2))
        self.assertEqual(medidas(pendente["nos"]), {10: (3, -2), 30: (2, 1), 20: (1, 0)})
        for passo in (INSERIR, PARTE_A, PARTE_B, chave("mesma"), PROXIMO):
            with self.subTest(acao=passo):
                self.assertBloqueia(partida, passo, IDENTIFIQUE)

    # C362: a resposta errada explica os fatores; a certa gira a árvore
    def test_c362(self):
        partida = nova(PARTE_B, *QUATRO_SEQUENCIAS[:12], INSERIR, INSERIR, INSERIR)
        self.assertBloqueia(partida, identificar("LL"), "fb(10) = −2 e fb(30) = +1 → caso RL")
        eventos = []
        self.assertEqual(partida.jogar(identificar("RL"), ao_evento=eventos.append), ACEITO)
        self.assertEqual(eventos[0], {"t": "rotacao", "caso": "RL", "no": 10})
        self.assertEqual(eventos[1]["t"], "arvore")
        self.assertEqual(medidas(eventos[1]["nos"]), {20: (2, 0), 10: (1, 0), 30: (1, 0)})
        self.assertEqual(len(eventos), 2)
        self.assertIsNone(partida.estado.pendente)

    # C363: na quinta sequência, as chaves da BFS de S0 pedem um RR e um LR
    def test_c363(self):
        eventos = []
        bfs(carregar_cenario("s0"), ao_evento=eventos.append)
        tentativas = [e["chave"] for e in eventos if e["t"] in ("descobrir", "duplicado")]
        self.assertEqual(len(tentativas), 11)
        self.assertEqual(list(Fase4().sequencias[4]), tentativas)

        partida = nova(PARTE_B, *QUATRO_SEQUENCIAS, *[INSERIR] * 5)
        self.assertIsNone(partida.estado.pendente)
        jogar(partida, [INSERIR])  # a 6ª
        self.assertEqual(partida.estado.pendente["no"], (0, 0, 0, 0, 4))
        self.assertBloqueia(partida, identificar("LL"), "fb((0,0,0,0,4)) = −2 e "
                                                       "fb((1,0,0,0,3)) = −1 → caso RR")
        jogar(partida, [identificar("RR"), INSERIR])
        self.assertIsNone(partida.estado.pendente)
        jogar(partida, [INSERIR])  # a 8ª
        self.assertEqual(partida.estado.pendente["no"], (2, 1, 1, 0, 2))
        self.assertBloqueia(partida, identificar("LL"), "fb((2,1,1,0,2)) = +2 e "
                                                       "fb((1,1,1,0,1)) = −1 → caso LR")
        jogar(partida, [identificar("LR")])
        self.assertEqual(visao(partida)["inseridas"], 8)

    # C364: a chave repetida é aceita com aviso e não muda a árvore
    def test_c364(self):
        partida = nova(PARTE_B, *QUATRO_SEQUENCIAS, *QUINTA[:-2])
        self.assertEqual(visao(partida)["inseridas"], 9)
        antes = visao(partida)["arvore"]
        repetida = (2, 1, 1, 0, 0)
        self.assertIn(repetida, [no["chave"] for no in antes])
        eventos = []
        self.assertEqual(partida.jogar(INSERIR, ao_evento=eventos.append),
                         Resposta("ACEITO", None, REPETIDA))
        self.assertIn({"t": "repetida", "chave": repetida}, eventos)
        self.assertNotIn("arvore", [evento["t"] for evento in eventos])
        self.assertEqual(visao(partida)["arvore"], antes)
        self.assertEqual(partida.jogar(INSERIR), ACEITO)  # o aviso é só da repetida

    # C365: o selo sai com os seis pares e os quatro casos, em qualquer ordem
    def test_c365(self):
        with self.subTest(ordem="A e depois B"):
            progresso, eventos = Progresso(), []
            partida = nova(*resolver_pares(6), PARTE_B, *QUATRO_SEQUENCIAS[:-1],
                           progresso=progresso)
            self.assertEqual(progresso.selos, [])
            self.assertEqual(partida.jogar(identificar("RL"), ao_evento=eventos.append), OBJETIVO)
            self.assertEqual(progresso.selos, [4])
            self.assertIn({"t": "selo", "i": 4}, eventos)
        with self.subTest(caso="cinco pares"):
            progresso = Progresso()
            partida = nova(*resolver_pares(5), PARTE_B, *QUATRO_SEQUENCIAS, progresso=progresso)
            self.assertFalse(partida.concluida)
            self.assertEqual(progresso.selos, [])
            jogar(partida, [PARTE_A, PROXIMO])
            self.assertEqual(partida.jogar(chave("diferente")), OBJETIVO)
            self.assertEqual(progresso.selos, [4])
        with self.subTest(caso="falta o RL"):
            progresso = Progresso()
            partida = nova(*resolver_pares(6), PARTE_B, *QUATRO_SEQUENCIAS[:12],
                           progresso=progresso)
            self.assertFalse(partida.concluida)
            self.assertEqual(progresso.selos, [])
        with self.subTest(ordem="B inteira e depois A"):
            progresso = Progresso()
            partida = nova(PARTE_B, *QUATRO_SEQUENCIAS, *QUINTA, PARTE_A, *resolver_pares(5),
                           PROXIMO, progresso=progresso)
            self.assertEqual(progresso.selos, [])
            self.assertEqual(partida.jogar(chave("diferente")), OBJETIVO)
            self.assertEqual(progresso.selos, [4])

    # C366: desfazer volta inclusive a árvore; reiniciar volta ao começo sem tocar os selos
    def test_c366(self):
        partida = nova(PARTE_B, INSERIR, INSERIR)
        duas = visao(partida)["arvore"]
        jogar(partida, [INSERIR])
        pendente = visao(partida)
        self.assertEqual(partida.desfazer(), ACEITO)
        self.assertEqual(visao(partida)["arvore"], duas)
        self.assertEqual([no["chave"] for no in visao(partida)["arvore"]], [30, 20])
        self.assertIsNone(visao(partida)["pendente"])
        jogar(partida, [INSERIR, identificar("LL")])
        self.assertEqual(partida.desfazer(), ACEITO)
        self.assertEqual(visao(partida), pendente)  # a rotação volta a ficar pendente
        jogar(partida, [identificar("LL"), PARTE_A, chave("diferente")])
        self.assertEqual(partida.desfazer(), ACEITO)
        self.assertIsNone(visao(partida, "parte_a")["chaves"])
        self.assertEqual(visao(partida)["identificadas"], ["LL"])

        progresso = Progresso()
        progresso.conceder(2)
        partida = nova(*resolver_pares(2), PARTE_B, *QUATRO_SEQUENCIAS[:5], progresso=progresso)
        self.assertEqual(partida.reiniciar(), ACEITO)
        self.assertEqual(partida.estado, Fase4().estado_inicial())
        self.assertEqual((visao(partida, "parte_a")["indice"], visao(partida)["sequencia"],
                          visao(partida)["inseridas"]), (1, 1, 0))
        self.assertEqual(progresso.selos, [2])
        self.assertEqual(partida.desfazer(), bloqueado("nada a desfazer"))

        concluida = nova(*resolver_pares(6), PARTE_B, *QUATRO_SEQUENCIAS, progresso=progresso)
        self.assertTrue(concluida.concluida)
        self.assertBloqueia(concluida, INSERIR, "fase concluída")
        self.assertEqual(concluida.desfazer(), bloqueado("fase concluída"))
        self.assertEqual(concluida.reiniciar(), ACEITO)
        self.assertEqual(progresso.selos, [2, 4])

    # C367: o relatório mostra h e fb antes e depois de cada rotação, as buscas e os duplicados
    def test_c367(self):
        relatorio = Fase4().relatorio()
        self.assertEqual(list(relatorio["sequencia"]), [10, 20, 30, 40, 50, 25])
        self.assertEqual([(r["caso"], r["no"]) for r in relatorio["rotacoes"]],
                         [("RR", 10), ("RR", 30), ("RL", 20)])
        antes_e_depois = [
            ({10: (3, -2), 20: (2, -1), 30: (1, 0)}, {20: (2, 0), 10: (1, 0), 30: (1, 0)}),
            ({20: (4, -2), 10: (1, 0), 30: (3, -2), 40: (2, -1), 50: (1, 0)},
             {20: (3, -1), 10: (1, 0), 40: (2, 0), 30: (1, 0), 50: (1, 0)}),
            ({20: (4, -2), 10: (1, 0), 40: (3, 1), 30: (2, 1), 25: (1, 0), 50: (1, 0)},
             {30: (3, 0), 20: (2, 0), 10: (1, 0), 25: (1, 0), 40: (2, -1), 50: (1, 0)}),
        ]
        for rotacao, (antes, depois) in zip(relatorio["rotacoes"], antes_e_depois):
            with self.subTest(no=rotacao["no"]):
                self.assertEqual(medidas(rotacao["antes"]), antes)
                self.assertEqual(medidas(rotacao["depois"]), depois)
        self.assertEqual(relatorio["altura"], 3)
        self.assertEqual([(b["chave"], b["achou"], b["passos"]) for b in relatorio["buscas"]],
                         [(25, True, 3), (35, False, 2)])
        self.assertEqual(len(relatorio["duplicados"]), 7)

        texto = telas.texto_relatorio_do_cofre(relatorio)
        for trecho in ("RR no nó 10", "RR no nó 30", "RL no nó 20", "30 (h 3, fb −2)",
                       "20 (h 4, fb −2)", "30(20(10,25),40(—,50))", "altura 3",
                       "buscar(25): achado em 3 passos",
                       "buscar(35): não achado depois de 2 passos", "7 duplicados"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)
        self.assertNotIn("RR no nó 20", texto)

    # C368: os comandos da Fase 4 no terminal e a árvore com h e fb
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c368(self):
        processo = rodar("--texto", entrada="1\n4\nmesma\ndiferente\nqual 2\nvoltar\n0\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(resultados(processo.stdout), [
            "BLOQUEADO: diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]", "ACEITO",
            "ACEITO"])

        comandos = ["1", "4", "parte a", "diferente", "qual 1", "qual 2", "proximo", "parte b",
                    "inserir", "inserir", "inserir", "rr", "lr", "rl", "ll", "relatorio",
                    "desfazer", "estado", "ajuda", "reiniciar", "mesma", "pular", "voltar", "0"]
        processo = rodar("--texto", entrada="\n".join(comandos) + "\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(processo.stderr, "")
        saida = processo.stdout
        self.assertEqual(saida.count("comando desconhecido"), 1)
        self.assertIn("comando desconhecido: pular", saida)
        recusado = "fb(30) = +2 e fb(20) = +1 → caso LL"
        self.assertEqual(resultados(saida), [
            "ACEITO", "ACEITO", "BLOQUEADO: só o estado 2 entra em F: saídas [C] × [C, F]",
            "ACEITO", "ACEITO", "ACEITO", "ACEITO", "ACEITO", "ACEITO",
            f"BLOQUEADO: {recusado}", f"BLOQUEADO: {recusado}", f"BLOQUEADO: {recusado}",
            "ACEITO", "ACEITO", "ACEITO",
            "BLOQUEADO: diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]"])
        for trecho in ("30 (h 2, fb +1)", "20 (h 1, fb 0)", "30 (h 3, fb +2)",
                       "10 (h 1, fb 0)", "30(20(10,25),40(—,50))", telas.COMANDOS_DO_COFRE):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, saida)

        saida = rodar("--texto", entrada="9\n0\n").stdout
        self.assertIn("opção inválida: escolha 1, 2, 3, 4 ou 0", saida)

    # C369: sem ordenação pronta nem conjunto, e todo texto da fase vem de MENSAGENS
    def test_c369(self):
        self.assertEqual(usos_no_modulo("dominio/fase4.py"), [])
        for texto in ("sorted(", ".sort(", "set(", "frozenset("):
            with self.subTest(texto=texto):
                self.assertNotIn(texto, texto_do_modulo("dominio/fase4.py"))
        self.assertEqual(textos_soltos("dominio/fase4.py"), [])
        telas_do_cofre = textos_soltos("interface/telas.py", funcoes_com="cofre")
        self.assertEqual(telas_do_cofre, [])

        with mock.patch.dict(dominio_fase4.MENSAGENS,
                             {"identifique": "texto trocado", "repetida": "outro texto"}):
            partida = nova(PARTE_B, INSERIR, INSERIR, INSERIR)
            self.assertEqual(partida.jogar(INSERIR), bloqueado("texto trocado"))
            repetida = nova(PARTE_B, *QUATRO_SEQUENCIAS, *QUINTA[:-2])
            self.assertEqual(repetida.jogar(INSERIR).aviso, "outro texto")

    # C370: nota de T09 e linha de T09 no registro de IAG
    def test_c370(self):
        secao = secao_apresentacao((NOTAS / "T09.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("AVL", "estados visitados", "O(h)", "1,44 log₂(n+2)", "LL", "RR", "LR",
                        "RL", "chave", "(4,2,0,0,2)", "(4,3,3,0,2)",
                        "urna_logica/dominio/fase4.py", "urna_logica/dados/fase4_quiz.json",
                        "urna_logica/estruturas/avl.py", "urna_logica/interface/cli.py",
                        "urna_logica/interface/telas.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = [linha for linha in linhas_da_tarefa("T09") if linha[2].startswith("T09 (S24):")]
        self.assertEqual(len(linhas), 1, "docs/uso_iag.md sem a linha de T09 (S24)")
        self.assertEqual(len(linhas[0]), 6, linhas[0])
        self.assertTrue(all(linhas[0]), linhas[0])


def textos_soltos(caminho, funcoes_com=None):
    """Frases escritas fora de MENSAGENS: textos com espaço e letras no código do módulo.

    Com `funcoes_com`, olha só as funções cujo nome contém esse pedaço. Docstrings não contam.
    """
    arvore = ast.parse(texto_do_modulo(caminho))
    if funcoes_com is not None:
        raizes = [no for no in arvore.body
                  if isinstance(no, ast.FunctionDef) and funcoes_com in no.name]
        assert raizes, f"nenhuma função com {funcoes_com} em {caminho}"
    else:
        raizes = [no for no in arvore.body
                  if not (isinstance(no, ast.Assign)
                          and any(getattr(alvo, "id", None) == "MENSAGENS"
                                  for alvo in no.targets))]
    docstrings = set()
    for no in ast.walk(arvore):
        corpo = getattr(no, "body", None)
        if isinstance(corpo, list) and corpo and isinstance(corpo[0], ast.Expr):
            docstrings.add(id(corpo[0].value))
    soltos = []
    for raiz in raizes:
        for no in ast.walk(raiz):
            if (isinstance(no, ast.Constant) and isinstance(no.value, str)
                    and id(no) not in docstrings and re.search(r"\s", no.value)
                    and re.search(r"[^\W\d_]", no.value)):
                soltos.append(f"linha {no.lineno}: {no.value!r}")
    return soltos


if __name__ == "__main__":
    unittest.main()
