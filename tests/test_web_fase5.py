# W8 da interface web: progresso, Fase 5 e Cofre pela API e no navegador. test_cNNN prova o
# critério NNN de .specs/features/interface-web/checks.md.

import contextlib
import json
import time
import unittest
from pathlib import Path

from tests.apoio_cli import pasta_de_trabalho
from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json
from tests.web.preparar_capturas import ARQUIVOS, CUSTODIA, preparar
from urna_logica.interface.web.api import Api

ABERTURA = "Os quatro selos das fases anteriores foram recuperados."
LOTES = ["Verídia-Centro", "Verídia-Norte"]
ROTA = ["A", "C", "E", "C", "J", "I", "J", "K", "L", "G", "D", "F"]
ITENS = ["lote aceito", "lote na ordem de auditoria e conservado", "evidências derivadas = 6",
         "cadeia derivada pela regra", "confirmação de custódia", "lista de custódia = cadeia",
         "rota"]
JOGADAS_DA_AUDITORIA = ("lote:Ver%C3%ADdia-Centro,ordenar:merge:zona.secao.timestamp,"
                        "guardar,aceitar,arquivar,aceitar,arquivar,retirar,aceitar,"
                        "C,E,C,J,I,J,K,L,G,D,F")
NOME_INVALIDO = "nome inválido: use de 1 a 32 letras minúsculas, algarismos ou hífen"


class Cliente:
    def __init__(self, porta):
        self.porta = porta

    def post(self, caminho, dados=None):
        status, corpo = pedir_json(self.porta, "POST", caminho, {} if dados is None else dados)
        assert status == 200, (status, corpo)
        return corpo

    def estado(self):
        return pedir_json(self.porta, "GET", "/api/estado")[1]

    def fase5(self, comando="iniciar", dados=None):
        return self.post(f"/api/fase/5/{comando}", dados)

    def acao(self, tipo, **campos):
        return self.fase5("acao", {"acao": {"tipo": tipo, **campos}})

    def ate_a_rota(self):
        self.fase5()
        self.acao("SELECIONAR", lote="Verídia-Centro")
        self.acao("ORDENAR", algoritmo="merge", criterio=["zona", "secao", "timestamp"])
        for tipo in CUSTODIA:
            ultima = self.acao(tipo)
        return ultima

    def mover(self, *destinos):
        for destino in destinos:
            ultima = self.acao("MOVER", destino=destino)
        return ultima


def com_selos(*selos):
    api = Api()
    for selo in selos:
        api.progresso.conceder(selo)
    return api


@contextlib.contextmanager
def preparado(api=None):
    """Servidor numa pasta temporária com os progressos das capturas, jogados pela API."""
    with pasta_de_trabalho() as pasta:
        preparar(pasta)
        with no_ar(api) as servidor:
            yield servidor


def selos_na_faixa(teste):
    return teste.navegador().avaliar(
        "[...document.querySelectorAll('.selos [data-selo]')]"
        ".map((p) => p.classList.contains('selo-ganho'))")


