"""T08: S2 jogado no terminal e na sessão manual, com o Selo 3 só pela partida do jogador."""

import io
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_docs import NOTAS, linhas_da_tarefa, secao_apresentacao
from tests.test_mapa import mover
from tests.test_sessao import OBJETIVO, bloqueado, resultados, sessao
from urna_logica.algoritmos.busca import bfs, dfs, sucessores
from urna_logica.dominio.mapa import EstadoMapa, carregar_cenario, validar_rota
from urna_logica.dominio.progresso import Progresso
from urna_logica.dominio.sessao import SessaoManual
from urna_logica.interface import cli, telas

SELO_3 = {"t": "selo", "i": 3}


def jogar_s2(progresso, eventos=None):
    """Partida de S2 pela rota A-H-A-B-D-F; devolve a sessão e a resposta da última jogada."""
    partida = SessaoManual(carregar_cenario("s2"), progresso)
    resposta = None
    for destino in "HABDF":
        resposta = partida.jogar(mover(destino),
                                 ao_evento=None if eventos is None else eventos.append)
    return partida, resposta


class TestTextoFase3(unittest.TestCase):
    # C333: no terminal, S2 começa em (A,∅,e8) e as três armadilhas voltam BLOQUEADO
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c333(self):
        self.assertEqual(SessaoManual(carregar_cenario("s2")).estado,
                         EstadoMapa("A", (), (), 0, 8))
        entrada = "1\n3\ns2\nH\nF\nreiniciar\nB\nD\nreiniciar\nC\nG\nvoltar\n0\n"
        processo = rodar("--texto", entrada=entrada)
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(resultados(processo.stdout), [
            "ACEITO", "BLOQUEADO: porta AUT@FH fechada (requer AUT)", "ACEITO",
            "ACEITO", "BLOQUEADO: porta PAINEL@BD fechada (requer PAINEL)", "ACEITO",
            "ACEITO", "BLOQUEADO: porta SEQ@CG fechada (requer SEQ)"])
        for linha in ("Estado: (A,∅,e8)", "Pistas: nenhuma", "Portas liberadas: nenhuma",
                      "Energia: ████████ 8 de 8"):
            with self.subTest(linha=linha):
                self.assertIn(linha, processo.stdout)

        saida = rodar("--texto", entrada="1\n3\ns9\ns0\nvoltar\n3\ns1\nvoltar\n3\ns2\nvoltar\n0\n")
        self.assertIn("cenário desconhecido: s9 (aceitos: s0, s1, s2)", saida.stdout)
        self.assertEqual(saida.stdout.count("FASE 3 · O MAPA DAS SEÇÕES"), 3)

        mapa = carregar_cenario("s2")  # o desenho do cenário (design §11.2, critério 118)
        desenho = telas.desenho(mapa)
        self.assertTrue(desenho.isascii())
        for trecho in (*mapa.vertices, "H (PAINEL)", "D (AUT)", "E (SEQ)", "[PAINEL]", "[SEQ]",
                       "[AUT]"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, desenho)
        self.assertIn(desenho, processo.stdout)

    # C334: nos 122 estados do fecho jogável de S2, a sessão aceita o que sucessores gera
    def test_c334(self):
        fase = carregar_cenario("s2")
        caminhos = {fase.estado_inicial(): []}
        fecho = [fase.estado_inicial()]  # sem expandir os estados-objetivo
        for estado in fecho:  # a lista cresce durante o percurso
            def tentar(acao):
                partida = sessao("s2", *caminhos[estado])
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
        self.assertEqual(len(fecho), 122)

    # C335: chegar a F pela partida manual concede o Selo 3, depois de refazer a rota
    def test_c335(self):
        progresso, eventos = Progresso(), []
        partida, resposta = jogar_s2(progresso, eventos)
        self.assertEqual(resposta, OBJETIVO)
        rota = ["A", *partida.trilha.iterar()]
        self.assertEqual("-".join(rota), "A-H-A-B-D-F")
        self.assertTrue(validar_rota(partida.fase, rota)[0])
        self.assertEqual(partida.fase.selo(partida), 3)
        self.assertEqual(progresso.selos, [3])
        self.assertEqual(eventos.count(SELO_3), 1)
        self.assertEqual(eventos[-1], SELO_3)

        recusa = (False, 1, "rota recusada no teste", None)
        with mock.patch("urna_logica.dominio.mapa.validar_rota", return_value=recusa):
            progresso, eventos = Progresso(), []
            _, resposta = jogar_s2(progresso, eventos)
            self.assertEqual(resposta, OBJETIVO)
            self.assertEqual(progresso.selos, [])
            self.assertNotIn(SELO_3, eventos)

    # C336: o solver chega a F mas não concede selo
    def test_c336(self):
        fase = carregar_cenario("s2")
        with mock.patch.object(Progresso, "conceder") as conceder:
            resultado = bfs(fase)
            rota = [estado.pos for estado in resultado["rota"].iterar()]
            self.assertEqual("-".join(rota), "A-C-E-G-D-F")
            self.assertTrue(validar_rota(fase, rota)[0])
            dfs(fase)
            for algoritmo in ("bfs", "dfs", "dfs_iterativa"):
                with self.subTest(algoritmo=algoritmo), redirect_stdout(io.StringIO()):
                    self.assertEqual(cli.principal(["resolver", "s2", algoritmo]), 0)
            conceder.assert_not_called()

    # C337: o selo sai uma vez só, e S0 e S1 não dão selo
    def test_c337(self):
        progresso, eventos = Progresso(), []
        partida, _ = jogar_s2(progresso, eventos)
        self.assertEqual(progresso.selos, [3])
        eventos.clear()
        original, devolvidos = progresso.conceder, []

        def anotar(selo):
            devolvidos.append((selo, original(selo)))
            return devolvidos[-1][1]

        progresso.conceder = anotar
        partida.reiniciar()
        for destino in "HABDF":
            resposta = partida.jogar(mover(destino), ao_evento=eventos.append)
        self.assertEqual(resposta, OBJETIVO)
        self.assertEqual(devolvidos, [(3, False)])
        self.assertNotIn("selo", [evento["t"] for evento in eventos])
        self.assertEqual(progresso.selos, [3])

        for nome, destinos in (("s0", "BDBF"), ("s1", "BDF")):
            with self.subTest(cenario=nome):
                progresso, eventos = Progresso(), []
                partida = SessaoManual(carregar_cenario(nome), progresso)
                for destino in destinos:
                    resposta = partida.jogar(mover(destino), ao_evento=eventos.append)
                self.assertEqual(resposta, OBJETIVO)
                self.assertEqual(progresso.selos, [])
                self.assertNotIn("selo", [evento["t"] for evento in eventos])

    # C338: a nota explica a conferência do selo e o registro de IAG cita a fatia
    def test_c338(self):
        secao = secao_apresentacao((NOTAS / "T08.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("Selo 3", "validar_rota", "sessão", "trilha", "refaz",
                        "urna_logica/dominio/mapa.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = linhas_da_tarefa("T08")
        self.assertTrue(any("S22" in " ".join(linha) for linha in linhas),
                        "docs/uso_iag.md sem a fatia S22 na linha de T08")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
