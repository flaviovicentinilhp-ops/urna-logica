"""T05 (S20): os visitados sobre a AVL, o índice da busca (design §8)."""

import os
import unittest

from tests.apoio_cli import rodar
from tests.apoio_docs import NOTAS, linhas_da_tarefa, secao_apresentacao
from urna_logica.algoritmos.busca import bfs, dfs, dfs_iterativa, sucessores
from urna_logica.algoritmos.visitados import Visitados, VisitadosAVL, VisitadosLista
from urna_logica.dominio.mapa import carregar_cenario
from urna_logica.estruturas.arvore_busca import ArvoreBusca

ZERADAS = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
# Ordens de visita de T-S0-03, T-S1-09 e o começo da de T-S1-10.
VISITA_BFS_S0 = ("(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) (A,∅,e0) "
                 "(D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)")
VISITA_BFS_S1 = ("(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) "
                 "(C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)")
INICIO_DFS_S1 = ("(A,∅,e6) (B,∅,e5) (A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) "
                 "(D,{AUT},e0)")
LINHA_AVL = ("AVL dos visitados: {} chaves, altura {}, rotações LL {}, RR {}, LR {}, RL {} "
             "({} primitivas)")


def rota(resultado):
    return "-".join(estado.pos for estado in resultado["rota"].iterar())


def visita(fase, resultado):
    return " ".join(fase.rotulo(fase.estado_da_chave(c)) for c in resultado["ordem_visita"])


def contagens(resultado):
    metricas = resultado["metricas"]
    return tuple(metricas[nome] for nome in
                 ("descobertos", "visitados", "expandidos", "duplicados"))


def indice(visitados):
    """(chaves, altura, rotações por caso, primitivas) do índice dos visitados."""
    medidas = visitados.metricas_indice()
    return (visitados.tamanho(), medidas["altura_avl"], medidas["rotacoes"],
            medidas["rotacoes_primitivas"])


def da_avl(metricas):
    return {nome: metricas[nome] for nome in ("altura_avl", "rotacoes", "rotacoes_primitivas")}


def fecho(fase):
    """Chaves de todos os estados alcançáveis, calculadas no teste com `sucessores`."""
    estados = [fase.estado_inicial()]
    chaves = [fase.chave(estados[0])]
    for estado in estados:  # a lista cresce enquanto é percorrida
        for _, novo in sucessores(fase, estado):
            if fase.chave(novo) not in chaves:
                chaves.append(fase.chave(novo))
                estados.append(novo)
    return chaves


