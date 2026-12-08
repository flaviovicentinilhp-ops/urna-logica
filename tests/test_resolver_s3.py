"""T10: o mapa S3, com a cadeia derivada do lote, resolvido pelas mesmas regras do jogo."""

import json
import os
import re
import time
import unittest

from tests.apoio_cli import rodar
from tests.apoio_docs import RAIZ
from tests.apoio_lote import CADEIA, CENTRO, alterada, arquivo_de_lotes, linhas_do_lote
from tests.test_mapa import cenario, mover
from urna_logica.algoritmos.busca import (alcancaveis, arvore_sem_visitados, bfs, dfs,
                                          sucessores)
from urna_logica.dominio.fase5 import carregar_lotes, cenario_s3, registros_validos
from urna_logica.dominio.mapa import carregar_cenario, validar_rota
from urna_logica.dominio.sessao import Resposta, SessaoManual

ROTA_BFS = "A-C-E-C-J-I-J-K-L-G-D-F"
ROTA_DFS = "A-B-A-B-I-J-I-A-C-E-K-L-G-D-F"
ROTA_DFS_DOMINANCIA = "A-B-I-J-C-A-I-A-C-E-K-L-G-D-F"
REFERENCIA = RAIZ / ".specs" / "features" / "interface-web" / "referencia" / "coordenadas"
NA_SUITE_PRINCIPAL = unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"),
                                     "roda só na suíte principal")


def rota(resultado):
    return "-".join(estado.pos for estado in resultado["rota"].iterar())


def contagens(resultado):
    metricas = resultado["metricas"]
    return tuple(metricas[nome]
                 for nome in ("descobertos", "visitados", "expandidos", "duplicados"))


def linhas_do_resolver(*argumentos):
    processo = rodar("resolver", *argumentos)
    assert processo.returncode == 0, processo.stderr
    return processo.stdout.splitlines()


def partida(*destinos):
    """Sessão manual em S3 depois das jogadas, conferindo que cada uma é aceita."""
    sessao = SessaoManual(cenario_s3())
    resposta = None
    for destino in destinos:
        resposta = sessao.jogar(mover(destino))
        assert resposta.resultado != "BLOQUEADO", (destino, resposta)
    return sessao, resposta


def s3_com(tabela):
    """S3 derivado de um lote de teste, lido de um arquivo."""
    with arquivo_de_lotes(*linhas_do_lote(CENTRO, tabela)) as caminho:
        return cenario_s3(registros_validos(carregar_lotes(caminho)[CENTRO]))


