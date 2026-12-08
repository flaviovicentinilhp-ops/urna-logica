"""T04: a partida manual (desfazer, reiniciar, selos) e o modo texto no terminal."""

import io
import os
import re
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_codigo import usos_no_modulo
from tests.apoio_docs import NOTAS, linhas_da_tarefa, secao_apresentacao
from tests.test_mapa import PISTA_ATRAS_DA_PORTA, mover
from urna_logica.algoritmos.busca import sucessores
from urna_logica.dominio import mapa as dominio_mapa
from urna_logica.dominio import sessao as dominio_sessao
from urna_logica.dominio.mapa import EstadoMapa, carregar_cenario
from urna_logica.dominio.progresso import Progresso
from urna_logica.dominio.sessao import Resposta, SessaoManual
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha
from urna_logica.interface import cli, telas

ACEITO = Resposta("ACEITO", None, None)
OBJETIVO = Resposta("OBJETIVO", None, None)
ROTEIRO_S0 = "1\n3\ns0\nB\nF\nD\nB\nF\nvoltar\n0\n"
RESULTADOS_S0 = ["ACEITO", "BLOQUEADO: porta AUT@BF fechada (requer AUT)", "ACEITO", "ACEITO",
                 "OBJETIVO"]


def bloqueado(motivo):
    return Resposta("BLOQUEADO", motivo, None)


def sessao(cenario, *destinos, **opcoes):
    """Sessão do cenário depois dos movimentos, conferindo que cada um é aceito."""
    partida = SessaoManual(carregar_cenario(cenario), **opcoes)
    for destino in destinos:
        resposta = partida.jogar(mover(destino))
        assert resposta.resultado != "BLOQUEADO", (destino, resposta)
    return partida


def resultados(saida):
    return re.findall(r"ACEITO|BLOQUEADO[^\n]*|OBJETIVO", saida)


def retrato(partida):
    return (partida.estado, list(partida.historico.iterar()), list(partida.trilha.iterar()))


class FaseDeUmPasso:
    """Fase de teste: um passo leva ao objetivo, que dá o selo 3."""

    def __init__(self):
        self.consultas_de_selo = []

    def estado_inicial(self):
        return 0

    def acoes_candidatas(self, estado):
        return [{"tipo": "AVANCAR"}]

    def validar(self, estado, acao):
        return True, None

    def aplicar(self, estado, acao, ao_evento=None):
        return estado + 1, estado

    def desfazer(self, estado, registro, ao_evento=None):
        return registro

    def objetivo(self, estado):
        return estado == 1

    def selo(self, partida):
        self.consultas_de_selo.append(partida)
        return 3


class FaseDeMarcar(FaseDeUmPasso):
    """Fase de teste: MARCAR é aceita e não deixa nada para desfazer."""

    def __init__(self):
        super().__init__()
        self.desfeitos = []

    def aplicar(self, estado, acao, ao_evento=None):
        return estado, None

    def desfazer(self, estado, registro, ao_evento=None):
        self.desfeitos.append(registro)
        return estado


