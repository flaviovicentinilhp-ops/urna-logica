"""T08: o mapa final S2 resolvido pelo solver, com o mecanismo e os estados alcançáveis."""

import json
import os
import unittest

from tests.apoio_cli import rodar
from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao
from tests.test_mapa import mover
from urna_logica.algoritmos.busca import (ProblemaGrafo, alcancaveis, bfs, dfs, dfs_iterativa,
                                          sucessores)
from urna_logica.algoritmos.visitados import VisitadosAVL
from urna_logica.dominio.mapa import EstadoMapa, carregar_cenario, validar_rota
from urna_logica.estruturas.arvore_busca import ArvoreBusca

DADOS = RAIZ / "urna_logica" / "dados"
COORDENADAS = RAIZ / ".specs" / "features" / "interface-web" / "referencia" / "coordenadas"
NOMES = {"A": "Central de Auditoria", "B": "Arquivo Norte", "C": "Arquivo Sul",
         "D": "Unidade Leste", "E": "Unidade Oeste", "F": "Centro de Validação",
         "G": "Arquivo Oeste", "H": "Sala de Controle"}
PORTAS = ("AUT@DF", "AUT@FH", "PAINEL@BD", "SEQ@CG", "SEQ@DG", "SEQ@EG")


def rota(resultado):
    return "-".join(estado.pos for estado in resultado["rota"].iterar())


def contagens(resultado):
    metricas = resultado["metricas"]
    return tuple(metricas[nome] for nome in
                 ("descobertos", "visitados", "expandidos", "duplicados"))


def caminhos_simples(mapa, destino, caminho):
    """Todos os caminhos sem vértice repetido que continuam `caminho` até `destino`."""
    if caminho[-1] == destino:
        yield "-".join(caminho)
        return
    for vizinho in mapa.vizinhos(caminho[-1]):
        if vizinho not in caminho:
            yield from caminhos_simples(mapa, destino, [*caminho, vizinho])


def destinos(fase, estado):
    return [acao["destino"] for acao, _ in sucessores(fase, estado)]