class TestVisitados(unittest.TestCase):
    # C308: chave nova é guardada, passa a constar e conta no tamanho
    def test_c308(self):
        visitados = VisitadosAVL()
        self.assertIsInstance(visitados, Visitados)
        self.assertEqual(visitados.tamanho(), 0)
        chaves = ((3, 1, 0, 0, 4), (3, 0, 0, 0, 4), (0, 0, 0, 0, 6))
        for quantas, chave in enumerate(chaves, 1):
            with self.subTest(chave=chave):
                self.assertIs(visitados.contem(chave), False)
                self.assertIs(visitados.adicionar(chave, object()), True)
                self.assertIs(visitados.contem(chave), True)
                self.assertEqual(visitados.tamanho(), quantas)

    # C309: chave repetida é recusada e o primeiro nó continua sendo o dela
    def test_c309(self):
        visitados = VisitadosAVL()
        primeiro, segundo = object(), object()
        visitados.adicionar((3, 1, 0, 0, 4), primeiro)
        self.assertIs(visitados.adicionar((3, 1, 0, 0, 4), segundo), False)
        self.assertEqual(visitados.tamanho(), 1)
        self.assertIs(visitados.obter((3, 1, 0, 0, 4)), primeiro)
        self.assertIsNone(visitados.obter((3, 1, 0, 0, 5)))

    # C310: a mesma configuração com energia maior ou igual domina
    def test_c310(self):
        visitados = VisitadosAVL()
        visitados.adicionar((3, 1, 0, 0, 6), object())
        for energia in (5, 6):
            with self.subTest(energia=energia):
                self.assertIs(visitados.dominado((3, 1, 0, 0, energia)), True)

    # C311: menos energia, ou outra configuração, não domina
    def test_c311(self):
        casos = ((((3, 1, 0, 0, 4),), (3, 1, 0, 0, 5)),
                 (((3, 1, 0, 0, 6), (3, 2, 0, 0, 0)), (3, 1, 0, 0, 7)))
        for guardadas, consulta in casos:
            with self.subTest(guardadas=guardadas, consulta=consulta):
                visitados = VisitadosAVL()
                for chave in guardadas:
                    visitados.adicionar(chave, object())
                self.assertIs(visitados.dominado(consulta), False)

    # C312: a lista e a AVL respondem igual a todas as chaves de S1
    def test_c312(self):
        fase = carregar_cenario("s1")
        descobertas = bfs(fase, visitados=VisitadosLista())["ordem_descoberta"]
        self.assertEqual(len(descobertas), 17)
        lista, avl = VisitadosLista(), VisitadosAVL()
        for chave in descobertas:
            lista.adicionar(chave, None)
            avl.adicionar(chave, None)
        chaves = fecho(fase)
        self.assertEqual(len(chaves), 37)
        for chave in chaves:
            with self.subTest(chave=chave):
                self.assertIs(avl.contem(chave), lista.contem(chave))
                self.assertIs(avl.dominado(chave), lista.dominado(chave))
        self.assertEqual(sum(avl.contem(chave) for chave in chaves), 17)

    # C313: BFS de S0 com a AVL observada: mesmos resultados e duas rotações conhecidas
    def test_c313(self):
        eventos = []
        fase = carregar_cenario("s0")
        visitados = VisitadosAVL(ao_evento=eventos.append)
        resultado = bfs(fase, visitados=visitados)
        self.assertEqual(rota(resultado), "A-B-D-B-F")
        self.assertEqual(contagens(resultado), (10, 10, 9, 1))
        self.assertEqual(resultado["metricas"]["max_fronteira"], 4)
        self.assertEqual(visita(fase, resultado), VISITA_BFS_S0)
        self.assertEqual(indice(visitados), (10, 4, dict(ZERADAS, RR=1, LR=1), 3))
        self.assertEqual([(e["caso"], e["no"]) for e in eventos if e["t"] == "rotacao"],
                         [("RR", (0, 0, 0, 0, 4)), ("LR", (2, 1, 1, 0, 2))])

    # C314: sem balanceamento, as mesmas chaves na mesma ordem dão árvores mais altas
    def test_c314(self):
        for cenario, busca, altura in (("s0", bfs, 5), ("s1", bfs, 7), ("s1", dfs, 6)):
            with self.subTest(cenario=cenario, busca=busca.__name__):
                arvore = ArvoreBusca()
                for chave in busca(carregar_cenario(cenario))["ordem_descoberta"]:
                    arvore.inserir(chave)
                self.assertEqual(arvore.altura(), altura)

    # C315: BFS de S1 com a AVL: 17 chaves, mas 11 visitados
    def test_c315(self):
        fase = carregar_cenario("s1")
        visitados = VisitadosAVL()
        resultado = bfs(fase, visitados=visitados)
        self.assertEqual(rota(resultado), "A-B-D-F")
        self.assertEqual(contagens(resultado), (17, 11, 10, 7))
        self.assertEqual(resultado["metricas"]["max_fronteira"], 7)
        self.assertEqual(visita(fase, resultado), VISITA_BFS_S1)
        self.assertEqual(indice(visitados), (17, 5, dict(ZERADAS, LL=1, RR=4, LR=1), 7))

    # C316: DFS de S1 com a AVL: 16 chaves
    def test_c316(self):
        fase = carregar_cenario("s1")
        visitados = VisitadosAVL()
        resultado = dfs(fase, visitados=visitados)
        self.assertEqual(rota(resultado), "A-B-A-B-D-F")
        self.assertEqual(contagens(resultado), (16, 16, 15, 5))
        self.assertEqual(resultado["metricas"]["prof_max"], 6)
        self.assertTrue(visita(fase, resultado).startswith(INICIO_DFS_S1))
        self.assertEqual(indice(visitados), (16, 5, dict(ZERADAS, LL=2, RR=2, RL=3), 10))

    # C317: as métricas da busca trazem a altura e as rotações do índice
    def test_c317(self):
        for cenario in ("s0", "s1"):
            for busca in (bfs, dfs, dfs_iterativa):
                with self.subTest(cenario=cenario, busca=busca.__name__):
                    visitados = VisitadosAVL()
                    metricas = busca(carregar_cenario(cenario), visitados=visitados)["metricas"]
                    self.assertEqual(da_avl(metricas), visitados.metricas_indice())
        metricas = bfs(carregar_cenario("s1"), visitados=VisitadosAVL())["metricas"]
        self.assertEqual(da_avl(metricas), {
            "altura_avl": 5, "rotacoes": dict(ZERADAS, LL=1, RR=4, LR=1),
            "rotacoes_primitivas": 7})

    # C318: sem escolher os visitados, a busca usa a AVL, nova a cada execução
    def test_c318(self):
        fase = carregar_cenario("s1")
        for vez in (1, 2):
            with self.subTest(vez=vez):
                metricas = bfs(fase)["metricas"]
                self.assertEqual((metricas["altura_avl"], metricas["rotacoes_primitivas"]), (5, 7))

    # C319: o resolver imprime a AVL dos visitados sem mudar a rota nem as contagens
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c319(self):
        casos = (
            (("s1", "bfs"), ["rota: A-B-D-F", f"ordem de visita: {VISITA_BFS_S1}",
                             "descobertos 17", "visitados 11", "expandidos 10", "duplicados 7",
                             LINHA_AVL.format(17, 5, 1, 4, 1, 0, 7)]),
            (("s0", "bfs"), [LINHA_AVL.format(10, 4, 0, 1, 1, 0, 3)]),
            (("s1", "dfs"), [LINHA_AVL.format(16, 5, 2, 2, 0, 3, 10)]),
        )
        for argumentos, linhas in casos:
            with self.subTest(argumentos=argumentos):
                processo = rodar("resolver", *argumentos)
                self.assertEqual(processo.returncode, 0, processo.stderr)
                saida = processo.stdout.splitlines()
                for linha in linhas:
                    self.assertIn(linha, saida)

    # C320: a nota explica a aplicação da AVL, os motivos e os números; há linha de S20
    def test_c320(self):
        secao = secao_apresentacao((NOTAS / "T05.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("estados visitados", "O(log n)", "`teto`", "dominância", "determin",
                        "colisões", "17 chaves", "7 duplicados", "10 expandidos", "VisitadosAVL",
                        "urna_logica/algoritmos/visitados.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        for padrao in (r"S0[^\n]*altura 4[^\n]*contra 5", r"S1[^\n]*altura 5[^\n]*contra 7"):
            with self.subTest(padrao=padrao):
                self.assertRegex(secao, padrao)
        linhas = [linha for linha in linhas_da_tarefa("T05") if linha[2].startswith("T05 (S20):")]
        self.assertTrue(linhas, "docs/uso_iag.md sem a linha de T05 (S20)")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(linha[0].isdigit(), linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
