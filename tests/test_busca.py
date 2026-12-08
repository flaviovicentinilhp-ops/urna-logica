"""T03: BFS, DFS recursiva e iterativa, visitados, árvore de busca e o comando `resolver`."""

import inspect
import os
import unittest
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_codigo import usos_no_modulo
from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao
from tests.test_mapa import PISTA_ATRAS_DA_PORTA
from urna_logica.algoritmos.busca import (NoBusca, ProblemaGrafo, alcancaveis,
                                          arvore_sem_visitados, bfs, dfs, dfs_iterativa,
                                          linhas_da_arvore, medir, nos_por_nivel, sucessores)
from urna_logica.algoritmos.visitados import Visitados, VisitadosLista
from urna_logica.dominio.mapa import carregar_cenario, validar_rota
from urna_logica.estruturas.fila import Fila
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha
from urna_logica.interface import telas

BUSCAS = (bfs, dfs, dfs_iterativa)
ROTACOES_ZERADAS = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
ARESTAS_G5 = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "E")]
ARCOS_DIAMANTE = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]
PONDERADO = {("A", "B"): 1, ("B", "F"): 10, ("A", "C"): 1, ("C", "D"): 1, ("D", "F"): 1}

VISITA_BFS_S0 = ("(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) (A,∅,e0) "
                 "(D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)")
VISITA_DFS_S0 = ("(A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0) (D,{AUT},e2) "
                 "(B,{AUT},e1) (A,{AUT},e0) (F,{AUT},e0)")
VISITA_BFS_S1 = ("(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) "
                 "(C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)")
INICIO_DFS_S1 = ("(A,∅,e6) (B,∅,e5) (A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) "
                 "(D,{AUT},e0)")
ARVORE_BFS_S0 = [
    "(A,∅,e4)", "  (B,∅,e3)", "    (A,∅,e2)", "      (B,∅,e1)", "        (A,∅,e0)",
    "        (D,{AUT},e0)", "    (D,{AUT},e2)", "      (B,{AUT},e1)", "        (A,{AUT},e0)",
    "        (F,{AUT},e0)"]


def g5(destino):
    return ProblemaGrafo(ARESTAS_G5, "A", destino, vertices="Z")


def diamante(destino):
    return ProblemaGrafo(ARCOS_DIAMANTE, "A", destino, vertices="Z", dirigido=True)


def estados_de(resultado, chaves):
    por_chave = {no.chave: no.estado for no in resultado["arvore"]}
    return [por_chave[chave] for chave in chaves]


def visitados_de(resultado):
    return estados_de(resultado, resultado["ordem_visita"])


def caminho(resultado):
    return list(resultado["rota"].iterar())


def rota_em_texto(resultado):
    return "-".join(estado.pos for estado in resultado["rota"].iterar())


def pais(resultado):
    arvore = resultado["arvore"]
    return {no.estado: arvore[no.pai].estado for no in arvore if no.pai is not None}


def rotulos(fase, chaves):
    return " ".join(fase.rotulo(fase.estado_da_chave(chave)) for chave in chaves)


def contagens(resultado):
    metricas = resultado["metricas"]
    return tuple(metricas[nome] for nome in
                 ("descobertos", "visitados", "expandidos", "duplicados"))


class VisitadosEspiao(VisitadosLista):
    def __init__(self):
        super().__init__()
        self.consultas = []
        self.adicionados = []

    def contem(self, chave):
        achou = super().contem(chave)
        self.consultas.append((chave, achou))
        return achou

    def adicionar(self, chave, no):
        self.adicionados.append(chave)
        return super().adicionar(chave, no)


def espiar(estrutura, metodo):
    """Subclasse de `estrutura` que anota o tamanho depois de cada chamada de `metodo`."""
    tamanhos = []

    def anotar(self, valor):
        resultado = getattr(estrutura, metodo)(self, valor)
        tamanhos.append(self.tamanho())
        return resultado

    return type("Espia", (estrutura,), {metodo: anotar}), tamanhos