class TestWebFase5(TesteNoNavegador):
    # C202: sem o selo 4 a Fase 5 recusa, sem estado nem saídas
    def test_c202(self):
        with preparado() as servidor:
            jogo = Cliente(servidor.server_port)
            self.assertTrue(jogo.post("/api/progresso/carregar", {"nome": "selos-123"})["ok"])
            resposta = jogo.fase5()
        self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"],
                          resposta["estado"], resposta["saidas"], resposta["selos"]),
                         (False, "BLOQUEADO", "falta: selo 4", None, [], [1, 2, 3]))

    # C203: com os quatro selos, a abertura e a etapa de lote com os dois lotes
    def test_c203(self):
        with no_ar(com_selos(1, 2, 3, 4)) as servidor:
            resposta = Cliente(servidor.server_port).fase5()
        self.assertTrue(resposta["ok"])
        self.assertTrue(resposta["aviso"].startswith(ABERTURA))
        self.assertEqual((resposta["estado"]["etapa"], resposta["estado"]["lotes"]),
                         ("LOTE", LOTES))
        self.assertEqual([(s["acao"]["lote"], s["ok"], s["motivo"]) for s in resposta["saidas"]],
                         [("Verídia-Centro", True, ""),
                          ("Verídia-Norte", False, "id VR-0107 repetido")])

    # C204: salvar grava progresso/<nome>.json na pasta de trabalho
    def test_c204(self):
        with pasta_de_trabalho() as pasta, no_ar(com_selos(1, 2, 3, 4)) as servidor:
            resposta = Cliente(servidor.server_port).post("/api/progresso/salvar",
                                                          {"nome": "demo"})
            arquivo = json.loads((Path(pasta) / "progresso" / "demo.json").read_text("utf-8"))
        self.assertEqual(resposta, {"ok": True, "motivo": "",
                                    "aviso": "progresso salvo em progresso/demo.json",
                                    "selos": [1, 2, 3, 4]})
        self.assertEqual(arquivo["selos"], [1, 2, 3, 4])

    # C205: um servidor novo carrega o arquivo salvo
    def test_c205(self):
        with pasta_de_trabalho():
            with no_ar(com_selos(1, 2, 3, 4)) as servidor:
                Cliente(servidor.server_port).post("/api/progresso/salvar", {"nome": "demo"})
            with no_ar() as servidor:
                jogo = Cliente(servidor.server_port)
                resposta = jogo.post("/api/progresso/carregar", {"nome": "demo"})
                estado = jogo.estado()
        self.assertEqual((resposta["ok"], resposta["selos"]), (True, [1, 2, 3, 4]))
        self.assertTrue(estado["fase5_liberada"])

    # C206: arquivo corrompido é recusado e os selos ficam
    def test_c206(self):
        conteudos = ("{", '{"versao":1,"selos":[1,9],"log":[]}',
                     '{"versao":1,"selos":[1,1],"log":[]}')
        for conteudo in conteudos:
            with self.subTest(conteudo=conteudo), pasta_de_trabalho() as pasta, \
                    no_ar(com_selos(2)) as servidor:
                destino = Path(pasta) / "progresso"
                destino.mkdir()
                (destino / "demo.json").write_text(conteudo, encoding="utf-8")
                resposta = Cliente(servidor.server_port).post("/api/progresso/carregar",
                                                              {"nome": "demo"})
                self.assertFalse(resposta["ok"])
                self.assertRegex(resposta["motivo"], "^progresso não carregado: "
                                 r"progresso/demo\.json está corrompido \(.+\)$")
                self.assertEqual(resposta["selos"], [2])

    # C207: arquivo que não existe
    def test_c207(self):
        with pasta_de_trabalho(), no_ar() as servidor:
            resposta = Cliente(servidor.server_port).post("/api/progresso/carregar",
                                                          {"nome": "demo"})
        self.assertEqual((resposta["ok"], resposta["motivo"]),
                         (False, "progresso não carregado: progresso/demo.json não existe"))

    # C208 (também no navegador): nomes aceitos e recusados, sem criar arquivo
    def test_c208(self):
        with pasta_de_trabalho() as pasta, no_ar() as servidor:
            jogo = Cliente(servidor.server_port)
            for nome in ("Demo", "a/b", "..", "../x", "", "a" * 33, "ação", "demo.json"):
                for rota in ("salvar", "carregar"):
                    with self.subTest(nome=nome, rota=rota):
                        resposta = jogo.post(f"/api/progresso/{rota}", {"nome": nome})
                        self.assertEqual((resposta["ok"], resposta["motivo"]),
                                         (False, NOME_INVALIDO))
            self.assertEqual(list(Path(pasta).rglob("*")), [])
            for nome in ("demo", "partida-1", "a", "a" * 32):
                with self.subTest(nome=nome):
                    self.assertTrue(jogo.post("/api/progresso/salvar", {"nome": nome})["ok"])
            for corpo in ({}, {"nome": 3}, {"nome": "demo", "outro": 1}):
                status, _ = pedir_json(servidor.server_port, "POST", "/api/progresso/salvar",
                                       corpo)
                self.assertEqual(status, 400, corpo)

    # C209: sem selos, a trava da Fase 5 e o Cofre dizem o que falta
    def test_c209(self):
        with no_ar() as servidor:
            estado = Cliente(servidor.server_port).estado()
        self.assertEqual((estado["fase5_liberada"], estado["fase5_motivo"],
                          estado["cofre_aberto"], estado["cofre_motivo"]),
                         (False, "faltam: selos 1, 2, 3, 4", False,
                          "faltam: selos 1, 2, 3, 4, 5"))

    # C210: com os quatro, o Cofre ainda espera o selo 5
    def test_c210(self):
        with no_ar(com_selos(1, 2, 3, 4)) as servidor:
            estado = Cliente(servidor.server_port).estado()
        self.assertEqual((estado["cofre_aberto"], estado["cofre_motivo"]),
                         (False, "falta: selo 5"))

    # C211: a Fase 5 inteira pela API dá o selo 5 e abre o Cofre
    def test_c211(self):
        with no_ar(com_selos(1, 2, 3, 4)) as servidor:
            jogo = Cliente(servidor.server_port)
            jogo.ate_a_rota()
            ultima = jogo.mover(*ROTA[1:])
            estado = jogo.estado()
        self.assertEqual(ultima["resultado"], "OBJETIVO")
        relatorio = ultima["estado"]["relatorio"]
        self.assertTrue(relatorio["consistente"])
        self.assertEqual([(item["item"], item["ok"]) for item in relatorio["itens"]],
                         [(item, True) for item in ITENS])
        self.assertIn({"t": "selo", "i": 5}, ultima["eventos"])
        self.assertIn({"t": "cofre", "aberto": True}, ultima["eventos"])
        self.assertEqual(ultima["selos"], [1, 2, 3, 4, 5])
        self.assertTrue(estado["cofre_aberto"])

    # C212: a rota curta chega a F sem a cadeia: aceita, avisa e não conclui
    def test_c212(self):
        with no_ar(com_selos(1, 2, 3, 4)) as servidor:
            jogo = Cliente(servidor.server_port)
            jogo.ate_a_rota()
            ultima = jogo.mover("C", "J", "I", "A", "H", "A", "B", "D", "F")
        self.assertEqual((ultima["resultado"], ultima["aviso"], ultima["estado"]["concluida"]),
                         ("ACEITO", "cadeia incompleta: faltam E1, E6", False))

    # C213: o evento da cadeia vem depois do andar (também conferido no navegador)
    def test_c213(self):
        with no_ar(com_selos(1, 2, 3, 4)) as servidor:
            jogo = Cliente(servidor.server_port)
            jogo.ate_a_rota()
            ultima = jogo.mover("C", "E", "C", "J")
        tipos = [evento["t"] for evento in ultima["eventos"]]
        self.assertLess(tipos.index("andar"), tipos.index("cadeia"))
        self.assertIn({"t": "cadeia", "evidencia": "E2", "k": 1}, ultima["eventos"])

    # C214: S3 pelo Resolver, sem selo nenhum
    def test_c214(self):
        with no_ar() as servidor:
            resposta = Cliente(servidor.server_port).post(
                "/api/resolver", {"cenario": "s3", "algoritmo": "bfs", "eventos": True})
        self.assertTrue(resposta["ok"])
        self.assertEqual(resposta["rota"], ROTA)
        metricas = resposta["metricas"]
        self.assertEqual([metricas[c] for c in ("descobertos", "visitados", "expandidos",
                                                "duplicados", "max_fronteira")],
                         [1444, 1146, 1145, 2020, 320])
        self.assertEqual(len(resposta["eventos"]), 5756)

    # C215: 5 756 eventos em 120 passos, e End chega ao fim em menos de 1 s
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c215(self):
        with no_ar() as servidor:
            self.abrir(servidor, "#/resolver?cenario=s3&algoritmo=bfs&passo=1")
            self.assertEqual(self.texto(".passo-contador"), "passo 1 de 120")
            comeco = time.monotonic()
            self.navegador().tecla("End")
            self.navegador().esperar(
                "document.querySelector('.passo-contador').textContent === 'passo 120 de 120'")
            self.assertLess(time.monotonic() - comeco, 1)

    # C217: a escolha S3 do Resolver (tecla 4) manda cenario s3, sem exigir selo
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c217(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/resolver?movimento=0")
            navegador.tecla("4")
            navegador.esperar("document.querySelector('.passo-contador')")  # a tela da busca
            self.parar()
        self.assertEqual([corpo["cenario"] for caminho, corpo in api.posts()
                          if caminho == "/api/resolver"], ["s3"])
        self.assertEqual(api.progresso.selos, [])

    # C220: cada controle da etapa ativa manda a ação dela e a tela passa à etapa seguinte
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c220(self):
        api = ApiEspia()
        for selo in (1, 2, 3, 4):
            api.progresso.conceder(selo)
        etapa = "document.querySelector('.f5-etapa-ativa').dataset.etapa"
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/fase/5?movimento=0")
            self.assertEqual(navegador.avaliar(etapa), "LOTE")
            self.clicar("[data-lote='Verídia-Centro']")
            self.assertEqual(navegador.avaliar(etapa), "ORDENACAO")
            self.clicar("[data-criterio='zona.secao.timestamp']")
            self.clicar("[data-algoritmo='quick']")
            self.clicar("[data-papel='ordenar']")
            self.assertEqual(navegador.avaliar(etapa), "CUSTODIA")
            for tipo in CUSTODIA:
                self.clicar(f"[data-acao='{tipo}']")
            self.assertEqual(navegador.avaliar(etapa), "ROTA")
            self.clicar("[data-destino='C']")
            self.tecla("e")
            self.assertEqual(navegador.avaliar(etapa), "ROTA")
        acoes = [corpo["acao"] for caminho, corpo in api.posts() if caminho == "/api/fase/5/acao"]
        self.assertEqual(acoes, [
            {"tipo": "SELECIONAR", "lote": "Verídia-Centro"},
            {"tipo": "ORDENAR", "algoritmo": "quick",
             "criterio": ["zona", "secao", "timestamp"]},
            *({"tipo": tipo} for tipo in CUSTODIA),
            {"tipo": "MOVER", "destino": "C"}, {"tipo": "MOVER", "destino": "E"}])

    # C224: o menu Jogar traz a trava, o Cofre e o progresso
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c224(self):
        with no_ar() as servidor:
            self.abrir(servidor, "#/jogar?movimento=0")
            tela = self.texto("main")
        for texto in ("faltam: selos 1, 2, 3, 4", "Cofre de Verificação", "Salvar progresso",
                      "Carregar progresso"):
            self.assertIn(texto, tela)

    # C225: salvar pede o nome, chama a API e mostra o aviso ou o motivo
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c225(self):
        api = ApiEspia()
        with pasta_de_trabalho(), no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/jogar?movimento=0")
            for nome, esperado in (("demo", "progresso salvo em progresso/demo.json"),
                                   ("Demo", NOME_INVALIDO)):
                self.clicar("[data-papel='salvar']")
                navegador.avaliar(f"document.querySelector('.confirmacao input').value = '{nome}'")
                self.tecla("Enter")
                navegador.esperar("document.querySelector('.jogar-mensagem')")
                self.assertEqual(self.texto(".jogar-mensagem"), esperado)
        self.assertEqual([corpo for caminho, corpo in api.posts()
                          if caminho == "/api/progresso/salvar"],
                         [{"nome": "demo"}, {"nome": "Demo"}])

    # C226: carregar enche os pontos da faixa, ou diz por que não
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c226(self):
        with preparado() as servidor:
            navegador = self.abrir(servidor, "#/jogar?movimento=0")
            for nome, esperado, selos in (
                    ("nada", "progresso não carregado: progresso/nada.json não existe", 0),
                    ("selos-123", "progresso carregado", 3)):
                self.clicar("[data-papel='carregar']")
                navegador.avaliar(f"document.querySelector('.confirmacao input').value = '{nome}'")
                self.tecla("Enter")
                navegador.esperar("document.querySelector('.jogar-mensagem')?.textContent"
                                  f".startsWith({json.dumps(esperado)})")
                self.assertEqual(selos_na_faixa(self).count(True), selos)

    # C227: na abertura os pontos ganhos enchem um a um, em 0,6 s cada
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c227(self):
        tempos = """document.getAnimations()
            .filter((a) => a.effect.pseudoElement === '::after')
            .map((a) => [a.effect.getTiming().delay, a.effect.getTiming().duration])"""
        with preparado() as servidor:
            navegador = self.abrir(servidor, "#/?progresso=selos-123")
            self.assertEqual(navegador.avaliar(tempos), [[0, 600], [600, 600], [1200, 600]])
            navegador = self.abrir(servidor, "#/?progresso=selos-123&movimento=0")
            self.assertEqual(navegador.avaliar(tempos), [])
            self.assertEqual(navegador.avaliar(
                "document.querySelectorAll('.abertura-selos .selo-ganho').length"), 3)

    # C228: com progresso= na rota, carregar é a primeira chamada
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c228(self):
        api = ApiEspia()
        with preparado(api) as servidor:
            api.pedidos.clear()
            self.abrir(servidor, "#/fase/5?progresso=selos-1234&movimento=0")
        self.assertEqual(api.pedidos[0],
                         ("POST", "/api/progresso/carregar", {"nome": "selos-1234"}))

    # C229: o preparador joga as fases e grava os três progressos
    def test_c229(self):
        with pasta_de_trabalho() as pasta:
            preparar(pasta)
            selos = [json.loads((Path(pasta) / "progresso" / f"{nome}.json").read_text("utf-8"))
                     ["selos"] for nome in ARQUIVOS]
        self.assertEqual(selos, [[1, 2, 3], [1, 2, 3, 4], [1, 2, 3, 4, 5]])

    # C230: desfazer sem histórico
    def test_c230(self):
        with no_ar(com_selos(1, 2, 3, 4)) as servidor:
            jogo = Cliente(servidor.server_port)
            jogo.fase5()
            resposta = jogo.fase5("desfazer")
        self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"]),
                         (False, "BLOQUEADO", "nada a desfazer"))

    # C231 (também no navegador): antes de iniciar, nada vale
    def test_c231(self):
        with no_ar() as servidor:
            jogo = Cliente(servidor.server_port)
            for comando, dados in (("acao", {"acao": {"tipo": "ACEITAR"}}), ("desfazer", {}),
                                   ("reiniciar", {})):
                with self.subTest(comando=comando):
                    resposta = jogo.fase5(comando, dados)
                    self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"]),
                                     (False, "BLOQUEADO", "fase 5 não iniciada"))

    # C232: Fase 5 travada: faixa, cadeado e motivo, sem pipeline
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c232(self):
        with preparado() as servidor:
            navegador = self.abrir(servidor, "#/fase/5?progresso=selos-123&movimento=0")
            self.assertEqual(selos_na_faixa(self), [True, True, True, False, False])
            self.assertEqual(self.texto("h1"), "falta: selo 4")
            self.assertTrue(navegador.avaliar("!!document.querySelector('.trava-cadeado')"))
            self.assertFalse(navegador.avaliar("!!document.querySelector('.f5-pipeline')"))

    # C233: Fase 5 aberta: a manchete da abertura, o pipeline e os dois lotes
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c233(self):
        with preparado() as servidor:
            navegador = self.abrir(servidor, "#/fase/5?progresso=selos-1234&movimento=0")
            self.assertEqual(self.texto("h1"), ABERTURA)
            self.assertIn("Agora é preciso reconstruir a trilha completa", self.texto(
                ".f5-momento"))
            self.assertEqual(self.textos(".f5-etapa-cabeca h2"),
                             ["Lote", "Ordenação", "Custódia", "Rota", "Relatório"])
            self.assertEqual(navegador.avaliar(
                "document.querySelector('.f5-etapa-ativa').dataset.etapa"), "LOTE")
            self.assertEqual(self.textos("[data-lote]"), LOTES)

    # C234: o lote repetido é recusado e a etapa continua no lote
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c234(self):
        with preparado() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Norte"
                          "&movimento=0")
            momento = self.texto(".f5-momento")
            self.assertEqual(navegador.avaliar(
                "document.querySelector('.f5-etapa-ativa').dataset.etapa"), "LOTE")
        self.assertIn("BLOQUEADO", momento)
        self.assertIn("id VR-0107 repetido", momento)

    # C235: a auditoria consistente, com tudo o que cada etapa produziu
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c235(self):
        with preparado() as servidor:
            self.abrir(servidor, "#/fase/5?progresso=selos-1234&movimento=0&jogadas="
                                 + JOGADAS_DA_AUDITORIA)
            self.assertEqual(self.textos(".f5-vetor-ev"), [
                f"E{i} {registro} {zona_secao}" for i, (registro, zona_secao) in enumerate(
                    (("VR-0107", "01/011"), ("VR-0112", "01/012"), ("VR-0103", "01/013"),
                     ("VR-0110", "02/021"), ("VR-0101", "02/022"), ("VR-0105", "03/031")),
                    start=1)])
            self.assertEqual(self.textos(".f5-cadeia dd"),
                             ["E2", "E4", "E1", "E6", "J", "I", "K", "L"])
            rota = self.texto(".f5-etapa-rota")
            self.assertIn("-".join(ROTA), rota)
            self.assertIn("11 movimentos", rota)
            self.assertEqual(len(self.textos(".f5-item .icone-check")), 7)
            self.assertIn("consistente", self.texto(".f5-veredito"))
            self.assertEqual(selos_na_faixa(self), [True] * 5)

    # C236: o Cofre fechado diz que falta o selo 5
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c236(self):
        with preparado() as servidor:
            navegador = self.abrir(servidor, "#/cofre?progresso=selos-1234&movimento=0")
            self.assertEqual(self.texto("h1"), "falta: selo 5")
            self.assertEqual(selos_na_faixa(self), [True, True, True, True, False])
            self.assertEqual(navegador.avaliar(
                "document.querySelector('.trava-figura use').getAttribute('href')"),
                "/static/icones/simbolos.svg#cadeado")

    # C237: o Cofre aberto, com os cinco pontos junto do cadeado e o texto do domínio
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c237(self):
        with preparado() as servidor:
            navegador = self.abrir(servidor, "#/cofre?progresso=cinco-selos&movimento=0")
            self.assertEqual(self.texto("h1"), "Cofre de Verificação aberto")
            self.assertEqual(self.texto(".trava-lede").lower(),
                             "os cinco selos estão reunidos e a trilha é consistente.")
            self.assertEqual(navegador.avaliar(
                "document.querySelectorAll('.trava-selos .selo-ganho').length"), 5)
            self.assertEqual(navegador.avaliar(
                "document.querySelector('.trava-figura use').getAttribute('href')"),
                "/static/icones/simbolos.svg#cadeado-aberto")


if __name__ == "__main__":
    unittest.main()
