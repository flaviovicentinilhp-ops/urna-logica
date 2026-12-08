"""T08: a política de dominância no solver, o aviso JÁ EXPLORADO e as propriedades das buscas."""

import ast
import functools
import os
import unittest
from random import Random
from unittest import mock

from tests.apoio_cli import rodar, rodar_python
from tests.apoio_docs import NOTAS, linhas_da_tarefa, secao_apresentacao
from tests.test_mapa import cenario, mover
from tests.test_mapa_s2 import contagens, rota
from urna_logica.algoritmos.busca import ProblemaGrafo, bfs, dfs, dfs_iterativa
from urna_logica.algoritmos.visitados import Visitados, VisitadosAVL
from urna_logica.dominio.fase4 import Fase4
from urna_logica.dominio.mapa import carregar_cenario, validar_rota
from urna_logica.dominio.sessao import Resposta, SessaoManual
from urna_logica.estruturas.avl import AVL

ACEITO = Resposta("ACEITO", None, None)
JA_EXPLORADO = Resposta("ACEITO", None, "JÁ EXPLORADO")
BUSCAS = {
    "bfs": functools.partial(bfs),
    "bfs com dominância": functools.partial(bfs, politica="dominancia"),
    "dfs": functools.partial(dfs),
    "dfs com dominância": functools.partial(dfs, politica="dominancia"),
    "dfs iterativa": functools.partial(dfs_iterativa),
}
SEM_ENERGIA_PERDE = cenario("ABCF", ["AB", "AC", "BC", "CF"], "F", 2)  # o grafo do T-F4-06


class Espiao(VisitadosAVL):
    """Visitados da AVL que anota o que a busca perguntou."""

    def __init__(self):
        super().__init__()
        self.exatas, self.por_dominancia = [], []

    def contem(self, chave):
        self.exatas.append(chave)
        return super().contem(chave)

    def dominado(self, chave):
        self.por_dominancia.append(chave)
        return super().dominado(chave)


class TudoDominado(VisitadosAVL):
    def dominado(self, chave):
        return True


class VisitadosSemEnergia(Visitados):
    """Adaptador do teste: marca cada estado só pela configuração (pos, P, L, k), sem a energia."""

    def __init__(self):
        self._avl = VisitadosAVL()

    def contem(self, chave):
        return self._avl.contem(chave[:-1])

    def adicionar(self, chave, no):
        return self._avl.adicionar(chave[:-1], no)

    def metricas_indice(self):
        return self._avl.metricas_indice()


class VaiVem:
    """Fase de teste: vai e volta entre dois pontos gastando energia, como o mapa."""

    dominancia_manual = False
    respostas_ocultas = False

    def estado_inicial(self):
        return 0, 9  # (ponto, energia)

    def acoes_candidatas(self, estado):
        return [{"tipo": "TROCAR"}]

    def validar(self, estado, acao):
        return True, None

    def aplicar(self, estado, acao, ao_evento=None):
        return (1 - estado[0], estado[1] - 1), estado

    def desfazer(self, estado, registro, ao_evento=None):
        return registro

    def objetivo(self, estado):
        return False

    def selo(self, sessao):
        return None

    def chave(self, estado):
        return estado


class VaiVemComAviso(VaiVem):
    dominancia_manual = True


def mapa_aleatorio(rng):
    """O gerador do design §8.2: só `random()` e listas ordenadas, com curto-circuito."""
    u = rng.random

    def inteiro(a, b):
        return a + int(u() * (b - a + 1))

    n = inteiro(5, 9)
    vertices = "ABCDEFGHI"[:n]
    arestas = []

    def acrescentar(x, y):
        par = (x, y) if x < y else (y, x)
        if par not in arestas:
            arestas.append(par)

    for j in range(1, n):  # árvore geradora
        acrescentar(vertices[int(u() * j)], vertices[j])
    for _ in range(inteiro(1, n)):
        x = vertices[int(u() * n)]
        y = vertices[int(u() * n)]
        if x != y:
            acrescentar(x, y)
    arestas.sort()
    meio = vertices[1:n - 1]
    pistas = {}
    for pista in ("AUT", "SEQ"):
        if u() < 0.8:
            pistas[meio[int(u() * len(meio))]] = pista  # SEQ pode sobrescrever AUT
    requisitos = {}
    if "AUT" in pistas.values():
        requisitos[vertices[n - 1]] = "AUT"
    outros = [v for v in meio if v not in pistas]
    if "SEQ" in pistas.values() and outros and u() < 0.7:
        requisitos[outros[int(u() * len(outros))]] = "SEQ"
    portas, mecanismos = [], {}
    if outros and u() < 0.5:
        portas = [{"aresta": list(arestas[int(u() * len(arestas))]), "requisito": "PAINEL"}]
        mecanismos = {vertices[int(u() * n)]: "PAINEL"}
    return cenario(vertices, arestas, vertices[n - 1], inteiro(2, 10), pistas=pistas,
                   mecanismos=mecanismos, portas=portas, requisitos_entrada=requisitos)