def dfs_que_marca_ao_empilhar(fase):
    """Versão errada de propósito (T-GRA-05): marca o estado quando o põe na pilha."""
    raiz = fase.estado_inicial()
    arvore = [NoBusca(0, fase.chave(raiz), None, None, None, 0, 1, None, raiz)]
    marcadas = [fase.chave(raiz)]
    pilha = Pilha()
    pilha.empilhar(arvore[0])
    ordem_visita = []
    rota = ListaDupla()
    while not pilha.vazia():
        no = pilha.desempilhar()
        ordem_visita.append(no.chave)
        if fase.objetivo(no.estado):
            while no is not None:
                rota.inserir_inicio(no.estado)
                no = None if no.pai is None else arvore[no.pai]
            break
        novos = []
        for acao, estado in sucessores(fase, no.estado):
            chave = fase.chave(estado)
            if chave not in marcadas:
                marcadas.append(chave)
                arvore.append(NoBusca(len(arvore), chave, no.chave, no.id, acao,
                                      no.profundidade + 1, len(arvore) + 1, None, estado))
                novos.append(arvore[-1])
        for filho in reversed(novos):
            pilha.empilhar(filho)
    return {"sucesso": rota.tamanho() > 0, "rota": rota, "ordem_visita": ordem_visita,
            "arvore": arvore}


class MarcaSoPelaPosicao:
    """Fase do mapa com a chave errada de propósito (T-S0-05): só o índice do vértice."""

    def __init__(self, mapa):
        self.mapa = mapa

    def __getattr__(self, nome):
        return getattr(self.mapa, nome)

    def chave(self, estado):
        return self.mapa.vertices.index(estado.pos)


class AnotaObjetivo:
    """Fase do mapa que anota cada teste de objetivo e quantas chaves já estavam marcadas."""

    def __init__(self, mapa, espiao):
        self.mapa, self.espiao = mapa, espiao
        self.testadas, self.marcadas_no_teste = [], []

    def __getattr__(self, nome):
        return getattr(self.mapa, nome)

    def objetivo(self, estado):
        self.testadas.append(self.mapa.chave(estado))
        self.marcadas_no_teste.append(len(self.espiao.adicionados))
        return self.mapa.objetivo(estado)


def forca_bruta(fase, limite, parar_no_objetivo=True):
    """Todas as rotas válidas até `limite` movimentos que estão no objetivo, sem visitados."""
    rotas = []

    def explorar(estado, rota):
        if fase.objetivo(estado):
            rotas.append("-".join(rota))
            if parar_no_objetivo:
                return
        if len(rota) - 1 == limite:
            return
        for acao in fase.acoes_candidatas(estado):
            if fase.validar(estado, acao)[0]:
                explorar(fase.aplicar(estado, acao)[0], rota + [acao["destino"]])

    explorar(fase.estado_inicial(), [fase.inicio])
    return rotas