class TestMapaS2(unittest.TestCase):
    # C321: o arquivo de S2 traz os locais, as pistas, o mecanismo, as portas e as coordenadas
    def test_c321(self):
        fase = carregar_cenario("s2")
        dados = json.loads((DADOS / "cenario_s2.json").read_text(encoding="utf-8"))
        self.assertEqual(fase.vertices, tuple("ABCDEFGH"))
        self.assertEqual({v: fase.nome(v) for v in fase.vertices}, NOMES)
        self.assertEqual({v: fase.pista(v) for v in fase.vertices if fase.pista(v)},
                         {"D": "AUT", "E": "SEQ"})
        self.assertEqual({v: fase.mecanismo(v) for v in fase.vertices if fase.mecanismo(v)},
                         {"H": "PAINEL"})
        self.assertEqual(dados["portas"], [{"aresta": ["B", "D"], "requisito": "PAINEL"}])
        self.assertEqual(dados["requisitos_entrada"], {"F": "AUT", "G": "SEQ"})
        self.assertEqual((fase.inicio, fase.destino, fase.energia_inicial), ("A", "F", 8))

        coordenadas = json.loads((COORDENADAS / "s2.json").read_text(encoding="utf-8"))
        for v in fase.vertices:
            with self.subTest(vertice=v):
                ponto = [fase.vertice(v)["x"], fase.vertice(v)["y"]]
                self.assertEqual(ponto, coordenadas[v])
                self.assertTrue(all(type(valor) is int for valor in ponto))
                self.assertTrue(0 <= ponto[0] <= 1200 and 0 <= ponto[1] <= 800)

        self.assertEqual(fase.portas, PORTAS)
        for porta, bit in zip(PORTAS, (1, 2, 4, 8, 16, 32)):
            with self.subTest(porta=porta):
                self.assertEqual(fase.chave(EstadoMapa("A", (), (porta,), 0, 8))[2], bit)

    # C322: 8 locais, 10 conexões, 3 saídas em A e quatro caminhos simples até F
    def test_c322(self):
        fase = carregar_cenario("s2")
        self.assertEqual(len(fase.vertices), 8)
        self.assertEqual(len(fase.arestas), 10)
        self.assertEqual(len(fase.vizinhos("A")), 3)
        self.assertCountEqual(list(caminhos_simples(fase, "F", ["A"])),
                              ["A-H-F", "A-B-D-F", "A-C-G-D-F", "A-C-E-G-D-F"])

    # C323: chegar à Sala de Controle aciona o painel, que libera a porta B-D
    def test_c323(self):
        fase = carregar_cenario("s2")
        eventos = []
        estado, _ = fase.aplicar(fase.estado_inicial(), mover("H"), ao_evento=eventos.append)
        self.assertEqual(estado, EstadoMapa("H", (), ("PAINEL@BD",), 0, 7))
        self.assertEqual(fase.chave(estado), (7, 0, 4, 0, 7))
        self.assertEqual(eventos, [{"t": "andar", "de": "A", "para": "H", "energia": 7},
                                   {"t": "mecanismo", "id": "PAINEL"},
                                   {"t": "porta", "id": "PAINEL@BD"}])

    # C324: o caminho mais curto do grafo puro não vale no mapa
    def test_c324(self):
        fase = carregar_cenario("s2")
        puro = ProblemaGrafo(fase.arestas, "A", "F")
        resultado = bfs(puro)
        self.assertEqual("-".join(resultado["rota"].iterar()), "A-H-F")
        ok, movimento, motivo, _ = validar_rota(fase, "A-H-F")
        self.assertEqual((ok, movimento, motivo),
                         (False, 2, "porta AUT@FH fechada (requer AUT)"))

    # C325: as rotas que violam as portas são recusadas e as duas certas têm 5 movimentos
    def test_c325(self):
        fase = carregar_cenario("s2")
        recusas = (("A-C-G-D-F", "porta SEQ@CG fechada (requer SEQ)"),
                   ("A-B-D-F", "porta PAINEL@BD fechada (requer PAINEL)"))
        for texto, motivo in recusas:
            with self.subTest(rota=texto):
                self.assertEqual(validar_rota(fase, texto)[:3], (False, 2, motivo))
        for texto in ("A-C-E-G-D-F", "A-H-A-B-D-F"):
            with self.subTest(rota=texto):
                ok, _, _, final = validar_rota(fase, texto)
                self.assertTrue(ok)
                self.assertEqual(fase.energia_inicial - final.energia, 5)

    # C326: BFS, DFS e DFS iterativa em S2
    def test_c326(self):
        fase = carregar_cenario("s2")
        largura = bfs(fase)
        self.assertEqual(rota(largura), "A-C-E-G-D-F")
        self.assertEqual(contagens(largura), (55, 36, 35, 21))
        self.assertEqual(largura["metricas"]["max_fronteira"], 20)
        profunda = dfs(fase)
        self.assertEqual(rota(profunda), "A-B-A-C-E-C-G-D-F")
        self.assertEqual(contagens(profunda), (37, 37, 36, 12))
        self.assertEqual(profunda["metricas"]["prof_max"], 8)
        iterativa = dfs_iterativa(fase)
        self.assertEqual(rota(iterativa), rota(profunda))
        self.assertEqual(iterativa["ordem_visita"], profunda["ordem_visita"])

    # C327: estados alcançáveis e configurações para cada energia inicial
    def test_c327(self):
        casos = ((5, 41, 22, 41), (6, 63, 29, 61), (8, 130, 39, 122), (10, 201, 39, 188))
        for energia, estados, configuracoes, sem_expandir_o_objetivo in casos:
            with self.subTest(energia=energia):
                fase = carregar_cenario("s2", energia_inicial=energia)
                todos, quantas = alcancaveis(fase)
                self.assertEqual((len(todos), quantas), (estados, configuracoes))
                jogaveis, _ = alcancaveis(fase, expandir_objetivo=False)
                self.assertEqual(len(jogaveis), sem_expandir_o_objetivo)

    # C328: com energia 4 não há solução
    def test_c328(self):
        fase = carregar_cenario("s2", energia_inicial=4)
        for busca in (bfs, dfs):
            with self.subTest(busca=busca.__name__):
                self.assertFalse(busca(fase)["sucesso"])

    # C329: os 130 estados cumprem os invariantes e as portas valem também no gerador
    def test_c329(self):
        fase = carregar_cenario("s2")
        inicial = fase.estado_inicial()
        caminhos = {inicial: ["A"]}  # estado -> os vértices de um caminho que chega a ele
        fila = [inicial]
        for estado in fila:  # a lista cresce durante o percurso
            for acao, novo in sucessores(fase, estado):
                self.assertTrue(set(estado.pistas) <= set(novo.pistas))  # I3: nada se perde
                self.assertTrue(set(estado.portas) <= set(novo.portas))
                self.assertLessEqual(estado.k, novo.k)
                if novo not in caminhos:
                    caminhos[novo] = [*caminhos[estado], acao["destino"]]
                    fila.append(novo)
        self.assertEqual(len(fila), 130)
        for estado, caminho in caminhos.items():
            pistas = {fase.pista(v) for v in caminho if fase.pista(v)}
            mecanismos = {fase.mecanismo(v) for v in caminho if fase.mecanismo(v)}
            self.assertEqual(set(estado.pistas), pistas)
            abertas = {p for p in PORTAS if p.split("@")[0] in pistas | mecanismos}  # I1
            self.assertEqual(set(estado.portas), abertas)
            self.assertEqual(estado.energia, 8 - (len(caminho) - 1))  # I2
            self.assertEqual(fase.estado_da_chave(fase.chave(estado)), estado)  # I4
        self.assertEqual(len({fase.chave(estado) for estado in fila}), 130)
        self.assertEqual(len({fase.rotulo(estado) for estado in fila}), 130)

        casos = ((EstadoMapa("H", (), ("PAINEL@BD",), 0, 7), ["A"]),
                 (EstadoMapa("C", (), (), 0, 7), ["A", "E"]),
                 (EstadoMapa("B", (), (), 0, 7), ["A"]))
        for estado, esperados in casos:
            with self.subTest(estado=fase.rotulo(estado)):
                self.assertIn(estado, caminhos)
                self.assertEqual(destinos(fase, estado), esperados)

    # C330: a AVL dos visitados em S2, contra a árvore sem balanceamento
    def test_c330(self):
        casos = ((bfs, 55, 7, {"LL": 8, "RR": 3, "LR": 7, "RL": 6}, 37, 13),
                 (dfs, 37, 6, {"LL": 4, "RR": 5, "LR": 1, "RL": 6}, 23, 9))
        for busca, chaves, altura, rotacoes, primitivas, sem_balancear in casos:
            with self.subTest(busca=busca.__name__):
                visitados = VisitadosAVL()
                resultado = busca(carregar_cenario("s2"), visitados=visitados)
                metricas = visitados.metricas_indice()
                self.assertEqual(visitados.tamanho(), chaves)
                self.assertEqual((metricas["altura_avl"], metricas["rotacoes"],
                                  metricas["rotacoes_primitivas"]), (altura, rotacoes, primitivas))
                simples = ArvoreBusca()
                for chave in resultado["ordem_descoberta"]:
                    simples.inserir(chave)
                self.assertEqual(simples.altura(), sem_balancear)

    # C331: o resolver mostra S2, corta a árvore em 40 nós e lista os cenários aceitos
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c331(self):
        largura = rodar("resolver", "s2", "bfs")
        self.assertEqual(largura.returncode, 0, largura.stderr)
        linhas = largura.stdout.splitlines()
        for linha in ("rota: A-C-E-G-D-F", "descobertos 55", "visitados 36", "expandidos 35",
                      "duplicados 21", "max_fronteira 20", "altura_avl 7"):
            with self.subTest(linha=linha):
                self.assertIn(linha, linhas)
        profunda = rodar("resolver", "s2", "dfs").stdout.splitlines()
        for linha in ("rota: A-B-A-C-E-C-G-D-F", "prof_max 8"):
            with self.subTest(linha=linha):
                self.assertIn(linha, profunda)

        arvore = rodar("resolver", "s2", "bfs", "--arvore").stdout.splitlines()
        inicio = arvore.index("árvore de busca:")
        fim = arvore.index("árvore cortada: 40 de 55 nós")
        nos = arvore[inicio + 1:fim]
        self.assertEqual(len(nos), 40)
        self.assertTrue(all(linha.lstrip().startswith("(") for linha in nos), nos)
        self.assertIn("nós por nível: 1 3 3 7 9 18 14", arvore)

        arquivos = (("s0", "cenario_s0.json"), ("s1", "cenario_s1.json"),
                    ("s2", "cenario_s2.json"), ("s3", "cenario_s3.json"),
                    ("custodia", "custodia_fase2.json"))
        aceitos = ", ".join(nome for nome, arquivo in arquivos if (DADOS / arquivo).is_file())
        self.assertTrue(aceitos.startswith("s0, s1, s2"), aceitos)
        errado = rodar("resolver", "s9", "bfs")
        self.assertEqual(errado.returncode, 2, errado.stdout)
        self.assertIn(f"cenário desconhecido: s9 (aceitos: {aceitos})", errado.stderr)

    # C332: nota de T08 e linha de T08 no registro de IAG
    def test_c332(self):
        secao = secao_apresentacao((NOTAS / "T08.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("S2", "A-H-F", "A-C-G-D-F", "porta AUT@FH fechada (requer AUT)",
                        "porta SEQ@CG fechada (requer SEQ)", "PAINEL", "DEC-03", "portas",
                        "chave", "130", "122", "alcançáveis",
                        "urna_logica/dados/cenario_s2.json", "urna_logica/dominio/mapa.py",
                        "urna_logica/algoritmos/busca.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = [linha for linha in linhas_da_tarefa("T08") if linha[2].startswith("T08 (S21):")]
        self.assertEqual(len(linhas), 1, "docs/uso_iag.md sem a linha de T08 (S21)")
        self.assertEqual(len(linhas[0]), 6, linhas[0])
        self.assertTrue(all(linhas[0]), linhas[0])


if __name__ == "__main__":
    unittest.main()