@functools.cache
def mapas_aleatorios():
    rng = Random(12345)  # um só para os 400 mapas
    return tuple(mapa_aleatorio(rng) for _ in range(400))


@functools.cache
def execucoes():
    """Para cada um dos 400 mapas: o dicionário, o mapa e o resultado das cinco buscas."""
    feitas = []
    for dados in mapas_aleatorios():
        fase = carregar_cenario(dados)
        feitas.append((dados, fase, {nome: busca(fase) for nome, busca in BUSCAS.items()}))
    return tuple(feitas)


def forca_bruta(dados):
    """O mínimo de movimentos até o destino, ou None: todos os passeios de até E0 movimentos.

    Não usa nada do jogo: as regras são relidas do dicionário. Em cada comprimento os estados
    iguais são juntados, o que não elimina nenhum passeio.
    """
    vizinhos = {v["id"]: [] for v in dados["vertices"]}
    for u, v in dados["arestas"]:
        vizinhos[u].append(v)
        vizinhos[v].append(u)
    pista = {v["id"]: v.get("pista") for v in dados["vertices"]}
    paineis = {v["id"] for v in dados["vertices"] if v.get("mecanismo")}
    exige = dados["requisitos_entrada"]
    com_painel = {frozenset(porta["aresta"]) for porta in dados["portas"]}

    def chegar(v, pistas, ligado):
        return v, pistas | ({pista[v]} - {None}), ligado or v in paineis

    nivel = {chegar(dados["inicio"], frozenset(), False)}
    for movimentos in range(dados["energia_inicial"] + 1):
        if any(pos == dados["destino"] for pos, _, _ in nivel):
            return movimentos
        proximo = set()
        for pos, pistas, ligado in nivel:
            for v in vizinhos[pos]:
                exigidas = {exige.get(pos), exige.get(v)} - {None}
                if exigidas <= pistas and (ligado or frozenset((pos, v)) not in com_painel):
                    proximo.add(chegar(v, pistas, ligado))
        nivel = proximo
    return None


def resolvivel_sem_energia(fase):
    return dfs(fase, visitados=VisitadosSemEnergia())["sucesso"]


def totais():
    """(mapas com solução, conferidos pela força bruta, perdidos pela DFS sem energia)."""
    com_solucao = conferidos = perdidos = 0
    for dados in mapas_aleatorios():
        fase = carregar_cenario(dados)
        if not bfs(fase)["sucesso"]:
            continue
        com_solucao += 1
        conferidos += dados["energia_inicial"] <= 8 and forca_bruta(dados) is not None
        perdidos += not resolvivel_sem_energia(fase)
    return com_solucao, conferidos, perdidos