class TestResolverS3(unittest.TestCase):
    # C380: 12 vértices, 19 arestas, E0 14 e a cadeia posta pela derivação, não pelo arquivo
    def test_c380(self):
        mapa = cenario_s3()
        self.assertEqual((len(mapa.vertices), len(mapa.arestas), mapa.energia_inicial), (12, 19, 14))
        self.assertEqual(mapa.requisitos_objetivo, ("AUT",))
        self.assertEqual(mapa.cadeia, tuple(CADEIA))
        self.assertEqual(mapa.locais_cadeia, {"E2": "J", "E4": "I", "E1": "K", "E6": "L"})
        arquivo = RAIZ / "urna_logica" / "dados" / "cenario_s3.json"
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        self.assertEqual((dados["cadeia"], dados["locais_cadeia"]), ([], {}))
        novos = {"I": ("Escola Aurora", "021"), "J": ("Escola Brisa", "012"),
                 "K": ("Ginásio Cedro", "011"), "L": ("Biblioteca Duna", "031")}
        for v, (nome, secao) in novos.items():
            with self.subTest(vertice=v):
                self.assertEqual((mapa.nome(v), mapa.vertice(v)["secao"]), (nome, secao))
        for aresta in ("AI", "BI", "IJ", "CJ", "JK", "EK", "KL", "GL", "HL"):
            with self.subTest(aresta=aresta):
                self.assertIn(tuple(aresta), mapa.arestas)
        self.assertIn("SEQ@GL", mapa.portas)
        coordenadas = json.loads((REFERENCIA / "s3.json").read_text(encoding="utf-8"))
        for vertice in dados["vertices"]:
            with self.subTest(vertice=vertice["id"]):
                self.assertEqual([vertice["x"], vertice["y"]], coordenadas[vertice["id"]])
                self.assertTrue(0 <= vertice["x"] <= 1200 and 0 <= vertice["y"] <= 800)

    # C381: o resolver imprime a rota e as métricas da BFS exata
    @NA_SUITE_PRINCIPAL
    def test_c381(self):
        linhas = linhas_do_resolver("s3", "bfs")
        for linha in (f"rota: {ROTA_BFS}", "comprimento 11", "energia_gasta 11",
                      "descobertos 1444", "visitados 1146", "expandidos 1145", "duplicados 2020",
                      "max_fronteira 320"):
            with self.subTest(linha=linha):
                self.assertIn(linha, linhas)
        self.assertTrue(any(re.fullmatch(r"tempo_ms \d+\.\d{3}", linha) for linha in linhas))

    # C382: o mesmo para a DFS exata
    @NA_SUITE_PRINCIPAL
    def test_c382(self):
        linhas = linhas_do_resolver("s3", "dfs")
        for linha in (f"rota: {ROTA_DFS}", "comprimento 14", "energia_gasta 14",
                      "descobertos 985", "visitados 985", "expandidos 984", "duplicados 1238",
                      "prof_max 14"):
            with self.subTest(linha=linha):
                self.assertIn(linha, linhas)
        self.assertTrue(any(re.fullmatch(r"tempo_ms \d+\.\d{3}", linha) for linha in linhas))

    # C383: a dominância poda S3
    def test_c383(self):
        mapa = cenario_s3()
        largura = bfs(mapa, politica="dominancia")
        self.assertEqual(rota(largura), ROTA_BFS)
        self.assertEqual(contagens(largura), (271, 242, 241, 463))
        self.assertEqual(largura["metricas"]["max_fronteira"], 47)
        fundo = dfs(mapa, politica="dominancia")
        self.assertEqual(rota(fundo), ROTA_DFS_DOMINANCIA)
        self.assertEqual(contagens(fundo), (331, 331, 330, 351))

    # C384: o tamanho do espaço de S3
    def test_c384(self):
        estados, configuracoes = alcancaveis(cenario_s3())
        self.assertEqual((len(estados), configuracoes), (2074, 304))

    # C385: as quatro rotas do solver passam pelo replay das regras
    def test_c385(self):
        mapa = cenario_s3()
        casos = ((bfs, "exata", 11), (dfs, "exata", 14), (bfs, "dominancia", 11),
                 (dfs, "dominancia", 14))
        for busca, politica, movimentos in casos:
            with self.subTest(busca=busca.__name__, politica=politica):
                caminho = rota(busca(mapa, politica=politica))
                ok, _, motivo, estado = validar_rota(mapa, caminho)
                self.assertTrue(ok, motivo)
                self.assertEqual(len(caminho.split("-")) - 1, movimentos)
                self.assertEqual(14 - estado.energia, movimentos)

    # C386: a outra rota mínima, que usa o mecanismo
    def test_c386(self):
        ok, movimento, motivo, estado = validar_rota(cenario_s3(), "A-I-J-I-J-K-L-H-A-B-D-F")
        self.assertEqual((ok, movimento, motivo), (True, None, None))
        self.assertEqual(14 - estado.energia, 11)

    # C387: rota incompleta e porta fechada são recusadas
    def test_c387(self):
        mapa = cenario_s3()
        self.assertEqual(validar_rota(mapa, "A-I-J-K-L")[:3],
                         (False, None, "rota termina fora do objetivo"))
        self.assertEqual(validar_rota(mapa, "A-I-J-I-J-K-L-H-F")[:3],
                         (False, 8, "porta AUT@FH fechada (requer AUT)"))

    # C388: chegar a F com a cadeia incompleta é aceito, com o aviso do que falta
    def test_c388(self):
        casos = (
            ("HABDF", "cadeia incompleta: faltam E2, E4, E1, E6"),
            ("CJIAHABDF", "cadeia incompleta: faltam E1, E6"),
            ("HABDFDF", "JÁ EXPLORADO; cadeia incompleta: faltam E2, E4, E1, E6"),
        )
        for destinos, aviso in casos:
            with self.subTest(destinos=destinos):
                sessao, resposta = partida(*destinos)
                self.assertEqual(resposta, Resposta("ACEITO", None, aviso))
                self.assertFalse(sessao.concluida)
                self.assertEqual(sessao.estado.pos, "F")
        _, resposta = partida("H", "A", "B", "D")
        self.assertEqual(resposta, Resposta("ACEITO", None, None))

    # C389: o evento "cadeia" vem depois dos outros do movimento e só no local da vez
    def test_c389(self):
        sessao = SessaoManual(cenario_s3())
        eventos = []
        sessao.jogar(mover("C"), ao_evento=eventos.append)
        self.assertEqual([evento["t"] for evento in eventos], ["andar"])
        eventos.clear()
        sessao.jogar(mover("J"), ao_evento=eventos.append)
        self.assertEqual(eventos[-1], {"t": "cadeia", "evidencia": "E2", "k": 1})
        self.assertEqual(eventos[0]["t"], "andar")
        eventos.clear()
        SessaoManual(cenario_s3()).jogar(mover("I"), ao_evento=eventos.append)
        self.assertNotIn("cadeia", [evento["t"] for evento in eventos])
        tudo_junto = cenario("ABF", ["AB", "BF"], "F", 3, pistas={"B": "AUT"},
                             mecanismos={"B": "PAINEL"},
                             portas=[{"aresta": ["B", "F"], "requisito": "PAINEL"}],
                             requisitos_entrada={"F": "AUT"}, cadeia=["E1"],
                             locais_cadeia={"E1": "B"})
        eventos.clear()
        SessaoManual(carregar_cenario(tudo_junto)).jogar(mover("B"), ao_evento=eventos.append)
        self.assertEqual([evento["t"] for evento in eventos],
                         ["andar", "pista", "mecanismo", "porta", "porta", "cadeia"])

    # C390: sem visitados, a árvore de S3 cresce cerca de três vezes por nível
    def test_c390(self):
        self.assertEqual(arvore_sem_visitados(cenario_s3(), 9),
                         [1, 4, 10, 32, 91, 279, 828, 2537, 7691, 23740])

    # C391: --arvore em S3 mostra os nós por profundidade, sem o texto indentado
    @NA_SUITE_PRINCIPAL
    def test_c391(self):
        casos = (
            ("bfs", "1 4 7 16 29 53 81 117 158 203 238 269 268", 1444),
            ("dfs", "1 1 1 1 2 6 11 22 38 60 90 128 169 213 242", 985),
        )
        for algoritmo, niveis, soma in casos:
            with self.subTest(algoritmo=algoritmo):
                linhas = linhas_do_resolver("s3", algoritmo, "--arvore")
                self.assertIn(f"nós por nível: {niveis}", linhas)
                self.assertEqual(sum(int(n) for n in niveis.split()), soma)
                indentadas = [linha for linha in linhas if linha.startswith(" ")]
                self.assertEqual(indentadas, [])
                self.assertLess(len(linhas), 20)

    # C392: de S3 a tela mostra o total e os 20 primeiros visitados; o resultado guarda todos
    @NA_SUITE_PRINCIPAL
    def test_c392(self):
        linhas = linhas_do_resolver("s3", "bfs")
        self.assertIn("visitados 1146", linhas)
        visita = next(linha for linha in linhas if linha.startswith("ordem de visita"))
        posicoes = re.findall(r"\(([A-L]),", visita)
        self.assertEqual(len(posicoes), 20)
        self.assertEqual(posicoes[:5], ["A", "B", "C", "H", "I"])
        self.assertIn("1146", visita)
        self.assertEqual(len(bfs(cenario_s3())["ordem_visita"]), 1146)

    # C393: com 10 de energia não há solução; com 11, a rota mínima
    def test_c393(self):
        for busca in (bfs, dfs):
            with self.subTest(busca=busca.__name__):
                self.assertFalse(busca(cenario_s3(energia_inicial=10))["sucesso"])
                self.assertEqual(rota(busca(cenario_s3(energia_inicial=11))), ROTA_BFS)

    # C394: nos 2 074 estados do fecho jogável, a sessão aceita o que sucessores gera
    def test_c394(self):
        mapa = cenario_s3()
        caminhos = {mapa.estado_inicial(): []}
        fecho = [mapa.estado_inicial()]  # sem expandir os estados-objetivo
        for estado in fecho:  # a lista cresce durante o percurso
            if mapa.objetivo(estado):
                continue
            esperadas = [(acao["destino"], novo) for acao, novo in sucessores(mapa, estado)]
            aceitas = []
            sessao = SessaoManual(mapa)
            for destino in caminhos[estado]:
                sessao.jogar(mover(destino))
            for v in mapa.vertices:
                if sessao.jogar(mover(v)).resultado == "BLOQUEADO":
                    continue
                aceitas.append((v, sessao.estado))
                if sessao.concluida:  # a fase acabou: não há desfazer, só outra partida
                    sessao = SessaoManual(mapa)
                    for destino in caminhos[estado]:
                        sessao.jogar(mover(destino))
                else:
                    sessao.desfazer()
            self.assertEqual(aceitas, esperadas, estado)
            for destino, novo in esperadas:
                if novo not in caminhos:
                    caminhos[novo] = [*caminhos[estado], destino]
                    fecho.append(novo)
        self.assertEqual(len(fecho), 2074)

    # C395: outro lote dá outra cadeia, e o solver segue a cadeia
    def test_c395(self):
        trocados = s3_com(alterada(VR_0107="17:05:00", VR_0112="17:41:30"))
        self.assertEqual(rota(bfs(trocados)), "A-C-E-K-J-I-J-K-L-G-D-F")
        ok, _, motivo, estado = validar_rota(trocados, ROTA_BFS)
        self.assertEqual((ok, motivo, estado.k), (False, "rota termina fora do objetivo", 1))
        empatados = s3_com(alterada(VR_0110="17:05:00"))
        self.assertEqual(rota(bfs(empatados)), "A-I-J-C-E-K-L-G-D-F")

    # C396: cada resolver de S3 termina em menos de 5 s
    @NA_SUITE_PRINCIPAL
    def test_c396(self):
        for algoritmo in ("bfs", "dfs"):
            with self.subTest(algoritmo=algoritmo):
                antes = time.perf_counter()
                processo = rodar("resolver", "s3", algoritmo)
                self.assertLess(time.perf_counter() - antes, 5)
                self.assertEqual(processo.returncode, 0, processo.stderr)
                tempo = re.search(r"(?m)^tempo_ms (\d+\.\d+)$", processo.stdout)
                self.assertLess(float(tempo.group(1)), 1000)


if __name__ == "__main__":
    unittest.main()
