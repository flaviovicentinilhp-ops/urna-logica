# W4 da interface web: a Fase 1 pela API e no navegador. test_cNNN prova o critério NNN de
# .specs/features/interface-web/checks.md.

from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json
from urna_logica.dominio.fase1 import Fase1

AUDITORIA = ["zona", "secao", "timestamp"]
EMBARALHADO = ["VR-0026", "VR-0014", "VR-0061", "VR-0072", "VR-0033", "VR-0052", "VR-0019",
               "VR-0081", "VR-0045", "VR-0038", "VR-0090", "VR-0007"]
ORDEM_DE_AUDITORIA = ["VR-0072", "VR-0052", "VR-0090", "VR-0007", "VR-0033", "VR-0026", "VR-0038",
                      "VR-0061", "VR-0014", "VR-0019", "VR-0045", "VR-0081"]
SO_POR_ZONA = ["VR-0072", "VR-0052", "VR-0090", "VR-0007", "VR-0026", "VR-0061", "VR-0033",
               "VR-0038", "VR-0014", "VR-0019", "VR-0081", "VR-0045"]
# algoritmo -> (comparações, movimentações) sobre o vetor embaralhado com a semente 2026
CUSTOS = {"bubble": (63, 99), "merge": (27, 88), "quick": (54, 95)}


class Jogo:
    def __init__(self, porta):
        self.porta = porta

    def post(self, comando, dados=None):
        status, corpo = pedir_json(self.porta, "POST", f"/api/fase/1/{comando}", dados or {})
        assert status == 200, (status, corpo)
        return corpo

    def iniciar(self):
        return self.post("iniciar")

    def acao(self, tipo, **campos):
        return self.post("acao", {"acao": {"tipo": tipo, **campos}})


def ordenar_pela_api(porta, algoritmo, **outros):
    pedido = {"algoritmo": algoritmo, "criterio": AUDITORIA, "seed": 2026, "eventos": True,
              **outros}
    status, resposta = pedir_json(porta, "POST", "/api/ordenar", pedido)
    assert status == 200, (status, resposta)
    return resposta


def ids(registros):
    return [registro["id_registro"] for registro in registros]


