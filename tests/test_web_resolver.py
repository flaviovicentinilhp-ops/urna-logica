# W3 da interface web: o Resolver pela API e no navegador. test_cNNN prova o critério NNN de
# .specs/features/interface-web/checks.md.

import time
import unittest
from collections import Counter
from unittest import mock

from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json
from urna_logica.dominio.mapa import carregar_cenario, validar_rota
from urna_logica.interface.web.eventos import Coletor


def resolver(porta, **dados):
    status, resposta = pedir_json(porta, "POST", "/api/resolver", dados)
    assert status == 200, (status, resposta)
    return resposta


def visitados(resposta):
    return [resposta["arvore"][e["no"]] for e in resposta["eventos"] if e["t"] == "visitar"]


def contagem(resposta):
    return Counter(evento["t"] for evento in resposta["eventos"])


class TestWebResolver(TesteNoNavegador):
    # C89: BFS exata de S1 com eventos
    def test_c089(self):
        with no_ar() as servidor:
            resposta = resolver(servidor.server_port, cenario="s1", algoritmo="bfs",
                                politica="exata", eventos=True)
        self.assertTrue(resposta["sucesso"])
        self.assertEqual(resposta["rota"], ["A", "B", "D", "F"])
        self.assertTrue(validar_rota(carregar_cenario("s1"), resposta["rota"])[0])
        esperadas = {"descobertos": 17, "visitados": 11, "expandidos": 10, "duplicados": 7,
                     "max_fronteira": 7, "comprimento": 3, "energia_gasta": 3}
        self.assertEqual({c: resposta["metricas"][c] for c in esperadas}, esperadas)
        self.assertEqual(contagem(resposta), {"descobrir": 17, "visitar": 11, "expandir": 10,
                                              "duplicado": 7, "objetivo": 1})
        self.assertEqual(len(resposta["eventos"]), 46)

    # C90: os visitar saem na ordem de ordem_visita
    def test_c090(self):
        with no_ar() as servidor:
            resposta = resolver(servidor.server_port, cenario="s1", algoritmo="bfs",
                                eventos=True)
        nos = visitados(resposta)
        self.assertEqual([no["chave"] for no in nos], resposta["ordem_visita"])
        self.assertEqual(" ".join(no["rotulo"] for no in nos),
                         "(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) "
                         "(B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)")

    # C91 (também conferido no navegador): BFS exata de S0
    def test_c091(self):
        with no_ar() as servidor:
            resposta = resolver(servidor.server_port, cenario="s0", algoritmo="bfs",
                                eventos=True)
        self.assertEqual(resposta["rota"], ["A", "B", "D", "B", "F"])
        tipos = contagem(resposta)
        self.assertEqual((tipos["descobrir"], tipos["visitar"], tipos["expandir"],
                          tipos["duplicado"], resposta["metricas"]["max_fronteira"]),
                         (10, 10, 9, 1, 4))
        self.assertEqual(" ".join(no["rotulo"] for no in visitados(resposta)),
                         "(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) "
                         "(A,∅,e0) (D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)")

    # C92 (também conferido no navegador): DFS recursiva de S1
    def test_c092(self):
        with no_ar() as servidor:
            resposta = resolver(servidor.server_port, cenario="s1", algoritmo="dfs",
                                eventos=True)
        tipos = contagem(resposta)
        self.assertEqual(resposta["rota"], ["A", "B", "A", "B", "D", "F"])
        self.assertEqual((tipos["descobrir"], tipos["visitar"], resposta["metricas"]["prof_max"],
                          resposta["metricas"]["max_fronteira"]), (16, 16, 6, None))
        self.assertTrue(" ".join(no["rotulo"] for no in visitados(resposta)).startswith(
            "(A,∅,e6) (B,∅,e5) (A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0)"))

    # C93 (também conferido no navegador): a árvore se refaz pelos descobrir
    def test_c093(self):
        with no_ar() as servidor:
            resposta = resolver(servidor.server_port, cenario="s1", algoritmo="bfs",
                                eventos=True)
        pais = {e["no"]: e["pai"] for e in resposta["eventos"] if e["t"] == "descobrir"}
        self.assertEqual({no["id"]: no["pai"] for no in resposta["arvore"]}, pais)
        self.assertIsNone(resposta["arvore"][0]["pai"])
        self.assertEqual(resposta["arvore"][4], {
            "id": 4, "pai": 1, "acao": {"tipo": "MOVER", "destino": "D"}, "chave": [3, 1, 3, 0, 4],
            "profundidade": 2, "rotulo": "(D,{AUT},e4)",
            "estado": {"pos": "D", "pistas": ["AUT"], "portas": ["AUT@DF", "AUT@EF"], "k": 0,
                       "energia": 4}})

    # C94: sem eventos, a mesma resposta (menos o tempo)
    def test_c094(self):
        with no_ar() as servidor:
            com = resolver(servidor.server_port, cenario="s1", algoritmo="bfs", eventos=True)
            sem = resolver(servidor.server_port, cenario="s1", algoritmo="bfs", eventos=False)
        self.assertEqual(sem["eventos"], [])
        for resposta in (com, sem):
            del resposta["metricas"]["tempo_ms"], resposta["eventos"]
        self.assertEqual(com, sem)

    # C95 (também conferido no navegador): o tempo vem de uma execução sem observador
    def test_c095(self):
        class ColetorLento(Coletor):
            def __call__(self, evento):
                time.sleep(0.001)
                super().__call__(evento)

        with mock.patch("urna_logica.interface.web.api.Coletor", ColetorLento), \
                no_ar() as servidor:
            resposta = resolver(servidor.server_port, cenario="s1", algoritmo="bfs",
                                eventos=True)
        self.assertEqual(len(resposta["eventos"]), 46)
        self.assertLess(resposta["metricas"]["tempo_ms"], 46)

    # C96 (também conferido no navegador): o que ficou na fila
    def test_c096(self):
        with no_ar() as servidor:
            resposta = resolver(servidor.server_port, cenario="s1", algoritmo="bfs")
        rotulos = {tuple(no["chave"]): no["rotulo"] for no in resposta["arvore"]}
        self.assertEqual([rotulos[tuple(chave)] for chave in resposta["fronteira_final"]],
                         ["(C,{SEQ},e3)", "(A,∅,e2)", "(D,{AUT},e2)", "(E,{SEQ},e2)",
                          "(A,{AUT},e2)", "(E,{AUT,SEQ},e2)"])

    # C97: algoritmo desconhecido é 400
    def test_c097(self):
        casos = (({"cenario": "s1", "algoritmo": "a*"}, "algoritmo"),
                 ({"cenario": "s9", "algoritmo": "bfs"}, "cenario"),
                 ({"algoritmo": "bfs"}, "cenario"),
                 ({"cenario": "s1", "algoritmo": ["bfs"]}, "algoritmo"),
                 ({"cenario": "s1", "algoritmo": "bfs", "politica": "gulosa"}, "politica"),
                 ({"cenario": "s1", "algoritmo": "dfs_iterativa", "politica": "dominancia"},
                  "politica"),
                 ({"cenario": "custodia", "algoritmo": "bfs", "politica": "dominancia"},
                  "politica"),
                 ({"cenario": "s1", "algoritmo": "bfs", "eventos": "sim"}, "eventos"),
                 ({"cenario": "s1", "algoritmo": "bfs", "passo": 3}, "passo"))
        with no_ar() as servidor:
            for dados, campo in casos:
                with self.subTest(dados=dados):
                    status, resposta = pedir_json(servidor.server_port, "POST", "/api/resolver",
                                                  dados)
                    self.assertEqual(status, 400)
                    self.assertEqual(resposta, {"ok": False, "motivo": f"campo inválido: {campo}"})
            for cenario in ("s3", "custodia"):
                with self.subTest(cenario=cenario):
                    self.assertTrue(resolver(servidor.server_port, cenario=cenario,
                                             algoritmo="bfs")["sucesso"])

    # C100: abrir ou trocar de aba pede os eventos, grava a rota e reproduz desde o passo 1
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c100(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.navegador()
            navegador.abrir(f"http://127.0.0.1:{servidor.server_port}/"
                            "#/resolver?cenario=s1&algoritmo=bfs&politica=exata")
            self.assertEqual(self.texto(".passo-contador"), "passo 1 de 46")
            self.assertIn("Pausar", self.texto(".resolver-rodape .botao-principal"))
            pedido = {"cenario": "s1", "algoritmo": "bfs", "politica": "exata", "eventos": True}
            self.assertEqual(api.posts(), [("/api/resolver", pedido)])
            navegador.avaliar("document.querySelector('[data-algoritmo=dfs]').click()")
            navegador.esperar("location.hash.includes('algoritmo=dfs')"
                              " && document.querySelector('.passo-contador')?.textContent"
                              " === 'passo 1 de 53'")
            self.assertEqual(api.posts()[1:], [("/api/resolver", {**pedido, "algoritmo": "dfs"})])
            navegador.avaliar("document.querySelector('[data-politica=dominancia]').click()")
            navegador.esperar("document.querySelector('.passo-contador')?.textContent"
                              " === 'passo 1 de 47'")
            self.assertEqual(api.posts()[-1][1]["politica"], "dominancia")
            self.abrir(servidor, "#/resolver?cenario=s1&algoritmo=bfs&politica=exata&movimento=0")
            self.assertEqual(self.texto(".passo-contador"), "passo 46 de 46")
            self.assertEqual(navegador.erros(), [])

    # C101: a DFS iterativa vai para a API com o nome dela e é reproduzida como a DFS
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c101(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(
                servidor, "#/resolver?cenario=s1&algoritmo=dfs_iterativa&politica=exata&movimento=0")
            self.assertEqual(api.posts()[0][1]["algoritmo"], "dfs_iterativa")
            self.assertEqual(self.texto(".manchete"),
                             "A DFS achou A-B-A-B-D-F visitando 16 estados")
            self.assertEqual(self.texto(".passo-contador"), "passo 53 de 53")
            self.assertEqual(navegador.erros(), [])

    # C114: lado a lado, cada coluna com a rota e os números da sua resposta a 44 px
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c114(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(
                servidor, "#/resolver?cenario=s1&algoritmo=bfs,dfs&politica=exata&movimento=0")
            self.assertEqual([corpo["algoritmo"] for _, corpo in api.posts()], ["bfs", "dfs"])
            colunas = navegador.avaliar("""[...document.querySelectorAll('.lado-coluna')].map(
                (coluna) => ({
                    rota: coluna.querySelector('.lado-rota').textContent,
                    numeros: [...coluna.querySelectorAll('.lado-placar .placar-menor-numero')]
                        .map((n) => n.textContent),
                    tamanhos: [...new Set([...coluna.querySelectorAll('.placar-menor-numero')]
                        .map((n) => getComputedStyle(n).fontSize))],
                }))""")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual(colunas, [
            {"rota": "rota A-B-D-F · 3 movimentos", "numeros": ["17", "11", "10", "7"],
             "tamanhos": ["44px"]},
            {"rota": "rota A-B-A-B-D-F · 5 movimentos", "numeros": ["16", "16", "15", "5"],
             "tamanhos": ["44px"]}])


if __name__ == "__main__":
    unittest.main()