class TestDominancia(unittest.TestCase):
    # C339: na dominância, cada sucessor é perguntado uma vez; na exata, nunca
    def test_c339(self):
        for busca in (bfs, dfs):
            for politica in ("exata", "dominancia"):
                with self.subTest(busca=busca.__name__, politica=politica):
                    espiao, eventos = Espiao(), []
                    busca(carregar_cenario("s2"), politica=politica, visitados=espiao,
                          ao_evento=eventos.append)
                    gerados = [evento["chave"] for evento in eventos
                               if evento["t"] in ("descobrir", "duplicado")][1:]  # sem a raiz
                    if politica == "exata":
                        self.assertEqual(espiao.por_dominancia, [])
                        self.assertEqual(espiao.exatas, gerados)
                    else:
                        self.assertEqual(espiao.por_dominancia, gerados)

        podada = bfs(carregar_cenario("s2"), politica="dominancia", visitados=TudoDominado())
        self.assertFalse(podada["sucesso"])
        self.assertEqual(podada["metricas"]["descobertos"], 1)
        self.assertEqual(podada["metricas"]["duplicados"], 3)

        visitados = VisitadosAVL()
        visitados.adicionar((3, 1, 0, 0, 6), "nó")
        for energia, esperado in ((5, True), (6, True), (7, False)):
            with self.subTest(energia=energia):
                self.assertIs(visitados.dominado((3, 1, 0, 0, energia)), esperado)
        self.assertIs(visitados.dominado((3, 2, 0, 0, 0)), False)
        with mock.patch.object(AVL, "teto", autospec=True, side_effect=AVL.teto) as teto:
            visitados.dominado((3, 1, 0, 0, 4))
        self.assertEqual(teto.call_args.args[1:], ((3, 1, 0, 0, 4),))

    # C340: BFS e DFS com dominância em S0, S1 e S2
    def test_c340(self):
        casos = (("s0", bfs, "A-B-D-B-F", (6, 6, 5, 2), 2),
                 ("s0", dfs, "A-B-D-B-F", (6, 6, 5, 2), None),
                 ("s1", bfs, "A-B-D-F", (11, 8, 7, 6), 4),
                 ("s1", dfs, "A-B-D-C-E-F", (13, 13, 12, 8), None),
                 ("s2", bfs, "A-C-E-G-D-F", (23, 17, 16, 11), 8),
                 ("s2", dfs, "A-C-E-C-G-D-F", (17, 17, 16, 9), None))
        for nome, busca, caminho, esperadas, fronteira in casos:
            with self.subTest(cenario=nome, busca=busca.__name__):
                resultado = busca(carregar_cenario(nome), politica="dominancia")
                self.assertEqual(rota(resultado), caminho)
                self.assertEqual(contagens(resultado), esperadas)
                self.assertEqual(resultado["metricas"]["max_fronteira"], fronteira)

    # C341: o resolver aceita --politica dominancia
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c341(self):
        processo = rodar("resolver", "s2", "bfs", "--politica", "dominancia")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        linhas = processo.stdout.splitlines()
        for linha in ("rota: A-C-E-G-D-F", "descobertos 23", "visitados 17", "expandidos 16",
                      "duplicados 11", "max_fronteira 8"):
            with self.subTest(linha=linha):
                self.assertIn(linha, linhas)

    # C342: a DFS iterativa só aceita a política exata
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c342(self):
        mensagem = "a DFS iterativa só aceita a política exata"
        for cenario_ in ("s0", "s2"):
            with self.subTest(cenario=cenario_):
                processo = rodar("resolver", cenario_, "dfs_iterativa", "--politica",
                                 "dominancia")
                self.assertEqual(processo.returncode, 2, processo.stdout)
                self.assertIn(mensagem, processo.stderr)
                self.assertNotIn("Traceback", processo.stderr)
        exata = rodar("resolver", "s2", "dfs_iterativa", "--politica", "exata")
        self.assertEqual(exata.returncode, 0, exata.stderr)

    # C343: voltar a uma configuração já ocupada com mais energia é aceito com aviso
    def test_c343(self):
        for nome in ("s2", "s1"):
            with self.subTest(cenario=nome):
                partida = SessaoManual(carregar_cenario(nome))
                self.assertEqual(partida.jogar(mover("B")), ACEITO)
                self.assertEqual(partida.jogar(mover("A")), JA_EXPLORADO)
                self.assertEqual(partida.estado.pos, "A")
        partida = SessaoManual(carregar_cenario("s0"))
        for destino in "BDB":  # B com AUT é uma configuração nova
            self.assertEqual(partida.jogar(mover(destino)), ACEITO)
        if os.environ.get("URNA_SUITE_ANINHADA"):
            return
        saida = rodar("--texto", entrada="1\n3\ns2\nB\nA\nvoltar\n0\n").stdout
        resultados = [linha for linha in saida.splitlines() if linha.startswith("Resultado:")]
        self.assertEqual(resultados, ["Resultado: ACEITO", "Resultado: ACEITO · JÁ EXPLORADO"])

    # C344: a memória guarda tudo o que foi ocupado desde o último reiniciar, mesmo desfeito
    def test_c344(self):
        partida = SessaoManual(carregar_cenario("s2"))
        self.assertEqual(partida.jogar(mover("C")), ACEITO)
        self.assertEqual(partida.desfazer(), ACEITO)
        self.assertEqual(partida.jogar(mover("B")), ACEITO)
        self.assertEqual(partida.jogar(mover("A")), JA_EXPLORADO)
        self.assertEqual(partida.jogar(mover("C")), JA_EXPLORADO)
        self.assertEqual(partida.reiniciar(), ACEITO)
        original = VisitadosAVL.dominado
        with mock.patch.object(VisitadosAVL, "dominado", autospec=True,
                               side_effect=original) as consulta:
            self.assertEqual(partida.jogar(mover("B")), ACEITO)
        self.assertEqual(consulta.call_args.args[1:], (partida.fase.chave(partida.estado),))

    # C345: só fases com dominancia_manual avisam
    def test_c345(self):
        troca = {"tipo": "TROCAR"}
        sem_aviso = SessaoManual(VaiVem())
        for _ in range(4):
            self.assertEqual(sem_aviso.jogar(troca), ACEITO)
        com_aviso = SessaoManual(VaiVemComAviso())
        self.assertEqual(com_aviso.jogar(troca), ACEITO)
        self.assertEqual(com_aviso.jogar(troca), JA_EXPLORADO)
        grafo = SessaoManual(ProblemaGrafo([("A", "B")], "A", "Z"))
        for destino in "BABA":
            self.assertEqual(grafo.jogar(mover(destino)), ACEITO)
        cofre = SessaoManual(Fase4())  # a Fase 4 do critério
        self.assertFalse(cofre.fase.dominancia_manual)
        for parte in "BABA":
            self.assertEqual(cofre.jogar({"tipo": "ESCOLHER_PARTE", "parte": parte}), ACEITO)
        for nome in ("s0", "s1", "s2"):
            with self.subTest(cenario=nome):
                self.assertTrue(carregar_cenario(nome).dominancia_manual)

    # C346: sem a energia na chave, a DFS perde a solução
    def test_c346(self):
        fase = carregar_cenario(SEM_ENERGIA_PERDE)
        self.assertFalse(dfs(fase, visitados=VisitadosSemEnergia())["sucesso"])
        for nome, busca in (("chave completa", BUSCAS["dfs"]),
                            ("dominância", BUSCAS["dfs com dominância"]), ("bfs", bfs)):
            with self.subTest(busca=nome):
                self.assertEqual(rota(busca(fase)), "A-C-F")

    # C347: nos 400 mapas, as cinco buscas concordam sobre existir solução
    def test_c347(self):
        self.assertEqual(len(execucoes()), 400)
        for numero, (dados, _, resultados) in enumerate(execucoes()):
            achou = [resultado["sucesso"] for resultado in resultados.values()]
            self.assertEqual(achou, [achou[0]] * 5, (numero, dados))

    # C348: rotas válidas e mínimas, e a DFS iterativa repete a recursiva
    def test_c348(self):
        for numero, (dados, fase, resultados) in enumerate(execucoes()):
            recursiva, iterativa = resultados["dfs"], resultados["dfs iterativa"]
            self.assertEqual(iterativa["ordem_visita"], recursiva["ordem_visita"], numero)
            self.assertEqual(list(iterativa["rota"].iterar()),
                             list(recursiva["rota"].iterar()), numero)
            if not resultados["bfs"]["sucesso"]:
                self.assertIsNone(forca_bruta(dados), (numero, dados))
                continue
            minimo = resultados["bfs"]["metricas"]["comprimento"]
            self.assertEqual(resultados["bfs com dominância"]["metricas"]["comprimento"], minimo,
                             numero)
            if dados["energia_inicial"] <= 8:
                self.assertEqual(forca_bruta(dados), minimo, (numero, dados))
            for nome, resultado in resultados.items():
                vertices = [estado.pos for estado in resultado["rota"].iterar()]
                self.assertTrue(validar_rota(fase, vertices)[0], (numero, nome, vertices))

    # C349: os totais do gerador são 313, 245 e 11, iguais em dois processos com sementes de hash
    def test_c349(self):
        self.assertEqual(totais(), (313, 245, 11))
        if os.environ.get("URNA_SUITE_ANINHADA"):
            return
        codigo = "from tests.test_dominancia import totais; print(totais())"
        for semente in ("0", "1"):
            with self.subTest(PYTHONHASHSEED=semente):
                processo = rodar_python(codigo, PYTHONHASHSEED=semente)
                self.assertEqual(processo.returncode, 0, processo.stderr)
                self.assertEqual(ast.literal_eval(processo.stdout), (313, 245, 11))

    # C350: nota com o lema, a razão da energia na chave e o custo do teto
    def test_c350(self):
        secao = secao_apresentacao((NOTAS / "T08.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("dominância", "Lema", "energia ≥", "T-F4-06", "A-C-F", "teto",
                        "O(log n)", "JÁ EXPLORADO", "urna_logica/algoritmos/visitados.py",
                        "urna_logica/dominio/sessao.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = linhas_da_tarefa("T08")
        self.assertTrue(any("S23" in " ".join(linha) for linha in linhas),
                        "docs/uso_iag.md sem a fatia S23 na linha de T08")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