class TestBusca(unittest.TestCase):
    # C69: BFS em G5 visita por camadas e acha A-C-E
    def test_c069(self):
        resultado = bfs(g5("E"))
        self.assertTrue(resultado["sucesso"])
        self.assertEqual(visitados_de(resultado), list("ABCDE"))
        self.assertEqual(caminho(resultado), list("ACE"))

    def conferir_dfs_em_g5(self, busca):
        sem_saida = busca(g5("Z"))
        self.assertEqual(visitados_de(sem_saida), list("ABCED"))
        self.assertEqual(pais(sem_saida), {"B": "A", "C": "B", "E": "C", "D": "B"})
        self.assertEqual(caminho(busca(g5("E"))), list("ABCE"))

    # C70: ordem, pais e caminho da DFS recursiva em G5
    def test_c070(self):
        self.conferir_dfs_em_g5(dfs)

    # C71: a DFS iterativa certa passa; usa a pilha própria e marca ao desempilhar
    def test_c071(self):
        self.conferir_dfs_em_g5(dfs_iterativa)
        Espia, tamanhos = espiar(Pilha, "empilhar")
        espiao = VisitadosEspiao()
        with mock.patch("urna_logica.algoritmos.busca.Pilha", Espia):
            resultado = dfs_iterativa(g5("Z"), visitados=espiao)
        self.assertTrue(tamanhos, "a DFS iterativa não usou a Pilha")
        # marca ao desempilhar: a ordem de marcação é a ordem de visita
        self.assertEqual(espiao.adicionados, resultado["ordem_visita"])
        grafo = g5("E")
        parada = dfs_iterativa(grafo)  # sucessores empilhados em ordem reversa; base → topo
        self.assertEqual([grafo.estado_da_chave(c) for c in parada["fronteira_final"]], ["C", "D"])

    # C72: a versão que marca ao empilhar é reprovada pelas mesmas conferências
    def test_c072(self):
        self.assertEqual(visitados_de(dfs_que_marca_ao_empilhar(g5("Z"))), list("ABDCE"))
        with self.assertRaises(AssertionError):
            self.conferir_dfs_em_g5(dfs_que_marca_ao_empilhar)

    # C73: destino isolado termina sem sucesso depois de visitar A…E
    def test_c073(self):
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(g5("Z"))
                self.assertFalse(resultado["sucesso"])
                self.assertEqual(resultado["metricas"]["visitados"], 5)
                self.assertEqual(sorted(visitados_de(resultado)), list("ABCDE"))

    # C74: com pesos, a BFS dá menos arestas e custo maior
    def test_c074(self):
        grafo = ProblemaGrafo([(u, v, peso) for (u, v), peso in PONDERADO.items()], "A", "F")
        resultado = bfs(grafo)
        self.assertEqual(caminho(resultado), list("ABF"))
        self.assertEqual(resultado["metricas"]["comprimento"], 2)
        custo = lambda rota: sum(PONDERADO[par] for par in zip(rota, rota[1:]))
        self.assertEqual(custo(caminho(resultado)), 11)
        self.assertTrue(validar_caminho(grafo, "ACDF"))
        self.assertEqual(custo("ACDF"), 3)

    # C75: no diamante dirigido, D é descoberto uma vez, pelo pai B
    def test_c075(self):
        for busca, ordem in ((bfs, "ABCD"), (dfs, "ABDC")):
            with self.subTest(busca=busca.__name__):
                resultado = busca(diamante("Z"))
                self.assertEqual(visitados_de(resultado), list(ordem))
                self.assertEqual([no.estado for no in resultado["arvore"]].count("D"), 1)
                self.assertEqual(pais(resultado)["D"], "B")
                self.assertEqual(resultado["metricas"]["duplicados"], 1)
                self.assertEqual(caminho(busca(diamante("D"))), list("ABD"))

    # C76: BFS exata em S0
    def test_c076(self):
        m = carregar_cenario("s0")
        resultado = bfs(m)
        self.assertTrue(resultado["sucesso"])
        self.assertEqual(rota_em_texto(resultado), "A-B-D-B-F")
        self.assertEqual(contagens(resultado), (10, 10, 9, 1))
        self.assertEqual(resultado["metricas"]["max_fronteira"], 4)
        self.assertEqual(rotulos(m, resultado["ordem_visita"]), VISITA_BFS_S0)

    # C77: DFS recursiva exata em S0
    def test_c077(self):
        m = carregar_cenario("s0")
        resultado = dfs(m)
        self.assertEqual(rota_em_texto(resultado), "A-B-D-B-F")
        self.assertEqual(contagens(resultado), (10, 10, 9, 1))
        self.assertEqual(resultado["metricas"]["prof_max"], 4)
        self.assertEqual(rotulos(m, resultado["ordem_visita"]), VISITA_DFS_S0)

    # C78: com E0 = 3, S0 não tem solução
    def test_c078(self):
        for busca in (bfs, dfs):
            with self.subTest(busca=busca.__name__):
                resultado = busca(carregar_cenario("s0", energia_inicial=3))
                self.assertFalse(resultado["sucesso"])
                self.assertEqual(contagens(resultado)[:2], (6, 6))
                self.assertEqual(resultado["metricas"]["duplicados"], 0)

    # C79: marcar só pela posição reprova S0 e passa despercebido em S1
    def test_c079(self):
        self.assertFalse(bfs(MarcaSoPelaPosicao(carregar_cenario("s0")))["sucesso"])
        em_s1 = bfs(MarcaSoPelaPosicao(carregar_cenario("s1")))
        self.assertTrue(em_s1["sucesso"])
        self.assertEqual(rota_em_texto(em_s1), "A-B-D-F")

    # C80: BFS exata em S1
    def test_c080(self):
        m = carregar_cenario("s1")
        resultado = bfs(m)
        self.assertEqual(rota_em_texto(resultado), "A-B-D-F")
        self.assertEqual(contagens(resultado), (17, 11, 10, 7))
        self.assertEqual(resultado["metricas"]["max_fronteira"], 7)
        self.assertEqual(rotulos(m, resultado["ordem_visita"]), VISITA_BFS_S1)
        self.assertEqual(rotulos(m, resultado["fronteira_final"]),
                         "(C,{SEQ},e3) (A,∅,e2) (D,{AUT},e2) (E,{SEQ},e2) (A,{AUT},e2) "
                         "(E,{AUT,SEQ},e2)")

    # C81: DFS recursiva exata em S1
    def test_c081(self):
        m = carregar_cenario("s1")
        resultado = dfs(m)
        self.assertEqual(rota_em_texto(resultado), "A-B-A-B-D-F")
        self.assertEqual(len(resultado["acoes"]), 5)
        self.assertEqual(contagens(resultado), (16, 16, 15, 5))
        self.assertEqual(resultado["metricas"]["prof_max"], 6)
        self.assertEqual(rotulos(m, resultado["ordem_visita"][:8]), INICIO_DFS_S1)

    # C82: a iterativa repete a rota e a ordem da recursiva; fronteira é a pilha
    def test_c082(self):
        for nome in ("s0", "s1"):
            with self.subTest(cenario=nome):
                m = carregar_cenario(nome)
                recursiva = dfs(m)
                Espia, tamanhos = espiar(Pilha, "empilhar")
                with mock.patch("urna_logica.algoritmos.busca.Pilha", Espia):
                    iterativa = dfs_iterativa(m)
                self.assertEqual(rota_em_texto(iterativa), rota_em_texto(recursiva))
                self.assertEqual(iterativa["ordem_visita"], recursiva["ordem_visita"])
                self.assertEqual(iterativa["metricas"]["max_fronteira"], max(tamanhos))

    # C83: a força bruta acha 13 rotas e a BFS devolve uma mínima
    def test_c083(self):
        m = carregar_cenario("s1")
        rotas = forca_bruta(m, 6)
        self.assertEqual(len(rotas), 13)
        minima = min(len(rota) for rota in rotas)
        self.assertEqual([rota for rota in rotas if len(rota) == minima], ["A-B-D-F", "A-C-D-F"])
        resultado = bfs(m)
        self.assertIn(rota_em_texto(resultado), ["A-B-D-F", "A-C-D-F"])
        self.assertEqual(resultado["metricas"]["comprimento"], 3)
        # caso forte: sem parar no objetivo a contagem muda, e o 13 reprova essa versão
        self.assertEqual(len(forca_bruta(m, 6, parar_no_objetivo=False)), 17)

    # C84: toda rota devolvida passa no replay
    def test_c084(self):
        for energia in range(3, 9):
            m = carregar_cenario("s1", energia_inicial=energia)
            for busca in BUSCAS:
                with self.subTest(energia=energia, busca=busca.__name__):
                    resultado = busca(m)
                    self.assertTrue(resultado["sucesso"])
                    self.assertTrue(validar_rota(m, rota_em_texto(resultado))[0])
        curto = carregar_cenario("s1", energia_inicial=3)
        self.assertEqual(rota_em_texto(dfs(curto)), "A-B-D-F")

    # C85: com E0 = 2, S1 não tem solução
    def test_c085(self):
        m = carregar_cenario("s1", energia_inicial=2)
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                self.assertFalse(busca(m)["sucesso"])

    # C86: pista atrás da porta que a exige não tem solução
    def test_c086(self):
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(carregar_cenario(PISTA_ATRAS_DA_PORTA))
                self.assertFalse(resultado["sucesso"])
                self.assertEqual(resultado["metricas"]["visitados"], 1)

    # C87: objetivo testado ao retirar ou ao entrar; marca na descoberta
    def test_c087(self):
        m = carregar_cenario("s1")
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                espiao = VisitadosEspiao()
                anotada = AnotaObjetivo(m, espiao)
                resultado = busca(anotada, visitados=espiao)
                self.assertEqual(anotada.testadas, resultado["ordem_visita"])
                self.assertEqual(espiao.adicionados, resultado["ordem_descoberta"])
                if busca is bfs:  # A, B e C já marcados quando B é testado
                    self.assertEqual(anotada.marcadas_no_teste[1], 3)
        # caso forte: testar na descoberta daria 11 descobertos e reprovaria o critério 80
        fila, vistas = Fila(), [m.chave(m.estado_inicial())]
        fila.enfileirar(m.estado_inicial())
        achou = False
        while not achou:
            for _, novo in sucessores(m, fila.desenfileirar()):
                if m.chave(novo) not in vistas:
                    vistas.append(m.chave(novo))
                    fila.enfileirar(novo)
                    if m.objetivo(novo):
                        achou = True
                        break
        self.assertEqual(len(vistas), 11)
        self.assertNotEqual(len(vistas), bfs(m)["metricas"]["descobertos"])

    # C88: fronteira nas estruturas próprias e "já visto" só pelo Visitados
    def test_c088(self):
        m = carregar_cenario("s1")
        Espia, tamanhos = espiar(Fila, "enfileirar")
        with mock.patch("urna_logica.algoritmos.busca.Fila", Espia):
            espiao = VisitadosEspiao()
            resultado = bfs(m, visitados=espiao)
        self.assertEqual(len(tamanhos), resultado["metricas"]["descobertos"])
        self.assertEqual(max(tamanhos), 7)
        self.assertEqual(len(espiao.consultas), 23)
        achadas = [achou for _, achou in espiao.consultas]
        self.assertEqual((achadas.count(False), achadas.count(True)), (16, 7))
        Espia, tamanhos = espiar(Pilha, "empilhar")
        with mock.patch("urna_logica.algoritmos.busca.Pilha", Espia):
            dfs_iterativa(m)
        self.assertTrue(tamanhos)
        for modulo in ("algoritmos/visitados.py", "algoritmos/busca.py"):
            with self.subTest(modulo=modulo):
                self.assertEqual(usos_no_modulo(modulo), [])

    # C89: campos do resultado e a assinatura das três buscas
    def test_c089(self):
        m = carregar_cenario("s1")
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                parametros = inspect.signature(busca).parameters
                self.assertEqual(list(parametros), ["fase", "politica", "visitados", "ao_evento"])
                self.assertEqual([p.default for p in list(parametros.values())[1:]],
                                 ["exata", None, None])
                Espia, tamanhos = espiar(ListaDupla, "inserir_inicio")
                with mock.patch("urna_logica.algoritmos.busca.ListaDupla", Espia):
                    resultado = busca(m)
                for campo in ("sucesso", "rota", "acoes", "metricas", "ordem_visita",
                              "ordem_descoberta", "arvore", "fronteira_final"):
                    self.assertIn(campo, resultado)
                self.assertIsInstance(resultado["rota"], ListaDupla)
                self.assertEqual(len(tamanhos), resultado["rota"].tamanho())
                self.assertEqual(caminho(resultado)[0], m.estado_inicial())
                estado = m.estado_inicial()
                for acao in resultado["acoes"]:
                    estado = m.aplicar(estado, acao)[0]
                self.assertEqual(estado, resultado["rota"].ultimo())
                for lista in ("ordem_visita", "ordem_descoberta", "fronteira_final"):
                    self.assertIsInstance(resultado[lista], list)
                self.assertEqual([no.id for no in resultado["arvore"]],
                                 list(range(len(resultado["arvore"]))))
                self.assertTrue(all(isinstance(no, NoBusca) for no in resultado["arvore"]))

    # C90: as 12 métricas, com os vazios certos
    def test_c090(self):
        nomes = ["descobertos", "visitados", "expandidos", "duplicados", "max_fronteira",
                 "prof_max", "comprimento", "energia_gasta", "tempo_ms", "altura_avl",
                 "rotacoes", "rotacoes_primitivas"]
        s0, s1 = carregar_cenario("s0"), carregar_cenario("s1")
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                # Os zeros são da lista, como diz o critério; desde S20 o padrão é a AVL (C318).
                metricas = busca(s1, visitados=VisitadosLista())["metricas"]
                self.assertEqual(sorted(metricas), sorted(nomes))
                self.assertEqual(metricas["altura_avl"], 0)
                self.assertEqual(metricas["rotacoes"], ROTACOES_ZERADAS)
                self.assertEqual(metricas["rotacoes_primitivas"], 0)
                self.assertGreaterEqual(metricas["tempo_ms"], 0)
        self.assertIsNone(bfs(s1)["metricas"]["prof_max"])
        self.assertIsNone(dfs(s1)["metricas"]["max_fronteira"])

        class IndiceFalso(VisitadosLista):
            def metricas_indice(self):
                return {"altura_avl": 3, "rotacoes": dict(ROTACOES_ZERADAS, RR=1),
                        "rotacoes_primitivas": 1}

        metricas = bfs(s1, visitados=IndiceFalso())["metricas"]
        self.assertEqual((metricas["altura_avl"], metricas["rotacoes"]["RR"],
                          metricas["rotacoes_primitivas"]), (3, 1, 1))
        for fase, esperado in ((s0, (4, 4)), (s1, (3, 3)),
                               (carregar_cenario("s0", energia_inicial=3), (None, None))):
            metricas = bfs(fase)["metricas"]
            self.assertEqual((metricas["comprimento"], metricas["energia_gasta"]), esperado)

    # C91: a mediana dos tempos, em ms
    def test_c091(self):
        leituras = iter([0, 5_000_000, 10_000_000, 11_000_000, 20_000_000, 29_000_000,
                         30_000_000, 33_000_000, 40_000_000, 47_000_000])
        chamadas = []
        mediana = medir(chamadas.append, "fase", r=5, relogio=lambda: next(leituras))
        self.assertEqual(mediana, 5.0)
        self.assertEqual(chamadas, ["fase"] * 5)
        self.assertEqual(inspect.signature(medir).parameters["r"].default, 5)
        self.assertEqual(usos_no_modulo("algoritmos/busca.py"), [])

    # C92: cada estado descoberto vira um NoBusca; a chave repetida mantém o primeiro pai
    def test_c092(self):
        s1 = carregar_cenario("s1")
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(s1)
                arvore = resultado["arvore"]
                self.assertEqual([no.chave for no in arvore], resultado["ordem_descoberta"])
                for no in arvore:
                    self.assertEqual(no.ordem_descoberta, no.id + 1)
                    self.assertEqual(no.chave, s1.chave(no.estado))
                    if no.pai is not None:
                        self.assertEqual(no.chave_pai, arvore[no.pai].chave)
                visitadas = [no for no in arvore if no.ordem_visita is not None]
                self.assertEqual(sorted(no.ordem_visita for no in visitadas),
                                 list(range(1, len(resultado["ordem_visita"]) + 1)))
                for no in visitadas:
                    self.assertEqual(resultado["ordem_visita"][no.ordem_visita - 1], no.chave)
        no = bfs(s1)["arvore"][4]
        self.assertEqual((no.chave, no.pai, no.acao, no.profundidade, no.ordem_visita),
                         ((3, 1, 3, 0, 4), 1, {"tipo": "MOVER", "destino": "D"}, 2, 5))
        s0 = carregar_cenario("s0")
        arvore = bfs(s0)["arvore"]
        alvo = [no for no in arvore if s0.rotulo(no.estado) == "(D,{AUT},e0)"]
        self.assertEqual([s0.rotulo(arvore[no.pai].estado) for no in alvo], ["(B,∅,e1)"])

    # C93: a árvore da BFS de S0 em pré-ordem e os nós por nível
    def test_c093(self):
        m = carregar_cenario("s0")
        arvore = bfs(m)["arvore"]
        self.assertEqual(linhas_da_arvore(arvore, m.rotulo), ARVORE_BFS_S0)
        self.assertEqual(nos_por_nivel(arvore), [1, 1, 2, 2, 4])

    # C94: a árvore sem controle de visitados, com os objetivos como folhas
    def test_c094(self):
        s0, s1 = carregar_cenario("s0"), carregar_cenario("s1")
        self.assertEqual(arvore_sem_visitados(s0, 4), [1, 1, 2, 2, 5])
        self.assertEqual(arvore_sem_visitados(s1, 6), [1, 2, 5, 11, 23, 52, 105])
        movimentos = [rota.count("-") for rota in forca_bruta(s1, 6)]
        self.assertEqual((movimentos.count(3), movimentos.count(5)), (2, 11))
        nivel = [s1.estado_inicial()]
        for _ in range(6):  # expandindo os objetivos, o nível 6 teria 151 nós
            nivel = [novo for estado in nivel for _, novo in sucessores(s1, estado)]
        self.assertEqual(len(nivel), 151)

    # C95: estados alcançáveis, configurações e as invariantes I1 a I4
    def test_c095(self):
        s0 = carregar_cenario("s0")
        estados, configuracoes = alcancaveis(s0)
        self.assertEqual((len(estados), configuracoes), (10, 6))
        s1 = carregar_cenario("s1")
        estados, configuracoes = alcancaveis(s1)
        self.assertEqual((len(estados), configuracoes), (37, 18))
        self.assertEqual(estados[0], s1.estado_inicial())
        for estado in estados:
            liberadas = tuple(p for p in s1.portas if p.split("@")[0] in estado.pistas)
            self.assertEqual(estado.portas, liberadas)  # I1 (S1 não tem mecanismo)
            for _, novo in sucessores(s1, estado):
                self.assertEqual(novo.energia, estado.energia - 1)  # I2
                self.assertTrue(all(p in novo.pistas for p in estado.pistas))  # I3
                self.assertTrue(all(p in novo.portas for p in estado.portas))
                self.assertGreaterEqual(novo.k, estado.k)
        chaves = [s1.chave(estado) for estado in estados]
        self.assertEqual(len(set(chaves)), 37)  # I4
        self.assertEqual([s1.estado_da_chave(chave) for chave in chaves], estados)
        self.assertEqual(len(set(s1.rotulo(estado) for estado in estados)), 37)

    # C96: os eventos da busca batem com as métricas e refazem a árvore
    def test_c096(self):
        s1 = carregar_cenario("s1")
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                eventos = []
                resultado = busca(s1, ao_evento=eventos.append)
                raiz = resultado["arvore"][0]
                self.assertEqual(eventos[0], {"t": "descobrir", "no": 0, "pai": None, "acao": None,
                                              "chave": raiz.chave, "profundidade": 0})
                tipos = [evento["t"] for evento in eventos]
                metricas = resultado["metricas"]
                self.assertEqual(
                    tuple(tipos.count(t) for t in
                          ("descobrir", "visitar", "expandir", "duplicado", "objetivo")),
                    (*contagens(resultado), 1))
                self.assertEqual(metricas["visitados"], len(resultado["ordem_visita"]))
                arvore = resultado["arvore"]
                self.assertEqual([arvore[e["no"]].chave for e in eventos if e["t"] == "visitar"],
                                 resultado["ordem_visita"])
                for e in eventos:
                    if e["t"] == "descobrir":
                        no = arvore[e["no"]]
                        self.assertEqual((e["pai"], e["acao"], e["chave"], e["profundidade"]),
                                         (no.pai, no.acao, no.chave, no.profundidade))
                    if e["t"] == "duplicado":
                        self.assertIn(e["chave"], resultado["ordem_descoberta"])
                for i, e in enumerate(eventos):
                    if e["t"] == "visitar":
                        seguinte = eventos[i + 1]
                        self.assertIn(seguinte["t"], ("objetivo", "expandir"))
                        self.assertEqual(seguinte["no"], e["no"])
                sem_observador = busca(s1)
                for campo in ("ordem_visita", "ordem_descoberta", "fronteira_final", "acoes"):
                    self.assertEqual(sem_observador[campo], resultado[campo])
                self.assertEqual(contagens(sem_observador), contagens(resultado))
        eventos = []
        resultado = bfs(s1, ao_evento=eventos.append)
        tipos = [evento["t"] for evento in eventos]
        self.assertEqual(
            tuple(tipos.count(t) for t in
                  ("descobrir", "visitar", "expandir", "duplicado", "objetivo")),
            (17, 11, 10, 7, 1))
        primeiros = tipos[:19]
        self.assertEqual(
            tuple(primeiros.count(t) for t in ("descobrir", "visitar", "expandir", "duplicado")),
            (8, 5, 4, 2))
        # na BFS, cada expansão traz um descobrir ou um duplicado por sucessor
        for i, e in enumerate(eventos):
            if e["t"] == "expandir":
                total = len(sucessores(s1, resultado["arvore"][e["no"]].estado))
                for filho in eventos[i + 1:i + 1 + total]:
                    self.assertIn(filho["t"], ("descobrir", "duplicado"))
                    self.assertEqual(filho["pai" if filho["t"] == "descobrir" else "de"], e["no"])

    # C97: a recursão está comentada nos quatro pontos
    def test_c097(self):
        codigo = inspect.getsource(dfs)
        for comentario in ("caso-base: sucesso", "chamada recursiva", "propaga o sucesso",
                           "caso-base: falha"):
            with self.subTest(comentario=comentario):
                self.assertRegex(codigo, rf"#.*{comentario}")

    # C98: o contrato dos visitados, na versão de busca linear
    def test_c098(self):
        visitados = VisitadosLista()
        self.assertIsInstance(visitados, Visitados)
        n1, n2 = object(), object()
        self.assertTrue(visitados.adicionar((3, 1, 0, 0, 6), n1))
        casos = (((3, 1, 0, 0, 5), True), ((3, 1, 0, 0, 6), True), ((3, 1, 0, 0, 7), False),
                 ((3, 2, 0, 0, 0), False))
        for chave, esperado in casos:
            with self.subTest(chave=chave):
                self.assertIs(visitados.dominado(chave), esperado)
        self.assertFalse(visitados.adicionar((3, 1, 0, 0, 6), n2))
        self.assertIs(visitados.obter((3, 1, 0, 0, 6)), n1)
        self.assertIsNone(visitados.obter((3, 1, 0, 0, 5)))
        self.assertIs(visitados.contem((3, 1, 0, 0, 6)), True)
        self.assertIs(visitados.contem((3, 1, 0, 0, 5)), False)
        self.assertEqual(visitados.tamanho(), 1)
        self.assertEqual(visitados.metricas_indice(), {
            "altura_avl": 0, "rotacoes": ROTACOES_ZERADAS, "rotacoes_primitivas": 0})

        comparacoes = []

        class Contada(tuple):
            __hash__ = tuple.__hash__

            def __eq__(self, outra):
                comparacoes.append(outra)
                return tuple.__eq__(self, outra)

        lineares = VisitadosLista()
        for i in range(8):
            lineares.adicionar(Contada((i,)), i)
        comparacoes.clear()
        self.assertFalse(lineares.contem(Contada((99,))))
        self.assertEqual(len(comparacoes), 8)  # busca linear: uma comparação por chave

    # C99: resolver no terminal mostra a rota, a ordem de visita e as métricas
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c099(self):
        casos = (
            (("s0", "bfs"), ["rota: A-B-D-B-F", "descobertos 10", "visitados 10", "expandidos 9",
                             "duplicados 1"]),
            (("s1", "bfs"), ["rota: A-B-D-F", "descobertos 17", "visitados 11", "expandidos 10",
                             "duplicados 7", "max_fronteira 7"]),
            (("s1", "dfs"), ["rota: A-B-A-B-D-F", "descobertos 16", "visitados 16",
                             "expandidos 15", "duplicados 5", "prof_max 6"]),
            (("s1", "dfs_iterativa"), ["rota: A-B-A-B-D-F"]),
        )
        for argumentos, linhas in casos:
            with self.subTest(argumentos=argumentos):
                processo = rodar("resolver", *argumentos)
                self.assertEqual(processo.returncode, 0, processo.stderr)
                saida = processo.stdout.splitlines()
                for linha in linhas:
                    self.assertIn(linha, saida)
        simples = rodar("resolver", "s0", "bfs")
        self.assertIn(VISITA_BFS_S0, simples.stdout)
        self.assertNotIn("nós por nível", simples.stdout)
        arvore = rodar("resolver", "s0", "bfs", "--arvore")
        saida = arvore.stdout.splitlines()
        inicio = saida.index(ARVORE_BFS_S0[0])
        self.assertEqual(saida[inicio:inicio + 10], ARVORE_BFS_S0)
        self.assertIn("nós por nível: 1 1 2 2 4", saida)

    # C100: argumento errado sai no stderr com código 2; sem solução, a rota diz isso
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c100(self):
        arquivos = (("s0", "cenario_s0.json"), ("s1", "cenario_s1.json"),
                    ("s2", "cenario_s2.json"), ("s3", "cenario_s3.json"),
                    ("custodia", "custodia_fase2.json"))
        aceitos = ", ".join(nome for nome, arquivo in arquivos
                            if (RAIZ / "urna_logica" / "dados" / arquivo).is_file())
        casos = (
            (("s9", "bfs"), f"cenário desconhecido: s9 (aceitos: {aceitos})"),
            (("s0", "xyz"), "algoritmo desconhecido: xyz (aceitos: bfs, dfs, dfs_iterativa)"),
            # A lista cresceu na S23, quando "dominancia" passou a ser aceita (critérios 339 a 342).
            (("s0", "bfs", "--politica", "abc"),
             "política desconhecida: abc (aceitas: exata, dominancia)"),
            ((), "uso: python3 -m urna_logica resolver"),
            (("s0",), "uso: python3 -m urna_logica resolver"),
            (("s0", "bfs", "--politica"), "uso: python3 -m urna_logica resolver"),
        )
        for argumentos, mensagem in casos:
            with self.subTest(argumentos=argumentos):
                processo = rodar("resolver", *argumentos)
                self.assertEqual(processo.returncode, 2, processo.stdout)
                self.assertIn(mensagem, processo.stderr)
                self.assertNotIn("Traceback", processo.stderr)
        exata = rodar("resolver", "s0", "bfs", "--politica", "exata")
        self.assertEqual(exata.returncode, 0, exata.stderr)
        sem_saida = carregar_cenario("s0", energia_inicial=3)
        texto = telas.texto_resolucao(sem_saida, bfs(sem_saida))
        self.assertIn("rota: sem solução", texto.splitlines())

    # C101: nota de T03 e linha de T03 no registro de IAG
    def test_c101(self):
        secao = secao_apresentacao((NOTAS / "T03.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("S0", "S1", "visitados", "tempo", "(i)", "(ii)", "(iii)", "(iv)",
                        "T-GRA-07", "BFS foi escolhida", "caso-base", "retorno",
                        "sem visitados", "primeira solução", "urna_logica/algoritmos/busca.py",
                        "bfs", "dfs", "dfs_iterativa", "medir", "alcancaveis",
                        "arvore_sem_visitados", "urna_logica/algoritmos/visitados.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = linhas_da_tarefa("T03")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T03")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(all(linha), linha)


def validar_caminho(grafo, caminho_em_texto):
    """True se cada passo do caminho é um movimento aceito pelo grafo."""
    estado = caminho_em_texto[0]
    for destino in caminho_em_texto[1:]:
        acao = {"tipo": "MOVER", "destino": destino}
        if not grafo.validar(estado, acao)[0]:
            return False
        estado = grafo.aplicar(estado, acao)[0]
    return True


if __name__ == "__main__":
    unittest.main()
