# W9 da interface web: Instruções, Resultados e Sair. test_cNNN prova o critério NNN de
# .specs/features/interface-web/checks.md.

import json
import socket
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from tests.apoio_docs import RAIZ
from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar, pedir
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json
from urna_logica.dominio.instrucoes import instrucoes
from urna_logica.interface.web import api as modulo_api
from urna_logica.interface.web.api import Api

ORDEM = [("S2", "bfs", "dominancia", 16), ("S2", "dfs", "dominancia", 16),
         ("S2", "bfs", "exata", 35), ("S2", "dfs", "exata", 36),
         ("S3", "bfs", "dominancia", 241), ("S3", "dfs", "dominancia", 330),
         ("S3", "dfs", "exata", 984), ("S3", "bfs", "exata", 1145)]
BARRAS = ["S2 BFS dominância 16", "S2 DFS dominância 16", "S2 BFS exata 35", "S2 DFS exata 36",
          "S3 BFS dominância 241", "S3 DFS dominância 330", "S3 DFS exata 984",
          "S3 BFS exata 1 145"]
SEM_BENCHMARK = "benchmark ainda não rodado: use python3 -m urna_logica benchmark"
RECUSAS_DA_FASE_3 = ("sem conexão", "porta AUT@BF fechada (requer AUT)", "energia insuficiente",
                     "nada a desfazer", "fase concluída")


def obter(porta, caminho):
    status, corpo = pedir_json(porta, "GET", caminho)
    assert status == 200, (status, corpo)
    return corpo


def linhas_do_uso_iag():
    texto = (RAIZ / "docs" / "uso_iag.md").read_text(encoding="utf-8")
    return [linha for linha in texto.splitlines() if linha.startswith("| ")
            and linha.split("|")[1].strip().isdigit()]


class ApiForaDeOrdem(Api):
    def tratar(self, metodo, caminho, corpo):
        status, resposta = super().tratar(metodo, caminho, corpo)
        if caminho == "/api/resultados":
            resposta["bfs_dfs"] = resposta["bfs_dfs"][::-1]
        return status, resposta


