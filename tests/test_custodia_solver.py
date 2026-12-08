"""T07 (S18): a dica e o solver da custódia respondem com as mesmas regras do jogo."""

import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_custodia import (SOLUCAO, TRANSFERENCIAS, acao, apos, caminhos_alcancaveis,
                                  custodia, jogar, retrato)
from urna_logica.algoritmos.busca import analisar_espaco, bfs, dfs, dfs_iterativa, sucessores
from urna_logica.dominio.fase2 import Fase2, carregar_custodia
from urna_logica.interface import cli

ROTA = ["GUARDAR(E1)", "ACEITAR(E2)", "ARQUIVAR(E3)", "ACEITAR(E4)", "ARQUIVAR(E5)",
        "RETIRAR(E1)", "ACEITAR(E6)"]
ANALISE_NO_TEXTO = ("estados alcançáveis 32", "ações na solução mínima 7", "soluções mínimas 2",
                    "estados sem ação válida 9", "estados sem saída 18")


def contadores(estado):
    return estado.insercoes_lista, estado.remocoes_lista, estado.devolucoes_frente


def rota_jogada(fase, resultado):
    """As ações da busca, refeitas pelas regras, com o item que cada uma move."""
    registros = jogar(fase, fase.estado_inicial(), *[a["tipo"] for a in resultado["acoes"]])
    return [f"{tipo}({item})" for tipo, item, _, _ in registros]


def metricas(resultado, *nomes):
    return tuple(resultado["metricas"][nome] for nome in nomes)