class TestWebFase1(TesteNoNavegador):
    def vetor(self):
        return self.navegador().avaliar(
            "[...document.querySelectorAll('.f1-vetor .f1-registro')].map((n) => n.dataset.id)")

    def placar(self):
        return self.textos(".f1-lateral .placar-numero")

    def test_c121(self):
        with no_ar() as servidor:
            for algoritmo, (comparacoes, movimentacoes) in CUSTOS.items():
                with self.subTest(algoritmo=algoritmo):
                    resposta = ordenar_pela_api(servidor.server_port, algoritmo)
                    contadores = resposta["contadores"]
                    self.assertEqual((contadores["comparacoes"], contadores["movimentacoes"]),
                                     (comparacoes, movimentacoes))
                    tipos = [evento["t"] for evento in resposta["eventos"]]
                    self.assertEqual((tipos.count("comparar"), tipos.count("mover")),
                                     (comparacoes, movimentacoes))

    def test_c122(self):
        with no_ar() as servidor:
            for algoritmo in CUSTOS:
                with self.subTest(algoritmo=algoritmo):
                    resposta = ordenar_pela_api(servidor.server_port, algoritmo)
                    celulas = {f"v[{i}]": id_ for i, id_ in enumerate(ids(resposta["vetor_inicial"]))}
                    for evento in resposta["eventos"]:
                        if evento["t"] == "mover":
                            celulas[evento["para"]] = celulas[evento["de"]]
                    refeito = [celulas[f"v[{i}]"] for i in range(len(resposta["vetor"]))]
                    self.assertEqual(refeito, ids(resposta["vetor"]))
                    self.assertEqual(refeito, ORDEM_DE_AUDITORIA)

    def test_c129(self):
        fase = Fase1()
        inicial = fase.estado_inicial()
        with no_ar() as servidor:
            resposta = Jogo(servidor.server_port).iniciar()
        estado = resposta["estado"]
        self.assertEqual(estado["seed"], 2026)
        self.assertEqual(ids(estado["vetor"]), EMBARALHADO)
        self.assertEqual(estado["vetor"][0],
                         dict(zip(inicial.vetor[0]._fields, inicial.vetor[0])))
        for campo in ("criterio", "algoritmo", "ultima_ordenacao", "ultima_comparacao"):
            self.assertIsNone(estado[campo], campo)
        self.assertEqual(estado["historico"], [])
        esperadas = []
        for tipo in ("ORDENAR", "VALIDAR", "COMPARAR_ALGORITMOS"):
            ok, motivo = fase.validar(inicial, {"tipo": tipo})
            esperadas.append({"acao": {"tipo": tipo}, "ok": ok, "motivo": motivo or ""})
        self.assertEqual(resposta["saidas"], esperadas)

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c130(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(
                servidor, "#/fase/1?jogadas=criterio:zona.secao.timestamp,comparar&movimento=0")
            abas = "[...document.querySelectorAll('.f1-escolha [role=tab]')]"
            sublinhadas = f"{abas}.filter((n) => n.ariaSelected === 'true').map((n) => n.textContent)"
            self.assertEqual(navegador.avaliar(sublinhadas), ["montar… zona, seção, horário"])
            self.assertNotIn("zona, seção, horário",
                             navegador.avaliar(f"{abas}.map((n) => n.textContent)"))
            self.clicar("[data-criterio=montar]")
            for campo in ("secao", "zona"):
                self.clicar(f"[data-campo={campo}]")
            self.clicar(".f1-montar .botao-principal")
            self.assertEqual(api.posts()[-1][1],
                             {"acao": {"tipo": "ESCOLHER_CRITERIO", "campos": ["secao", "zona"]}})
            self.assertEqual(navegador.avaliar(sublinhadas), ["montar… seção, zona"])
            self.clicar("[data-criterio='zona.secao']")
            self.assertEqual(navegador.avaliar(sublinhadas), ["zona, seção"])
            self.assertEqual(navegador.erros(), [])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c133(self):
        api = ApiEspia()
        with no_ar(api) as servidor:
            navegador = self.abrir(
                servidor,
                "#/fase/1?jogadas=criterio:zona,algoritmo:merge,ordenar&movimento=0")
            self.tecla("v")
            marcados = navegador.avaliar(
                "[...document.querySelectorAll('.f1-vetor .f1-linha')].flatMap((linha, i) =>"
                " linha.querySelector('.cartao-erro') ? [i] : [])")
            cor = navegador.avaliar(
                "[getComputedStyle(document.querySelector('.cartao-erro')).borderTopColor,"
                " getComputedStyle(document.documentElement).getPropertyValue('--recusa')]")
            callout = (self.texto(".f1-lateral .callout .sobretitulo"),
                       self.texto(".f1-lateral .callout-texto"))
            self.assertEqual(api.posts()[-1], ("/api/fase/1/acao", {"acao": {"tipo": "VALIDAR"}}))
            self.assertEqual(navegador.erros(), [])
        self.assertEqual(marcados, [5, 6])
        vermelho = cor[1].strip().lstrip("#")
        self.assertEqual(cor[0], "rgb({}, {}, {})".format(
            *(int(vermelho[i:i + 2], 16) for i in (0, 2, 4))))
        self.assertEqual(callout, ("Por que foi recusado",
                                   "VR-0061 (02/014) antes de VR-0033 (02/009): seção"))
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            jogo.acao("ESCOLHER_CRITERIO", campos=["zona"])
            jogo.acao("ESCOLHER_ALGORITMO", algoritmo="merge")
            jogo.acao("ORDENAR")
            recusa = jogo.acao("VALIDAR")
        self.assertEqual(recusa["eventos"],
                         [{"t": "fora_de_ordem", "a": 5, "b": 6, "campo": "secao"}])

    def test_c134(self):
        for algoritmo in CUSTOS:
            with self.subTest(algoritmo=algoritmo), no_ar() as servidor:
                jogo = Jogo(servidor.server_port)
                jogo.iniciar()
                jogo.acao("ESCOLHER_CRITERIO", campos=AUDITORIA)
                jogo.acao("ESCOLHER_ALGORITMO", algoritmo=algoritmo)
                ordenou = jogo.acao("ORDENAR")
                self.assertEqual((ordenou["resultado"], ordenou["selos"]), ("ACEITO", []))
                self.assertNotIn("selo", [evento["t"] for evento in ordenou["eventos"]])
                validou = jogo.acao("VALIDAR")
                self.assertEqual(validou["resultado"], "OBJETIVO")
                self.assertEqual(validou["eventos"], [{"t": "selo", "i": 1}])
                self.assertEqual(validou["selos"], [1])

    def test_c137(self):
        with no_ar() as servidor:
            jogo = Jogo(servidor.server_port)
            jogo.iniciar()
            resposta = jogo.post("desfazer")
        self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"]),
                         (False, "BLOQUEADO", "nada a desfazer"))

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c139(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/1?movimento=0")
            self.assertEqual(self.texto(".faixa .sobretitulo"), "Fase 1 · O Arquivo Embaralhado")
            self.assertEqual(self.vetor(), EMBARALHADO)
            self.assertIn("semente 2026 · critério nenhum · algoritmo nenhum",
                          self.texto(".f1-pe"))
            faixas = navegador.avaliar(
                "[...document.querySelectorAll('.f1-vetor .f1-registro')].map((n) =>"
                " [n.querySelector('.f1-valor').textContent,"
                " [...n.classList].find((c) => c.startsWith('cartao-zona-'))])")
            self.assertEqual(navegador.avaliar(
                "document.querySelectorAll('.f1-escolha [aria-selected=true]').length"), 0)
            self.assertEqual(navegador.erros(), [])
        self.assertEqual(len(faixas), 12)
        for zona, classe in faixas:
            self.assertEqual(classe, f"cartao-zona-{zona}")

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c140(self):
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor,
                "#/fase/1?jogadas=criterio:zona,algoritmo:merge,ordenar,validar&movimento=0")
            self.assertEqual(self.vetor(), SO_POR_ZONA)
            self.assertEqual(navegador.avaliar(
                "[...document.querySelectorAll('.f1-vetor .cartao-erro')].map((n) => n.dataset.id)"),
                ["VR-0061", "VR-0033"])
            self.assertEqual(self.texto(".f1-lateral .callout .sobretitulo"), "Por que foi recusado")
            self.assertEqual(self.texto(".f1-lateral .callout-texto"),
                             "VR-0061 (02/014) antes de VR-0033 (02/009): seção")
            self.assertEqual(self.texto(".f1-resultado .resultado-rotulo"), "BLOQUEADO")
            self.assertEqual(self.placar(), ["29", "88"])
            self.assertEqual(navegador.erros(), [])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c141(self):
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/1?jogadas=criterio:zona.secao.timestamp,comparar&movimento=0")
            raias = navegador.avaliar(
                "[...document.querySelectorAll('.f1-raia')].map((raia) => ({"
                " nome: raia.querySelector('.f1-raia-nome').textContent,"
                " numeros: [...raia.querySelectorAll('.placar-menor-numero')].map((n) =>"
                "   [n.textContent, getComputedStyle(n).fontSize]),"
                " vetor: [...raia.querySelectorAll('.f1-mini')].map((n) => n.dataset.id)}))")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual([raia["nome"] for raia in raias], ["Bubble", "Merge", "Quick"])
        for raia, custo in zip(raias, CUSTOS.values()):
            with self.subTest(raia=raia["nome"]):
                self.assertEqual(raia["numeros"], [[str(n), "44px"] for n in custo])
                self.assertEqual(raia["vetor"], ORDEM_DE_AUDITORIA)

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c142(self):
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,"
                          "ordenar,validar&movimento=0")
            self.assertEqual(self.vetor(), ORDEM_DE_AUDITORIA)
            self.assertEqual(self.placar(), ["27", "88"])
            self.assertEqual(self.texto(".f1-resultado .resultado-rotulo"), "OBJETIVO")
            self.assertTrue(navegador.avaliar(
                "document.querySelector('.selos [data-selo=\"1\"]').matches('.selo-ganho')"))
            self.assertEqual(navegador.erros(), [])

    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c143(self):
        with no_ar() as servidor:
            resposta = ordenar_pela_api(servidor.server_port, "merge")
            self.assertEqual(len(resposta["eventos"]), 115)
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,"
                          "ordenar&passo=40")
            self.assertEqual(self.texto(".passo-contador"), "passo 40 de 115")
            self.assertEqual(self.texto(".execucao"), "eventos da API · pausado")
            rodape = self.texto(".rodape")
            for rotulo in ("Reproduzir", "Avançar", "Pular para o fim", "Velocidade", "0,5×",
                           "1×", "2×", "4×"):
                self.assertIn(rotulo, rodape)
            self.tecla("End")
            self.assertEqual(self.texto(".passo-contador"), "passo 115 de 115")
            self.assertEqual(self.texto(".execucao"), "eventos da API · resultado final")
            self.assertTrue(navegador.avaliar(
                "document.querySelector('.execucao').matches('.execucao-final')"))
            self.assertIn("Comparar algoritmos", self.texto(".rodape"))
            self.assertNotIn("Pular para o fim", self.texto(".rodape"))
            self.tecla("v")
            self.assertIsNone(self.texto(".execucao"))
            self.assertEqual(navegador.erros(), [])
        with no_ar() as servidor:
            navegador = self.abrir(
                servidor, "#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge")
            self.tecla("o")
            self.assertEqual(self.texto(".execucao"), "eventos da API · reproduzindo")
            self.assertTrue(navegador.avaliar(
                "document.querySelector('.execucao').matches('.execucao-reproduzindo')"))
            self.assertIn("Pausar", self.texto(".rodape"))
            self.tecla(" ")
            self.assertEqual(self.texto(".execucao"), "eventos da API · pausado")
            self.assertEqual(navegador.erros(), [])