class TestSessao(unittest.TestCase):
    # C102: selos em ordem crescente, concedidos uma vez
    def test_c102(self):
        progresso = Progresso()
        self.assertEqual(progresso.selos, [])
        self.assertIs(progresso.conceder(3), True)
        self.assertEqual(progresso.selos, [3])
        self.assertIs(progresso.conceder(1), True)
        self.assertEqual(progresso.selos, [1, 3])
        self.assertIs(progresso.conceder(3), False)
        self.assertEqual(progresso.selos, [1, 3])

    # C103: só existem os selos 1 a 5
    def test_c103(self):
        for numero in (6, 0, -1):
            with self.subTest(numero=numero):
                with self.assertRaises(ValueError):
                    Progresso().conceder(numero)

    # C104: jogada recusada não muda estado, histórico nem trilha
    def test_c104(self):
        partida = sessao("s0", "B")
        antes = retrato(partida)
        self.assertEqual(partida.jogar(mover("F")),
                         bloqueado("porta AUT@BF fechada (requer AUT)"))
        self.assertEqual(retrato(partida), antes)
        self.assertEqual(partida.estado, EstadoMapa("B", (), (), 0, 3))
        self.assertEqual(partida.historico.tamanho(), 1)
        self.assertEqual(list(partida.trilha.iterar()), ["B"])

        atras = SessaoManual(carregar_cenario(PISTA_ATRAS_DA_PORTA))
        self.assertEqual(atras.jogar(mover("B")),
                         bloqueado("porta AUT@AB fechada (requer AUT)"))
        self.assertEqual(atras.historico.tamanho(), 0)

        curto = SessaoManual(carregar_cenario("s1", energia_inicial=1))
        self.assertEqual(curto.jogar(mover("B")), ACEITO)
        self.assertEqual(curto.jogar(mover("D")), bloqueado("energia insuficiente"))
        self.assertEqual(list(curto.historico.iterar()), [EstadoMapa("A", (), (), 0, 1)])

    # C105: três desfazer voltam ao começo, tirando o fim da trilha
    def test_c105(self):
        partida = sessao("s1", "B", "A", "C")
        removidos = []
        original = partida.trilha.remover_fim

        def anotar():
            removidos.append(original())
            return removidos[-1]

        partida.trilha.remover_fim = anotar
        for _ in range(3):
            self.assertEqual(partida.desfazer(), ACEITO)
        self.assertEqual(partida.estado, EstadoMapa("A", (), (), 0, 6))
        self.assertTrue(partida.historico.vazia())
        self.assertEqual(partida.trilha.tamanho(), 0)
        self.assertEqual(removidos, ["C", "A", "B"])

    # C106: desfazer sem histórico é recusado sem exceção
    def test_c106(self):
        partida = SessaoManual(carregar_cenario("s1"))
        antes = retrato(partida)
        self.assertEqual(partida.desfazer(), bloqueado("nada a desfazer"))
        self.assertEqual(retrato(partida), antes)

    # C107: reiniciar só mexe na própria fase
    def test_c107(self):
        progresso = Progresso()
        progresso.conceder(1)
        progresso.conceder(2)
        primeira = sessao("s0", "B", "D", progresso=progresso)
        outra = sessao("s1", "B", progresso=progresso)
        self.assertEqual(primeira.reiniciar(), ACEITO)
        self.assertEqual(primeira.estado, EstadoMapa("A", (), (), 0, 4))
        self.assertTrue(primeira.historico.vazia())
        self.assertEqual(primeira.trilha.tamanho(), 0)
        self.assertEqual(outra.estado, EstadoMapa("B", (), (), 0, 5))
        self.assertEqual(outra.historico.tamanho(), 1)
        self.assertEqual(progresso.selos, [1, 2])

    # C108: chegar a F com AUT é o objetivo
    def test_c108(self):
        partida = sessao("s1", "B", "D")
        self.assertFalse(partida.concluida)
        self.assertEqual(partida.jogar(mover("F")), OBJETIVO)
        self.assertTrue(partida.concluida)

    # C109: fase concluída recusa jogada e desfazer; reiniciar volta a valer
    def test_c109(self):
        progresso = Progresso()
        progresso.conceder(4)
        partida = sessao("s1", "B", "D", "F", progresso=progresso)
        antes = retrato(partida)
        for tentativa in (lambda: partida.jogar(mover("D")), lambda: partida.jogar(mover("Z")),
                          partida.desfazer):
            self.assertEqual(tentativa(), bloqueado("fase concluída"))
            self.assertEqual(retrato(partida), antes)
        self.assertTrue(partida.concluida)
        self.assertEqual(partida.estado.pos, "F")
        self.assertEqual(partida.reiniciar(), ACEITO)
        self.assertFalse(partida.concluida)
        self.assertEqual(partida.jogar(mover("B")), ACEITO)
        self.assertEqual(progresso.selos, [4])

    # C110: histórico é uma Pilha de estados anteriores; trilha, uma ListaDupla de destinos
    def test_c110(self):
        partida = sessao("s1")
        self.assertIsInstance(partida.historico, Pilha)
        self.assertIsInstance(partida.trilha, ListaDupla)
        self.assertEqual(partida.trilha.tamanho(), 0)
        inicial = partida.estado
        partida.jogar(mover("B"))
        meio = partida.estado
        partida.jogar(mover("D"))
        self.assertEqual(list(partida.historico.iterar()), [meio, inicial])
        self.assertEqual(list(partida.trilha.iterar()), ["B", "D"])

    # C111: registro nulo não entra no histórico
    def test_c111(self):
        fase = FaseDeMarcar()
        partida = SessaoManual(fase)
        self.assertEqual(partida.jogar({"tipo": "MARCAR"}), ACEITO)
        self.assertEqual(partida.historico.tamanho(), 0)
        self.assertEqual(partida.desfazer(), bloqueado("nada a desfazer"))
        self.assertEqual(fase.desfeitos, [])

    # C112: as saídas dizem o que validar diz; concluída, todas fechadas
    def test_c112(self):
        partida = sessao("s0", "B")
        self.assertEqual(partida.saidas(), [
            (mover("A"), True, None), (mover("D"), True, None),
            (mover("F"), False, "porta AUT@BF fechada (requer AUT)")])
        concluida = sessao("s1", "B", "D", "F")
        self.assertEqual(concluida.saidas(), [(mover("D"), False, "fase concluída"),
                                              (mover("E"), False, "fase concluída")])

    # C113: no objetivo, o selo novo é concedido e anunciado
    def test_c113(self):
        progresso, eventos, fase = Progresso(), [], FaseDeUmPasso()
        partida = SessaoManual(fase, progresso)
        self.assertEqual(partida.jogar({"tipo": "AVANCAR"}, ao_evento=eventos.append), OBJETIVO)
        self.assertEqual(fase.consultas_de_selo, [partida])
        self.assertEqual(progresso.selos, [3])
        self.assertEqual(eventos, [{"t": "selo", "i": 3}])
        eventos.clear()
        partida.reiniciar()
        self.assertEqual(partida.jogar({"tipo": "AVANCAR"}, ao_evento=eventos.append), OBJETIVO)
        self.assertEqual(eventos, [])
        self.assertEqual(progresso.selos, [3])
        sem_progresso = SessaoManual(FaseDeUmPasso())
        self.assertEqual(sem_progresso.jogar({"tipo": "AVANCAR"}, ao_evento=eventos.append),
                         OBJETIVO)
        self.assertEqual(eventos, [])

        progresso = Progresso()
        for nome, rota in (("s0", "BDBF"), ("s1", "BDF")):
            with self.subTest(cenario=nome):
                eventos = []
                partida = sessao(nome, progresso=progresso)
                for destino in rota:
                    resposta = partida.jogar(mover(destino), ao_evento=eventos.append)
                self.assertEqual(resposta, OBJETIVO)
                self.assertIsNone(partida.fase.selo(partida))
                self.assertEqual(progresso.selos, [])
                self.assertNotIn("selo", [evento["t"] for evento in eventos])

    # C114: cada comando é registrado e os eventos chegam à fase
    def test_c114(self):
        chamadas, eventos = [], []
        partida = sessao("s1", ao_registrar=lambda acao, resultado: chamadas.append(
            (acao, resultado)))
        partida.jogar(mover("B"), ao_evento=eventos.append)
        partida.desfazer(ao_evento=eventos.append)
        partida.reiniciar()
        self.assertEqual(chamadas, [(mover("B"), "ACEITO"), ({"tipo": "DESFAZER"}, "ACEITO"),
                                    ({"tipo": "REINICIAR"}, "ACEITO")])
        self.assertEqual(eventos, [{"t": "andar", "de": "A", "para": "B", "energia": 5},
                                   {"t": "andar", "de": "B", "para": "A", "energia": 6}])
        chamadas.clear()
        partida.jogar(mover("F"))
        partida.desfazer()
        for destino in "BDF":
            partida.jogar(mover(destino))
        self.assertEqual([resultado for _, resultado in chamadas],
                         ["BLOQUEADO", "BLOQUEADO", "ACEITO", "ACEITO", "OBJETIVO"])

    # C115: o modo manual aceita exatamente os sucessores do solver
    def test_c115(self):
        for nome, total in (("s0", 10), ("s1", 37)):
            with self.subTest(cenario=nome):
                fase = carregar_cenario(nome)
                caminhos = {fase.estado_inicial(): []}
                fecho = [fase.estado_inicial()]  # sem expandir os estados-objetivo
                for estado in fecho:  # a lista cresce durante o percurso
                    def tentar(acao):
                        partida = sessao(nome, *caminhos[estado])
                        self.assertEqual(partida.estado, estado)
                        return partida.jogar(acao), partida.estado

                    candidatas = fase.acoes_candidatas(estado)
                    por_vertice = [mover(v) for v in fase.vertices]
                    if fase.objetivo(estado):
                        for acao in [*candidatas, *por_vertice]:
                            self.assertEqual(tentar(acao)[0], bloqueado("fase concluída"))
                        continue
                    esperadas = sucessores(fase, estado)
                    for acoes in (candidatas, por_vertice):
                        tentativas = [(acao, *tentar(acao)) for acao in acoes]
                        self.assertEqual([(acao, novo) for acao, resposta, novo in tentativas
                                          if resposta.resultado != "BLOQUEADO"], esperadas)
                    for acao, novo in esperadas:
                        if novo not in caminhos:
                            caminhos[novo] = [*caminhos[estado], acao["destino"]]
                            fecho.append(novo)
                self.assertEqual(len(fecho), total)

    # C116: o roteiro de S0 pela entrada padrão e os comandos da fase
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c116(self):
        processo = rodar("--texto", entrada=ROTEIRO_S0)
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(resultados(processo.stdout), RESULTADOS_S0)
        self.assertEqual(processo.stderr, "")

        for jogada in ("b", "B", "mover B", "MOVER b"):
            with self.subTest(jogada=jogada):
                saida = rodar("--texto", entrada=f"1\n3\ns0\n{jogada}\nvoltar\n0\n").stdout
                self.assertEqual(resultados(saida), ["ACEITO"])
                self.assertIn("Trilha: A → B", saida)

        saida = rodar("--texto", entrada="1\n3\ns1\nB\ndesfazer\ndesfazer\nvoltar\n0\n").stdout
        self.assertEqual(resultados(saida), ["ACEITO", "ACEITO", "BLOQUEADO: nada a desfazer"])
        self.assertEqual(re.findall(r"Trilha: .*", saida)[-1], "Trilha: A")
        saida = rodar("--texto", entrada="1\n3\ns1\nB\nreiniciar\nvoltar\n0\n").stdout
        self.assertEqual(re.findall(r"Trilha: .*", saida)[-1], "Trilha: A")
        simples = rodar("--texto", entrada="1\n3\ns1\nvoltar\n0\n").stdout
        extras = rodar("--texto", entrada="1\n3\ns1\nestado\najuda\nvoltar\n0\n").stdout
        self.assertEqual(extras.count("FASE 3 ·"), simples.count("FASE 3 ·") + 1)
        self.assertIn(telas.texto_ajuda(), extras)
        self.assertNotIn("comando desconhecido", extras)

        # "voltar" leva de volta ao menu Jogar (RF01, critérios 430 e 433), onde 9 é inválida
        saida = rodar("--texto", entrada="1\n3\ns0\npular\nvoltar\n9\n0\n").stdout
        self.assertIn("comando desconhecido: pular", saida)
        self.assertIn("opção inválida: escolha 1, 2, 3, 4, 5, 6, s, c ou 0", saida)

    # C117: fim da entrada encerra com 0
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c117(self):
        for entrada in ("", "1\n3\n", "1\n3\ns0\n", "1\n3\ns0\nB\n"):
            with self.subTest(entrada=entrada):
                processo = rodar("--texto", entrada=entrada)
                self.assertEqual(processo.returncode, 0, processo.stderr)
                self.assertNotIn("Traceback", processo.stderr)

    # C118: o que a tela da Fase 3 mostra
    def test_c118(self):
        partida = sessao("s0", "B")
        recusa = partida.jogar(mover("F"))
        tela = telas.tela_mapa(partida, [], recusa)
        for trecho in ("FASE 3 · O MAPA DAS SEÇÕES", "[1 ][2 ][3 ][4 ][5 ]", "Posição: B",
                       "Pistas: nenhuma", "Portas liberadas: nenhuma", "3 de 4", "Trilha: A → B",
                       "A: livre", "D: livre", "F: porta AUT@BF fechada (requer AUT)",
                       "BLOQUEADO: porta AUT@BF fechada (requer AUT)"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, tela)
        depois = telas.tela_mapa(sessao("s0", "B", "D"), [2, 5], ACEITO)
        for trecho in ("[1 ][2✓][3 ][4 ][5✓]", "Pistas: AUT", "Portas liberadas: AUT@BF",
                       "2 de 4", "Trilha: A → B → D", "Resultado: ACEITO"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, depois)
        for nome, marcas in (("s0", ["D (AUT)", "[AUT]"]),
                             ("s1", ["D (AUT)", "E (SEQ)", "[AUT]"])):
            with self.subTest(desenho=nome):
                mapa = carregar_cenario(nome)
                desenho = telas.desenho(mapa)
                self.assertTrue(desenho.isascii())
                for trecho in [*mapa.vertices, *marcas]:
                    self.assertIn(trecho, desenho)
                self.assertIn(desenho, telas.tela_mapa(sessao(nome), [], None))

        ajuda = telas.texto_ajuda()
        for comando in ("desfazer", "reiniciar", "estado", "ajuda", "voltar", "mover"):
            self.assertIn(comando, ajuda)
        modelos = [*dominio_mapa.MENSAGENS.items(), *dominio_sessao.MENSAGENS.items()]
        for chave, modelo in modelos:
            if chave != "abertura":
                for pedaco in filter(None, re.split(r"\{\w+\}", modelo)):
                    with self.subTest(chave=chave, pedaco=pedaco):
                        self.assertIn(pedaco, ajuda)

        saida = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO("1\n3\ns0\najuda\n")), redirect_stdout(saida):
            self.assertEqual(cli.principal(["--texto"]), 0)
        texto = saida.getvalue()
        abertura = dominio_mapa.MENSAGENS["abertura"]
        self.assertIn(abertura, texto)
        self.assertLess(texto.index(abertura), texto.index("FASE 3 · O MAPA DAS SEÇÕES"))
        self.assertIn(ajuda, texto)

    # C119: sem sorted, sort ou conjunto na sessão, no progresso e na interface de texto
    def test_c119(self):
        for modulo in ("dominio/sessao.py", "dominio/progresso.py", "interface/cli.py",
                       "interface/telas.py"):
            with self.subTest(modulo=modulo):
                self.assertEqual(usos_no_modulo(modulo), [])

    # C120: nota de T04 e linha de T04 no registro de IAG
    def test_c120(self):
        secao = secao_apresentacao((NOTAS / "T04.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("pilha", "O(1)", "DEC-05", "ListaDupla", "remover_fim", "T-INT-01",
                        "mesmas regras", "urna_logica/dominio/sessao.py",
                        "urna_logica/dominio/progresso.py", "urna_logica/interface/cli.py",
                        "urna_logica/interface/telas.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = linhas_da_tarefa("T04")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T04")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