class TestCustodiaSolver(unittest.TestCase):
    def setUp(self):
        self.fase = carregar_custodia()

    # C279: a chave é (desenfileirados, pilha da base ao topo, tamanho da custódia)
    def test_c279(self):
        self.assertEqual(self.fase.chave(self.fase.estado_inicial()), (0, (), 0))
        estado = apos(self.fase, "GUARDAR", "ACEITAR", "GUARDAR")
        self.assertEqual(self.fase.chave(estado), (3, ("E1", "E3"), 1))
        chaves = []
        for caminho in caminhos_alcancaveis(self.fase):
            estado = apos(self.fase, *caminho)
            chaves.append(self.fase.chave(estado))
            with self.subTest(caminho=caminho):
                refeito = self.fase.estado_da_chave(chaves[-1])
                self.assertEqual(retrato(refeito), retrato(estado))
        self.assertEqual(len(chaves), 32)
        self.assertEqual(len({*chaves}), 32)

    # C280: depois de enterrar E1 sob E3, a dica diz que não há saída
    def test_c280(self):
        estado = apos(self.fase, "GUARDAR", "ACEITAR", "GUARDAR")
        self.assertEqual(self.fase.dica(estado), (False, "sem saída"))
        self.assertFalse(self.fase.sem_jogadas(estado))
        self.assertTrue(self.fase.validar(estado, acao("ACEITAR"))[0])

    # C281: depois de desfazer, e nos outros casos, há solução ou não conforme o estado
    def test_c281(self):
        estado = self.fase.estado_inicial()
        registros = jogar(self.fase, estado, "GUARDAR", "ACEITAR", "GUARDAR")
        self.fase.desfazer(estado, registros[-1])
        self.assertEqual(retrato(estado)[1], ["E1"])
        self.assertEqual(self.fase.dica(estado), (True, "há solução"))
        self.assertEqual(self.fase.dica(self.fase.estado_inicial()), (True, "há solução"))
        self.assertEqual(self.fase.dica(apos(self.fase, *SOLUCAO)), (True, "há solução"))
        preso = apos(self.fase, "GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR",
                     "GUARDAR", "ACEITAR")
        self.assertEqual(retrato(preso)[1], ["E5"])
        self.assertEqual(self.fase.dica(preso), (False, "sem saída"))

    # C282: a dica não mexe no estado nem avisa o observador do jogo
    def test_c282(self):
        aplicar = Fase2.aplicar
        observadores = []

        def espiar(fase, estado, jogada, ao_evento=None):
            observadores.append(ao_evento)
            return aplicar(fase, estado, jogada, ao_evento)

        for caminho in ((), ("GUARDAR", "ACEITAR", "ARQUIVAR"), ("GUARDAR", "ACEITAR", "GUARDAR")):
            with self.subTest(caminho=caminho):
                eventos = []
                estado = self.fase.estado_inicial()
                for tipo in caminho:
                    self.fase.aplicar(estado, acao(tipo), ao_evento=eventos.append)
                antes = retrato(estado), contadores(estado), len(eventos)
                with mock.patch.object(Fase2, "aplicar", espiar):
                    self.fase.dica(estado)
                self.assertEqual((retrato(estado), contadores(estado), len(eventos)), antes)
        self.assertTrue(observadores)
        self.assertEqual([o for o in observadores if o is not None], [])

    # C283: o espaço inteiro, com várias capacidades e outro alvo
    def test_c283(self):
        casos = (
            ({}, (32, 7, 2, 9, 18)),
            ({"capacidade": 1}, (12, 7, 2, 1, 2)),
            ({"capacidade": 2}, (22, 7, 2, 4, 8)),
            ({"capacidade": 6}, (45, 7, 2, 13, 31)),
            ({"alvo": ["E4", "E2"]}, (57, 7, 3, 18, 44)),
        )
        for trocas, esperado in casos:
            with self.subTest(trocas=trocas):
                analise = analisar_espaco(custodia(**trocas))
                self.assertEqual(tuple(analise[nome] for nome in (
                    "alcancaveis", "minimo_de_acoes", "solucoes_minimas", "sem_acao_valida",
                    "sem_saida")), esperado)

    # C284: a BFS acha a solução mínima com os números do plano
    def test_c284(self):
        resultado = bfs(self.fase)
        self.assertTrue(resultado["sucesso"])
        self.assertEqual(rota_jogada(self.fase, resultado), ROTA)
        self.assertEqual(
            metricas(resultado, "descobertos", "visitados", "expandidos", "duplicados",
                     "max_fronteira"), (32, 29, 28, 7, 9))

    # C285: a DFS acha a mesma rota e a iterativa visita os mesmos estados na mesma ordem
    def test_c285(self):
        resultado = dfs(self.fase)
        self.assertEqual(rota_jogada(self.fase, resultado), ROTA)
        self.assertEqual(
            metricas(resultado, "descobertos", "visitados", "expandidos", "duplicados",
                     "prof_max"), (18, 18, 17, 2, 7))
        iterativa = dfs_iterativa(self.fase)
        self.assertEqual(len(iterativa["ordem_visita"]), 18)
        self.assertEqual(iterativa["ordem_visita"], resultado["ordem_visita"])

    # C286: o solver gera exatamente as ações que as regras do jogo aceitam
    def test_c286(self):
        pares = 0
        for caminho in caminhos_alcancaveis(self.fase):
            estado = apos(self.fase, *caminho)
            antes = retrato(estado)
            validas = [acao(t) for t in TRANSFERENCIAS if self.fase.validar(estado, acao(t))[0]]
            geradas = sucessores(self.fase, estado)
            pares += len(validas)
            with self.subTest(caminho=caminho):
                self.assertEqual([jogada for jogada, _ in geradas], validas)
                self.assertEqual(retrato(estado), antes)
        self.assertEqual(pares, 40)
        self.assertEqual([jogada for jogada, _ in sucessores(self.fase,
                                                             self.fase.estado_inicial())],
                         [acao("GUARDAR")])
        eventos = []
        for busca in (bfs, dfs, dfs_iterativa):
            busca(self.fase, ao_evento=eventos.append)
        self.assertTrue(eventos)
        self.assertNotIn("transferir", [evento["t"] for evento in eventos])

    # C287: o comando resolver mostra a rota, as métricas e a análise
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c287(self):
        casos = (
            ("bfs", ("descobertos 32", "visitados 29", "expandidos 28", "duplicados 7",
                     "max_fronteira 9")),
            ("dfs", ("descobertos 18", "visitados 18", "expandidos 17", "duplicados 2",
                     "prof_max 7")),
        )
        for algoritmo, numeros in casos:
            with self.subTest(algoritmo=algoritmo):
                processo = rodar("resolver", "custodia", algoritmo)
                self.assertEqual(processo.returncode, 0, processo.stderr)
                linhas = processo.stdout.splitlines()
                self.assertIn(", ".join(ROTA), processo.stdout)
                for linha in (*numeros, *ANALISE_NO_TEXTO):
                    self.assertIn(linha, linhas)

    # C288: dominância não vale para a custódia: recusa no stderr, sem rodar a busca
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c288(self):
        mensagem = "política de dominância não vale para a custódia: o estado não tem energia"
        for algoritmo in ("bfs", "dfs"):
            with self.subTest(algoritmo=algoritmo):
                processo = rodar("resolver", "custodia", algoritmo, "--politica", "dominancia")
                self.assertEqual(processo.returncode, 2, processo.stdout)
                self.assertEqual(processo.stderr.strip(), mensagem)
                self.assertEqual(processo.stdout, "")
        erros, saida = io.StringIO(), io.StringIO()
        proibido = mock.Mock(side_effect=AssertionError("a busca rodou"))
        with mock.patch.dict(cli.ALGORITMOS, {"bfs": proibido}), redirect_stderr(erros), \
                redirect_stdout(saida):
            codigo = cli.principal(["resolver", "custodia", "bfs", "--politica", "dominancia"])
        self.assertEqual(codigo, 2)
        self.assertEqual(erros.getvalue().strip(), mensagem)
        proibido.assert_not_called()


if __name__ == "__main__":
    unittest.main()
