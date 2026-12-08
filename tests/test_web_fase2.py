# W5 da interface web: a Fase 2 pela API e no navegador, e o Resolver da custódia. test_cNNN prova
# o critério NNN de .specs/features/interface-web/checks.md.

import json
import threading

from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json

CADEIA = ["E1", "E2", "E3", "E4", "E5", "E6"]
ALVO = ["E2", "E4", "E1", "E6"]
SOLUCAO = ["GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR", "RETIRAR", "ACEITAR"]


class Jogo:
    def __init__(self, porta):
        self.porta = porta

    def post(self, comando, dados=None):
        status, corpo = pedir_json(self.porta, "POST", f"/api/fase/2/{comando}", dados or {})
        assert status == 200, (status, corpo)
        return corpo

    def iniciar(self):
        return self.post("iniciar")

    def acao(self, tipo):
        return self.post("acao", {"acao": {"tipo": tipo}})

    def desfazer(self):
        return self.post("desfazer")

    def selos(self):
        return pedir_json(self.porta, "GET", "/api/estado")[1]["selos"]


def aplicar_transferencia(estado, evento):
    # a pilha vai da base para o topo; a fila e as listas, da frente (ou início) para o fim
    novo = json.loads(json.dumps(estado))
    origem, destino = novo[evento["de"]], novo[evento["para"]]
    item = origem.pop(0) if evento["sai"] == "frente" else origem.pop()
    assert item == evento["item"], (item, evento)
    if evento["entra"] == "frente":
        destino.insert(0, item)
    else:
        destino.append(item)
    return novo


def estruturas(estado):
    return {nome: estado[nome] for nome in ("fila", "pilha", "lista", "arquivo")}