class TestWebResultados(TesteNoNavegador):
    # C238: as Instruções são as do domínio e não mexem na partida
    def test_c238(self):
        with no_ar() as servidor:
            porta = servidor.server_port
            pedir_json(porta, "POST", "/api/fase/3/iniciar", {"cenario": "s1"})
            pedir_json(porta, "POST", "/api/fase/3/acao",
                       {"acao": {"tipo": "MOVER", "destino": "B"}})
            antes = obter(porta, "/api/estado")
            resposta = obter(porta, "/api/instrucoes/3")
            depois = obter(porta, "/api/estado")
        dominio = instrucoes(3)
        for campo in ("titulo", "objetivo", "comandos", "selo", "regras"):
            with self.subTest(campo=campo):
                self.assertEqual(resposta[campo], dominio[campo])
        for recusa in RECUSAS_DA_FASE_3:
            self.assertIn(recusa, [regra["exemplo"] for regra in resposta["regras"]])
        self.assertEqual(antes, depois)

    # C239: o exemplo de S0 com as cinco respostas de uma partida temporária
    def test_c239(self):
        with no_ar() as servidor:
            exemplo = obter(servidor.server_port, "/api/instrucoes/3")["exemplo"]
        self.assertEqual(exemplo["cenario"], "s0")
        self.assertEqual([acao["destino"] for acao in exemplo["acoes"]], list("BFDBF"))
        respostas = exemplo["respostas"]
        self.assertEqual(len(respostas), 5)
        self.assertEqual((respostas[1]["resultado"], respostas[1]["motivo"]),
                         ("BLOQUEADO", "porta AUT@BF fechada (requer AUT)"))
        self.assertEqual(respostas[4]["resultado"], "OBJETIVO")

    # C240: não há Instruções da Fase 6
    def test_c240(self):
        with no_ar() as servidor:
            status, corpo = pedir_json(servidor.server_port, "GET", "/api/instrucoes/6")
            for numero in range(1, 6):
                self.assertEqual(len(obter(servidor.server_port,
                                           f"/api/instrucoes/{numero}")["exemplo"]["respostas"]),
                                 len(instrucoes(numero)["exemplo"]["acoes"]))
        self.assertEqual((status, corpo["motivo"]), (404, "não encontrado"))

    # C241: os cinco blocos, com bfs_dfs na ordem do Merge Sort por expandidos
    def test_c241(self):
        with no_ar() as servidor:
            porta = servidor.server_port
            pedir_json(porta, "POST", "/api/resolver", {"cenario": "s1", "algoritmo": "bfs"})
            pedir_json(porta, "POST", "/api/resolver", {"cenario": "s0", "algoritmo": "dfs"})
            resposta = obter(porta, "/api/resultados")
        for chave in ("execucoes", "benchmarks", "bfs_dfs", "relatorio_final", "uso_iag"):
            self.assertIn(chave, resposta)
        self.assertEqual([(l["cenario"], l["algoritmo"], l["politica"], l["expandidos"])
                          for l in resposta["bfs_dfs"]], ORDEM)
        execucoes = resposta["execucoes"]
        self.assertEqual([e["cenario"] for e in execucoes], ["s0", "s1"])  # menos expandidos
        self.assertEqual([e["numero"] for e in execucoes], [2, 1])

    # C242: o benchmark gravado, ou null com o comando a rodar
    def test_c242(self):
        arquivo = RAIZ / "docs" / "relatorio" / "benchmark.json"
        with no_ar() as servidor:
            presente = obter(servidor.server_port, "/api/resultados")
            with mock.patch.object(modulo_api, "BENCHMARK", RAIZ / "nao_existe.json"):
                ausente = obter(servidor.server_port, "/api/resultados")
        self.assertEqual(presente["benchmarks"], json.loads(arquivo.read_text(encoding="utf-8")))
        self.assertEqual((ausente["benchmarks"], ausente["aviso"]), (None, SEM_BENCHMARK))

    # C243 (também no navegador): sem a Fase 5, o relatório diz como emiti-lo; com ela, vem
    def test_c243(self):
        api = Api()
        for selo in (1, 2, 3, 4):
            api.progresso.conceder(selo)
        antes = api.tratar("GET", "/api/resultados", {})[1]["relatorio_final"]
        self.assertEqual(antes, {"aviso": "relatório de encerramento ainda não emitido: "
                                          "conclua a Fase 5"})

    # C244: as linhas de docs/uso_iag.md, com as seis colunas do §14.4
    def test_c244(self):
        with no_ar() as servidor:
            uso = obter(servidor.server_port, "/api/resultados")["uso_iag"]
        self.assertEqual(len(uso["cabecalho"]), 6)
        self.assertEqual(len(uso["linhas"]), len(linhas_do_uso_iag()))
        self.assertTrue(all(len(linha) == 6 for linha in uso["linhas"]))
        self.assertEqual([linha[0] for linha in uso["linhas"][:3]], ["1", "2", "3"])
        self.assertEqual(uso["aviso"], "")

    # C245 (também no navegador): sem o arquivo, linhas vazias e o aviso, sem erro
    def test_c245(self):
        with no_ar() as servidor, \
                mock.patch.object(modulo_api, "USO_IAG", RAIZ / "nao_existe.md"):
            uso = obter(servidor.server_port, "/api/resultados")["uso_iag"]
        self.assertEqual((uso["linhas"], uso["aviso"]), ([], "docs/uso_iag.md não encontrado"))

    # C246: POST /api/sair responde e o processo termina com código 0 em até 2 s
    def test_c246(self):
        with socket.socket() as ponta:
            ponta.bind(("127.0.0.1", 0))
            porta = ponta.getsockname()[1]
        processo = subprocess.Popen(
            [sys.executable, "-u", "-B", "-m", "urna_logica", "--sem-navegador", "--porta",
             str(porta)], cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            self.assertIn(f"http://127.0.0.1:{porta}/", processo.stdout.readline().decode())
            status, _, corpo = pedir(porta, "POST", "/api/sair", b"{}",
                                     cabecalhos=[("Content-Type", "application/json")])
            self.assertEqual((status, json.loads(corpo)), (200, {"ok": True, "motivo": ""}))
            self.assertEqual(processo.wait(2), 0)
        finally:
            processo.kill()
            processo.communicate()

    # C247: 0 pede confirmação; confirmada, o servidor para e a tela diz que pode fechar
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c247(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/?movimento=0")
            self.tecla("0")
            self.assertIn("Encerrar o jogo?", self.texto(".confirmar-saida"))
            self.assertEqual(api.posts(), [])
            navegador.tecla("Enter")
            navegador.esperar("document.querySelector('main[data-pronta=\"encerrado\"]')")
            self.assertEqual(self.texto("h1"), "Servidor encerrado. Pode fechar esta aba.")
        self.assertEqual(api.posts(), [("/api/sair", {})])

    # C248: sem servidor, o aviso aparece sobre a última tela
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c248(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/?movimento=0")
            servidor.shutdown()
            servidor.server_close()
            navegador.tecla("1")
            navegador.esperar("document.querySelector('.erro-api')")
            self.assertEqual(self.texto(".erro-api"),
                             "Sem resposta do servidor local. Rode python3 -m urna_logica.")
            self.assertEqual(navegador.avaliar("document.querySelector('main').dataset.tela"),
                             "abertura")

    # C249: a tela mostra as barras na ordem recebida, mesmo fora de ordem
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c249(self):
        with no_ar(ApiForaDeOrdem()) as servidor:
            self.abrir(servidor, "#/resultados?movimento=0")
            self.assertEqual(self.textos(".g7-barra-linha"), BARRAS[::-1])

    # C250: as abas de 1 a 5, os textos da API e a reprodução do exemplo
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c250(self):
        with no_ar() as servidor:
            for numero in range(1, 6):
                with self.subTest(fase=numero):
                    self.abrir(servidor, f"#/instrucoes/{numero}?movimento=0")
                    ficha = instrucoes(numero)
                    tela = self.texto("main")
                    for texto in (ficha["titulo"], ficha["objetivo"], ficha["selo"],
                                  *(regra["regra"] for regra in ficha["regras"])):
                        self.assertIn(texto, tela)
                    self.assertEqual(self.textos(".aba[aria-selected='true']"),
                                     [f"Fase {numero}"])
                    total = len(ficha["exemplo"]["acoes"])
                    self.assertEqual(self.texto(".passo-contador"),
                                     f"jogada {total} de {total}")
            navegador = self.abrir(servidor, "#/instrucoes/3")
            self.assertEqual(self.texto(".passo-contador"), "jogada 1 de 5")
            navegador.tecla("End")
            navegador.esperar("document.querySelector('.passo-contador').textContent"
                              " === 'jogada 5 de 5'")

    # C253: Resultados com as barras, as contagens C e M e o uso de IA
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c253(self):
        with no_ar() as servidor:
            self.abrir(servidor, "#/resultados?movimento=0")
            self.assertEqual(self.textos(".g7-barra-linha"), BARRAS)
            tabela = self.texto(".g7-tabela-cm")
            for texto in ("n = 100", "n = 5 000", "Bubble", "Merge", "Quick"):
                self.assertIn(texto, tabela.replace(" ", " "))
            linhas = self.textos(".g7-tabela-iag tbody tr")
            self.assertEqual(len(linhas), 3)
            self.assertTrue(linhas[0].startswith("1 Codex, 06/12/2026"), linhas[0])

    # C254: as Instruções da Fase 3 no último quadro do exemplo
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c254(self):
        with no_ar() as servidor:
            self.abrir(servidor, "#/instrucoes/3?movimento=0")
            tela = self.texto("main")
            for texto in ("O Mapa das Seções", "Selo 3", "Rota", "JÁ EXPLORADO",
                          *RECUSAS_DA_FASE_3):
                self.assertIn(texto, tela)
            self.assertEqual(len(self.textos(".g7-jogada")), 5)
            self.assertIn("OBJETIVO", self.textos(".g7-jogada")[4])
            self.assertIn("(F,{AUT},e0)", self.textos(".g7-jogada")[4])
            # o aviso tem o olho da captura instrucoes-3, o mesmo da Fase 3
            avisos = self.navegador().avaliar("""[...document.querySelectorAll('.g7-resposta')]
                .filter((r) => r.textContent.includes('JÁ EXPLORADO'))
                .map((r) => r.querySelectorAll('.icone-ja-explorado').length)""")
            self.assertEqual(avisos, [1])


if __name__ == "__main__":
    unittest.main()
