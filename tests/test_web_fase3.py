# W2 da interface web: a Fase 3 pela API e no navegador. test_cNNN prova o critério NNN de
# .specs/features/interface-web/checks.md.

import json
import unittest

from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar, pedir
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json
from urna_logica.algoritmos.busca import sucessores
from urna_logica.dominio.mapa import carregar_cenario
from urna_logica.interface.web.api import Api

CHAVES_DO_ENVELOPE = {"ok", "motivo", "resultado", "aviso", "estado", "saidas", "eventos", "selos"}


class Jogo:
    def __init__(self, porta):
        self.porta = porta

    def post(self, comando, dados):
        status, corpo = pedir_json(self.porta, "POST", f"/api/fase/3/{comando}", dados)
        assert status == 200, (status, corpo)
        return corpo

    def iniciar(self, cenario):
        return self.post("iniciar", {"cenario": cenario})

    def mover(self, destino):
        return self.post("acao", {"acao": {"tipo": "MOVER", "destino": destino}})

    def desfazer(self):
        return self.post("desfazer", {})

    def reiniciar(self):
        return self.post("reiniciar", {})

    def estado(self):
        return pedir_json(self.porta, "GET", "/api/estado")[1]


def caminhos_ate_os_estados(fase):
    # (estado, ações) de cada estado não objetivo alcançável, em largura pelas regras da fase
    inicial = fase.estado_inicial()
    achados = {inicial: []}
    fila = [inicial]
    for estado in fila:
        if fase.objetivo(estado):
            continue
        for acao, novo in sucessores(fase, estado):
            if novo not in achados:
                achados[novo] = achados[estado] + [acao["destino"]]
                fila.append(novo)
    return [(estado, caminho) for estado, caminho in achados.items() if not fase.objetivo(estado)]


def refazer_eventos(anterior, eventos):
    estado = json.loads(json.dumps(anterior))
    for evento in eventos:
        if evento["t"] == "andar":
            estado["pos"], estado["energia"] = evento["para"], evento["energia"]
            estado["trilha"].append(evento["para"])
        elif evento["t"] == "pista":
            estado["pistas"].append(evento["id"])
        elif evento["t"] == "porta":
            estado["portas"].append(evento["id"])
        else:
            assert evento["t"] == "mecanismo", evento
    return estado