class TestWebFase2(TesteNoNavegador):
    def desenhado(self):
        return self.navegador().avaliar("""(() => {
            const itens = (seletor) => [...document.querySelectorAll(seletor)]
                .map((n) => n.dataset.item);
            return {fila: itens('.f2-fila .f2-cartao'),
                    pilha: itens('.f2-pilha .f2-cartao').reverse(),
                    lista: itens('.f2-lista .f2-nos .f2-cartao'),
                    arquivo: itens('.f2-arquivo .f2-cartao')};
        })()""")

    def test_c144(self):
        with no_ar() as servidor:
            resposta = Jogo(servidor.server_port).iniciar()
        estado = resposta["estado"]
        self.assertEqual(estruturas(estado),
                         {"fila": CADEIA, "pilha": [], "lista": [], "arquivo": []})
        self.assertEqual((estado["capacidade"], estado["alvo"], estado["esperada"],
                          estado["historico"]), (3, ALVO, "E2", []))
        self.assertEqual(
            [(s["acao"]["tipo"], s["ok"], s["motivo"]) for s in resposta["saidas"]],
            [("ACEITAR", False, "E1 não é a próxima da cadeia (esperada: E2)"),
             ("GUARDAR", True, ""),
             ("ARQUIVAR", False, "E1 pertence à cadeia; não pode ser arquivada"),
             ("RETIRAR", False, "pilha vazia")])

    def test_c149(self):
        roteiro = ["GUARDAR", "ACEITAR", None, None, "GUARDAR", "ACEITAR", "ARQUIVAR", None,
                   "ARQUIVAR", "ACEITAR", "ARQUIVAR", "RETIRAR", "ACEITAR"]
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            estado = jogo.iniciar()["estado"]
            transferidos = 0
            for passo, tipo in enumerate(roteiro):
                with self.subTest(passo=passo, tipo=tipo):
                    resposta = jogo.desfazer() if tipo is None else jogo.acao(tipo)
                    self.assertTrue(resposta["ok"], resposta["motivo"])
                    refeito = estado
                    for evento in resposta["eventos"]:
                        if evento["t"] == "transferir":
                            refeito = aplicar_transferencia(refeito, evento)
                            transferidos += 1
                    estado = resposta["estado"]
                    self.assertEqual(estruturas(refeito), estruturas(estado))
        self.assertEqual(transferidos, len(roteiro))

    def test_c151(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            for tipo in ("GUARDAR", "ACEITAR", "GUARDAR"):
                antes = jogo.acao(tipo)
            dica = jogo.post("dica")
            self.assertEqual((dica["ok"], dica["resultado"], dica["aviso"], dica["eventos"]),
                             (True, None, "sem saída", []))
            self.assertEqual(dica["estado"], antes["estado"])
            self.assertEqual(len(dica["estado"]["historico"]), 3)
            jogo.desfazer()
            self.assertEqual(jogo.post("dica")["aviso"], "há solução")

    def test_c152(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            primeiras = [jogo.acao("GUARDAR") for _ in range(2)]
            terceira = jogo.acao("GUARDAR")
        self.assertEqual([r["aviso"] for r in primeiras], ["", ""])
        self.assertEqual((terceira["resultado"], terceira["aviso"]),
                         ("ACEITO", "sem jogadas: desfaça ou reinicie"))

    def test_c153(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            respostas = []
            fios = [threading.Thread(target=lambda: respostas.append(jogo.acao("GUARDAR")))
                    for _ in range(8)]
            for fio in fios:
                fio.start()
            for fio in fios:
                fio.join()
            final = pedir_json(servidor.server_port, "GET", "/api/estado")[1]["fases"]["2"]
        resultados = sorted((r["resultado"], r["motivo"]) for r in respostas)
        self.assertEqual(resultados,
                         [("ACEITO", "")] * 3
                         + [("BLOQUEADO", "pilha temporária cheia (capacidade 3)")] * 5)
        self.assertEqual(final["estado"]["pilha"], ["E1", "E2", "E3"])

    def test_c154(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            antes = jogo.selos()
            status, busca = pedir_json(servidor.server_port, "POST", "/api/resolver",
                                       {"cenario": "custodia", "algoritmo": "bfs"})
            self.assertEqual((status, busca["sucesso"], len(busca["acoes"])), (200, True, 7))
            self.assertEqual(jogo.selos(), antes)
            for acao in busca["acoes"]:
                ultima = jogo.acao(acao["tipo"])
        self.assertEqual(ultima["resultado"], "OBJETIVO")

    def test_c155(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            jogo.acao("GUARDAR")
            jogo.acao("ACEITAR")
            selos = jogo.selos()
            resposta = jogo.post("reiniciar")
        self.assertEqual(estruturas(resposta["estado"]),
                         {"fila": CADEIA, "pilha": [], "lista": [], "arquivo": []})
        self.assertEqual((resposta["estado"]["historico"], resposta["selos"]), ([], selos))

    def test_c156(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            resposta = jogo.desfazer()
        self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"]),
                         (False, "BLOQUEADO", "nada a desfazer"))

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c158(self):
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/2?jogadas=guardar,aceitar,arquivar,aceitar&movimento=0")
            estado = pedir_json(servidor.server_port, "GET",
                                "/api/estado")[1]["fases"]["2"]["estado"]
            self.assertEqual(self.desenhado(), estruturas(estado))
            medidas = navegador.avaliar("""(() => {
                const caixas = (seletor) => [...document.querySelectorAll(seletor)]
                    .map((n) => n.getBoundingClientRect());
                const fila = caixas('.f2-fila .f2-cartao');
                const pilha = caixas('.f2-pilha .f2-cartao, .f2-pilha .f2-vaga');
                return {
                    filaDeitada: new Set(fila.map((c) => Math.round(c.top))).size,
                    pilhaEmPe: new Set(pilha.map((c) => Math.round(c.left))).size,
                    vagasEItens: pilha.length,
                    topo: [...document.querySelectorAll('.f2-pilha-linha')]
                        .filter((l) => l.textContent.includes('topo →'))
                        .map((l) => l.querySelector('.f2-cartao')?.dataset.item),
                    elos: document.querySelectorAll('.f2-lista .f2-elo').length,
                    banco: !!document.querySelector('.f2-arquivo .icone-banco'),
                };
            })()""")
            ponteiros = self.textos(".f2-palco .ponteiro")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual(medidas, {"filaDeitada": 1, "pilhaEmPe": 1, "vagasEItens": 3,
                                   "topo": ["E1"], "elos": 1, "banco": True})
        self.assertEqual(ponteiros,
                         ["frente →", "← fim", "topo →", "início →", "← fim"])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c160(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/2?jogadas=guardar,aceitar,guardar")
            navegador.avaliar("""(() => {
                window.animacoes = [];
                const original = Element.prototype.animate;
                Element.prototype.animate = function (quadros, opcoes) {
                    window.animacoes.push([this.dataset.item ?? null, opcoes.duration]);
                    return original.call(this, quadros, opcoes);
                };
            })()""")
            self.tecla("t")
            self.assertEqual(navegador.avaliar("window.animacoes"), [["E3", 300]])
            self.assertEqual(self.texto(".f2-lateral .callout-texto"),
                             "topo E3 não é a esperada (E4)")
            self.assertEqual(self.texto(".f2-resultado .resultado-rotulo"), "BLOQUEADO")
            self.assertEqual(navegador.erros(), [])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c162(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(
                servidor, "#/fase/2?jogadas=guardar,aceitar,guardar&movimento=0")
            self.tecla("h")
            self.assertEqual(api.posts()[-1], ("/api/fase/2/dica", {}))
            self.assertEqual(self.texto(".manchete"), "Sem saída.")
            self.tecla("u")
            self.tecla("h")
            self.assertEqual(self.texto(".manchete"), "Há solução.")
            self.assertEqual(navegador.erros(), [])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c163(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/fase/2?movimento=0")
            for tecla in ("g", "a", "q", "t"):
                self.tecla(tecla)
                estado = pedir_json(servidor.server_port, "GET",
                                    "/api/estado")[1]["fases"]["2"]["estado"]
                with self.subTest(tecla=tecla):
                    self.assertEqual(self.desenhado(), estruturas(estado))
            self.assertEqual(self.texto(".f2-resultado .resultado-rotulo"), "BLOQUEADO")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual([corpo["acao"]["tipo"] for caminho, corpo in api.posts()
                          if caminho == "/api/fase/2/acao"],
                         ["GUARDAR", "ACEITAR", "ARQUIVAR", "RETIRAR"])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c164(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/resolver?movimento=0")
            self.tecla("5")
            navegador.esperar("document.querySelector('main.tela-resolver[data-pronta]')")
            self.assertEqual(api.posts()[-1],
                             ("/api/resolver", {"cenario": "custodia", "algoritmo": "bfs",
                                                "politica": "exata", "eventos": True}))
            self.assertEqual(self.texto(".faixa .sobretitulo"), "Resolver · Custódia")
            self.assertEqual(self.textos(".estruturas-acao"), SOLUCAO)
            tela = navegador.avaliar("""({
                mapa: !!document.querySelector('.mapa'),
                politicas: document.querySelectorAll('[data-politica]').length,
                visitados: document.querySelector('.resolver-placar').textContent,
                arvore: document.querySelectorAll('.resolver-arvore svg').length,
                selos: document.querySelector('.selos-texto').textContent,
            })""")
            self.assertEqual(navegador.erros(), [])
        self.assertFalse(tela["mapa"])
        self.assertEqual(tela["politicas"], 0)
        self.assertIn("29", tela["visitados"])
        self.assertEqual((tela["arvore"], tela["selos"]), (1, "0 de 5 selos"))

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c165(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/2?movimento=0")
            self.assertEqual(self.desenhado(),
                             {"fila": CADEIA, "pilha": [], "lista": [], "arquivo": []})
            self.assertEqual(self.textos(".f2-palco .ponteiro"),
                             ["frente →", "← fim", "topo →", "início →", "← fim"])
            self.assertEqual(self.textos(".f2-vaga"), ["vaga"] * 3)
            self.assertTrue(navegador.avaliar(
                "!!document.querySelector('.f2-arquivo .icone-banco')"))
            self.assertEqual(self.textos(".f2-alvo-item"), ALVO)
            self.assertEqual(self.texto(".f2-alvo-esperada"), "E2")
            self.assertEqual(navegador.erros(), [])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c166(self):
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/2?jogadas=guardar,aceitar,guardar,retirar&movimento=0")
            self.assertEqual(self.desenhado(), {"fila": ["E4", "E5", "E6"], "pilha": ["E1", "E3"],
                                                "lista": ["E2"], "arquivo": []})
            self.assertEqual(self.texto(".f2-alvo-esperada"), "E4")
            self.assertEqual(self.texto(".f2-lateral .callout-texto"),
                             "topo E3 não é a esperada (E4)")
            self.assertEqual(self.texto(".f2-resultado .resultado-rotulo"), "BLOQUEADO")
            self.assertEqual(navegador.erros(), [])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c167(self):
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/2?jogadas=guardar,aceitar,arquivar,aceitar,arquivar,retirar,"
                          "aceitar&movimento=0")
            self.assertEqual(self.desenhado(), {"fila": [], "pilha": [], "lista": ALVO,
                                                "arquivo": ["E3", "E5"]})
            self.assertEqual(navegador.avaliar(
                "document.querySelectorAll('.f2-lista .f2-elo').length"), 3)
            self.assertEqual(self.texto(".f2-resultado .resultado-rotulo"), "OBJETIVO")
            self.assertTrue(navegador.avaliar(
                "document.querySelector('.selos [data-selo=\"2\"]').matches('.selo-ganho')"))
            self.assertEqual(navegador.erros(), [])