class TestWebFase3(TesteNoNavegador):
    # C47: POST sem Content-Type de JSON é 415; com charset vale
    def test_c047(self):
        with no_ar() as servidor:
            porta = servidor.server_port
            corpo = json.dumps({"cenario": "s1"}).encode()
            for cabecalhos in ([], [("Content-Type", "text/plain")]):
                with self.subTest(cabecalhos=cabecalhos):
                    status, resposta = pedir_json(porta, "POST", "/api/fase/3/iniciar",
                                                  corpo=corpo, cabecalhos=cabecalhos)
                    self.assertEqual(status, 415)
                    self.assertEqual(resposta, {"ok": False,
                                                "motivo": "envie Content-Type: application/json"})
            status, resposta = pedir_json(
                porta, "POST", "/api/fase/3/iniciar", corpo=corpo,
                cabecalhos=[("Content-Type", "application/json; charset=utf-8")])
        self.assertEqual((status, resposta["ok"]), (200, True))

    # C48: corpo que não é objeto JSON em UTF-8 é 400
    def test_c048(self):
        with no_ar() as servidor:
            for corpo in (b'{"acao":', b"[1,2]", b"\xff"):
                with self.subTest(corpo=corpo):
                    status, resposta = pedir_json(servidor.server_port, "POST",
                                                  "/api/fase/3/acao", corpo=corpo)
                    self.assertEqual(status, 400)
                    self.assertEqual(resposta, {"ok": False, "motivo": "JSON malformado"})

    # C49: campo fora do contrato é 400, sem tocar em sessão nem progresso
    def test_c049(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s1")
            jogo.mover("B")
            antes = jogo.estado()
            casos = (("iniciar", {"cenario": "s9"}, "cenario"),
                     ("iniciar", {}, "cenario"),
                     ("iniciar", {"cenario": "s1", "x": 1}, "x"),
                     ("acao", {}, "acao"),
                     ("acao", {"acao": "MOVER"}, "acao"),
                     ("acao", {"acao": {"destino": "C"}}, "acao"),
                     ("acao", {"acao": {"tipo": "MOVER", "destino": 3}}, "acao"),
                     ("desfazer", {"x": 1}, "x"),
                     ("reiniciar", {"cenario": "s1"}, "cenario"))
            for comando, dados, campo in casos:
                with self.subTest(comando=comando, dados=dados):
                    status, resposta = pedir_json(servidor.server_port, "POST",
                                                  f"/api/fase/3/{comando}", dados)
                    self.assertEqual(status, 400)
                    self.assertEqual(resposta, {"ok": False, "motivo": f"campo inválido: {campo}"})
            self.assertEqual(jogo.estado(), antes)

    # C51: com mais de um defeito, vale a ordem Host, rota, método, Content-Type, JSON e campo
    def test_c051(self):
        with no_ar() as servidor:
            porta = servidor.server_port
            status, _, corpo = pedir(porta, "GET", "/api/fase/3/acao", host="outro.invalid:8765")
            self.assertEqual((status, json.loads(corpo)["motivo"]), (403, "host não permitido"))
            status, resposta = pedir_json(porta, "POST", "/api/fase/6/iniciar", corpo=b"{}",
                                          cabecalhos=[])
            self.assertEqual((status, resposta["motivo"]), (404, "não encontrado"))
            status, resposta = pedir_json(porta, "POST", "/api/fase/3/acao", corpo=b"{",
                                          cabecalhos=[])
            self.assertEqual(status, 415)
            status, resposta = pedir_json(porta, "POST", "/api/fase/3/iniciar", corpo=b"{")
            self.assertEqual((status, resposta["motivo"]), (400, "JSON malformado"))

    # C52: GET numa rota de jogada é 405 com Allow: POST
    def test_c052(self):
        with no_ar() as servidor:
            status, cabecalhos, corpo = pedir(servidor.server_port, "GET", "/api/fase/3/acao")
        self.assertEqual(status, 405)
        self.assertEqual(cabecalhos["Allow"], "POST")
        self.assertEqual(json.loads(corpo), {"ok": False, "motivo": "método não permitido"})

    # C53: iniciar S1
    def test_c053(self):
        with no_ar() as servidor:
            resposta = Jogo(servidor.server_port).iniciar("s1")
        self.assertEqual((resposta["ok"], resposta["resultado"], resposta["eventos"]),
                         (True, None, []))
        estado = resposta["estado"]
        esperado = {"cenario": "s1", "pos": "A", "pistas": [], "portas": [], "k": 0,
                    "energia": 6, "chave": [0, 0, 0, 0, 6], "trilha": [], "historico": []}
        self.assertEqual({chave: estado[chave] for chave in esperado}, esperado)
        self.assertEqual([(s["acao"], s["ok"]) for s in resposta["saidas"]],
                         [({"tipo": "MOVER", "destino": "B"}, True),
                          ({"tipo": "MOVER", "destino": "C"}, True)])

    # C54: as oito chaves sempre; motivo "" quando ok e aviso "" sem aviso
    def test_c054(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            sem_partida = jogo.desfazer()
            respostas = [jogo.iniciar("s1"), jogo.mover("B"), jogo.mover("F"), jogo.desfazer(),
                         jogo.reiniciar()]
        self.assertEqual(set(sem_partida), CHAVES_DO_ENVELOPE)
        for resposta in respostas:
            with self.subTest(resultado=resposta["resultado"]):
                self.assertEqual(set(resposta), CHAVES_DO_ENVELOPE)
                if resposta["ok"]:
                    self.assertEqual(resposta["motivo"], "")
        self.assertEqual([r["aviso"] for r in respostas[1:]], ["", "", "", ""])
        self.assertEqual(respostas[2]["ok"], False)

    # C55: recusa é 200, não muda nada e o desfazer seguinte desfaz a jogada anterior
    def test_c055(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s0")
            jogo.mover("B")
            antes = pedir(servidor.server_port, "GET", "/api/estado")[2]
            recusa = jogo.mover("F")
            depois = pedir(servidor.server_port, "GET", "/api/estado")[2]
            volta = jogo.desfazer()
        self.assertEqual((recusa["ok"], recusa["resultado"], recusa["motivo"], recusa["eventos"]),
                         (False, "BLOQUEADO", "porta AUT@BF fechada (requer AUT)", []))
        self.assertEqual(antes, depois)
        self.assertEqual((volta["resultado"], volta["estado"]["pos"], volta["estado"]["energia"]),
                         ("ACEITO", "A", 4))

    # C57: desfazer sem histórico
    def test_c057(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s1")
            resposta = jogo.desfazer()
        self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"]),
                         (False, "BLOQUEADO", "nada a desfazer"))

    # C59: fase concluída recusa jogada e desfazer; reiniciar e estado continuam
    def test_c059(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s1")
            for destino in "BDF":
                fim = jogo.mover(destino)
            recusas = [jogo.mover("D"), jogo.desfazer()]
            estado = jogo.estado()
            novo = jogo.reiniciar()
        self.assertEqual(fim["resultado"], "OBJETIVO")
        for resposta in recusas:
            self.assertEqual((resposta["resultado"], resposta["motivo"]),
                             ("BLOQUEADO", "fase concluída"))
        self.assertEqual(estado["fases"]["3"]["estado"]["pos"], "F")
        self.assertEqual((novo["ok"], novo["estado"]["pos"]), (True, "A"))

    # C60: reiniciar volta ao começo e os selos ficam iguais
    def test_c060(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s1")
            jogo.mover("B")
            antes = jogo.mover("D")
            resposta = jogo.reiniciar()
        estado = resposta["estado"]
        self.assertEqual((estado["pos"], estado["pistas"], estado["portas"], estado["k"],
                          estado["energia"], estado["historico"]), ("A", [], [], 0, 6, []))
        self.assertEqual((resposta["resultado"], resposta["eventos"], resposta["selos"]),
                         (None, [], antes["selos"]))

    # C61 (também conferido no navegador): antes de iniciar, 200 com "fase 3 não iniciada"
    def test_c061(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            respostas = [jogo.mover("B"), jogo.desfazer(), jogo.reiniciar()]
            estado = jogo.estado()
        for resposta in respostas:
            self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"]),
                             (False, "BLOQUEADO", "fase 3 não iniciada"))
        self.assertIsNone(estado["fases"]["3"])

    # C62: GET /api/estado traz o estado e as saídas da última resposta da Fase 3
    def test_c062(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            for resposta in (jogo.iniciar("s0"), jogo.mover("B"), jogo.mover("F"),
                             jogo.desfazer(), jogo.reiniciar()):
                with self.subTest(resultado=resposta["resultado"]):
                    ultima = jogo.mover("B")
                    self.assertEqual(jogo.estado()["fases"]["3"],
                                     {"estado": ultima["estado"], "saidas": ultima["saidas"]})
                    jogo.reiniciar()
            resposta = jogo.mover("B")
            self.assertEqual(jogo.estado()["fases"]["3"],
                             {"estado": resposta["estado"], "saidas": resposta["saidas"]})

    # C63: em todo estado alcançável de S0 e S1, a API aceita exatamente os sucessores
    def test_c063(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            for cenario in ("s0", "s1"):
                fase = carregar_cenario(cenario)
                for estado, caminho in caminhos_ate_os_estados(fase):
                    with self.subTest(cenario=cenario, caminho="".join(caminho)):
                        self._conferir_saidas(jogo, fase, cenario, estado, caminho)

    def _conferir_saidas(self, jogo, fase, cenario, estado, caminho):
        def repetir():
            resposta = jogo.iniciar(cenario)
            for destino in caminho:
                resposta = jogo.mover(destino)
            return resposta

        resposta = repetir()
        regras = {acao["destino"]: fase.validar(estado, acao)
                  for acao in fase.acoes_candidatas(estado)}
        self.assertEqual({s["acao"]["destino"]: (s["ok"], s["motivo"]) for s in resposta["saidas"]},
                         {d: (ok, motivo or "") for d, (ok, motivo) in regras.items()})
        aceitas = []
        for destino, (_, motivo) in regras.items():
            jogada = jogo.mover(destino)
            if jogada["resultado"] == "BLOQUEADO":
                self.assertEqual(jogada["motivo"], motivo)
                continue
            aceitas.append(destino)
            if jogada["resultado"] == "OBJETIVO":
                repetir()
            else:
                self.assertEqual(jogo.desfazer()["estado"]["chave"], list(fase.chave(estado)))
        self.assertEqual(aceitas, [acao["destino"] for acao, _ in sucessores(fase, estado)])

    # C64: refazer os eventos sobre o estado anterior dá o estado da resposta
    def test_c064(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            tipos = set()
            for cenario in ("s0", "s1", "s2"):
                fase = carregar_cenario(cenario)
                for _, caminho in caminhos_ate_os_estados(fase):
                    anterior = jogo.iniciar(cenario)["estado"]
                    for destino in caminho:
                        resposta = jogo.mover(destino)
                        depois = resposta["estado"]
                        tipos.update(evento["t"] for evento in resposta["eventos"])
                        refeito = refazer_eventos(anterior, resposta["eventos"])
                        for campo in ("pos", "energia", "trilha"):
                            self.assertEqual(refeito[campo], depois[campo])
                        for campo in ("pistas", "portas"):
                            self.assertEqual(sorted(refeito[campo]), depois[campo])
                        anterior = depois
        self.assertEqual(tipos - {"selo"}, {"andar", "pista", "porta", "mecanismo"})

    # C65 (também conferido no navegador): os eventos de B para D em S1
    def test_c065(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s1")
            jogo.mover("B")
            resposta = jogo.mover("D")
        self.assertEqual(resposta["eventos"], [
            {"t": "andar", "de": "B", "para": "D", "energia": 4}, {"t": "pista", "id": "AUT"},
            {"t": "porta", "id": "AUT@DF"}, {"t": "porta", "id": "AUT@EF"}])
        estado = resposta["estado"]
        self.assertEqual((estado["pos"], estado["pistas"], estado["portas"], estado["k"],
                          estado["energia"], estado["chave"]),
                         ("D", ["AUT"], ["AUT@DF", "AUT@EF"], 0, 4, [3, 1, 3, 0, 4]))
        self.assertEqual(estado["historico"], [{"tipo": "MOVER", "de": "B", "destino": "D"},
                                               {"tipo": "MOVER", "de": "A", "destino": "B"}])

    # C66: voltar a um vértice com a pista já coletada só traz o andar
    def test_c066(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s1")
            for destino in "BDB":
                jogo.mover(destino)
            resposta = jogo.mover("D")
        self.assertEqual(resposta["eventos"],
                         [{"t": "andar", "de": "B", "para": "D", "energia": 2}])

    # C67 (também conferido no navegador): o desfazer é um andar no sentido inverso
    def test_c067(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar("s1")
            jogo.mover("B")
            jogo.mover("D")
            resposta = jogo.desfazer()
        self.assertEqual(resposta["eventos"],
                         [{"t": "andar", "de": "D", "para": "B", "energia": 5}])
        estado = resposta["estado"]
        self.assertEqual((estado["pos"], estado["pistas"], estado["portas"], estado["k"],
                          estado["energia"], estado["chave"]),
                         ("B", [], [], 0, 5, [1, 0, 0, 0, 5]))

    # C68: o cenário para desenhar
    def test_c068(self):
        with no_ar() as servidor:
            status, resposta = pedir_json(servidor.server_port, "GET", "/api/cenario/s1")
        self.assertEqual((status, resposta["ok"]), (200, True))
        cenario = resposta["cenario"]
        self.assertEqual(cenario["id"], "s1")
        self.assertTrue(cenario["nome"])
        self.assertEqual([v["id"] for v in cenario["vertices"]], list("ABCDEF"))
        for vertice in cenario["vertices"]:
            self.assertTrue(0 <= vertice["x"] <= 1200 and 0 <= vertice["y"] <= 800, vertice)
        self.assertEqual(len(cenario["arestas"]), 7)
        self.assertEqual(cenario["portas"], [
            {"id": "AUT@DF", "aresta": ["D", "F"], "requisito": "AUT"},
            {"id": "AUT@EF", "aresta": ["E", "F"], "requisito": "AUT"}])
        self.assertEqual((cenario["inicio"], cenario["destino"], cenario["energia_inicial"]),
                         ("A", "F", 6))

    # C69: cenário que não existe é 404
    def test_c069(self):
        with no_ar() as servidor:
            status, resposta = pedir_json(servidor.server_port, "GET", "/api/cenario/s9")
        self.assertEqual((status, resposta), (404, {"ok": False, "motivo": "não encontrado"}))

    # C70: sem cenário nem jogadas, retoma a partida; sem partida, só as abas
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c070(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/fase/3?movimento=0")
            self.assertEqual(self.textos(".faixa [role=tab]"), ["S0", "S1", "S2"])
            self.assertEqual(navegador.avaliar("document.querySelectorAll('.mapa').length"), 0)
            self.assertEqual(api.posts(), [])
            self.clicar("[data-mapa=s1]")
            self.assertEqual(api.posts(), [("/api/fase/3/iniciar", {"cenario": "s1"})])
            self.assertEqual(
                navegador.avaliar("document.querySelectorAll('.mapa [data-vertice]').length"), 6)
            self.tecla("B")
            self.abrir(servidor, "#/fase/3?movimento=0")
            self.assertEqual(len(api.posts()), 2)
            self.assertEqual(self.texto(".f3-energia .placar-menor-numero"), "5")
            self.assertEqual(self.texto(".f3-trilha-texto"), "A → B")
            self.assertEqual(navegador.erros(), [])

    # C71: a rota com cenário e jogadas pede iniciar e uma jogada por ficha, mesmo com recusa
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c071(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor,
                                   "#/fase/3?cenario=s0&jogadas=F,B,desfazer,B&movimento=0")
            self.assertEqual(api.posts(), [
                ("/api/fase/3/iniciar", {"cenario": "s0"}),
                ("/api/fase/3/acao", {"acao": {"tipo": "MOVER", "destino": "F"}}),
                ("/api/fase/3/acao", {"acao": {"tipo": "MOVER", "destino": "B"}}),
                ("/api/fase/3/desfazer", {}),
                ("/api/fase/3/acao", {"acao": {"tipo": "MOVER", "destino": "B"}})])
            self.assertEqual(self.texto(".f3-energia .placar-menor-numero"), "3")
            self.assertEqual(self.texto(".f3-trilha-texto"), "A → B")
            self.assertEqual(self.texto(".f3-resultado .resultado-rotulo"), "ACEITO")
            self.assertEqual(navegador.erros(), [])

    # C74: o mapa nas coordenadas do cenário, com cadeados, ficha, casa, alvo, energia e chave
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c074(self):
        with no_ar() as servidor:
            cenario = pedir_json(servidor.server_port, "GET", "/api/cenario/s1")[1]["cenario"]
            navegador = self.abrir(servidor, "#/fase/3?cenario=s1&movimento=0")
            tela = navegador.avaliar("""(() => {
                const numero = (n, a) => Number(n.getAttribute(a));
                const todos = [...document.querySelectorAll('main *')].filter((n) =>
                    [...n.childNodes].some((f) => f.nodeType === 3 && f.textContent.trim()));
                return {
                    vertices: Object.fromEntries(
                        [...document.querySelectorAll('.mapa [data-vertice]')].map((g) => {
                            const c = g.querySelector('circle');
                            return [g.dataset.vertice, [numero(c, 'cx'), numero(c, 'cy')]];
                        })),
                    fechados: [...document.querySelectorAll('.mapa [data-porta]')]
                        .filter((g) => g.dataset.aberta === 'nao').map((g) => g.dataset.porta),
                    icones: [...document.querySelectorAll('.mapa use')]
                        .map((u) => u.getAttribute('href').split('#')[1]),
                    ficha: !!document.querySelector('.mapa .ficha use[href$="#pessoa"]'),
                    segmentos: document.querySelectorAll('.f3-segmento').length,
                    cheios: document.querySelectorAll('.f3-segmento-cheio').length,
                    trilha: document.querySelector('.f3-trilha-texto').textContent,
                    mono: [...new Set(todos.filter((n) =>
                        getComputedStyle(n).fontFamily.includes('monospace'))
                        .map((n) => n.textContent))],
                };
            })()""")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual(sorted(tela["vertices"]), list("ABCDEF"))
        base_x, base_y = tela["vertices"]["A"]
        origem = next(v for v in cenario["vertices"] if v["id"] == "A")
        for vertice in cenario["vertices"]:
            x, y = tela["vertices"][vertice["id"]]
            self.assertAlmostEqual(x - base_x, 0.9 * (vertice["x"] - origem["x"]), delta=0.2)
            self.assertAlmostEqual(y - base_y, 0.9 * (vertice["y"] - origem["y"]), delta=0.2)
        self.assertEqual(tela["fechados"], ["AUT@DF", "AUT@EF"])
        self.assertEqual(tela["icones"].count("cadeado"), 2)
        self.assertIn("casa", tela["icones"])
        self.assertIn("alvo", tela["icones"])
        self.assertTrue(tela["ficha"])
        self.assertEqual((tela["segmentos"], tela["cheios"], tela["trilha"]), (6, 6, "A"))
        self.assertEqual(tela["mono"], ["(0,0,0,0,6)"])

    # C75: clique no vértice, a letra dele ou as setas e Enter numa saída mandam MOVER
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c075(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/fase/3?cenario=s1&movimento=0")
            self.clicar(".mapa [data-vertice=B] circle")
            self.tecla("d")
            for _ in range(3):
                self.tecla("ArrowDown")
            self.assertEqual(navegador.avaliar("document.activeElement.dataset.destino"), "F")
            self.tecla("Enter")
            self.assertEqual([corpo["acao"]["destino"] for _, corpo in api.posts()[1:]],
                             ["B", "D", "F"])
            self.assertEqual(self.texto(".f3-resultado .resultado-rotulo"), "OBJETIVO")
            self.assertEqual(self.texto(".manchete"), "Rota concluída: A → B → D → F")
            self.assertEqual(navegador.erros(), [])

    # C79: o último quadro vem do estado da resposta, não do que a animação acumulou
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c079(self):
        class ApiQueMente(Api):
            def tratar(self, metodo, caminho, corpo):
                status, resposta = super().tratar(metodo, caminho, corpo)
                for evento in resposta.get("eventos", []):
                    if evento["t"] == "andar" and evento["energia"] == 4:
                        resposta["estado"]["energia"] = 9
                return status, resposta

        with no_ar(ApiQueMente()) as servidor:
            navegador = self.abrir(servidor, "#/fase/3?cenario=s1")
            self.tecla("B")
            self.assertEqual(self.texto(".f3-energia .placar-menor-numero"), "5")
            self.tecla("D")
            self.assertEqual(self.texto(".f3-energia .placar-menor-numero"), "9")
            self.assertEqual(navegador.erros(), [])

    # C82: o anúncio é "<resultado>: <motivo ou aviso>", ou só o resultado
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c082(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/3?cenario=s0&movimento=0")
            anuncio = "document.getElementById('anuncio').textContent.trim()"
            self.tecla("B")
            self.assertEqual(navegador.avaliar(anuncio), "ACEITO")
            self.tecla("F")
            self.assertEqual(navegador.avaliar(anuncio),
                             "BLOQUEADO: porta AUT@BF fechada (requer AUT)")
            self.assertEqual(navegador.avaliar(
                "document.querySelectorAll('[aria-live]').length"), 1)
            self.assertEqual(navegador.erros(), [])


if __name__ == "__main__":
    unittest.main()
