# W6 da interface web: o S2 jogável, a dominância no Resolver e o Selo 3. test_cNNN prova o critério
# NNN de .specs/features/interface-web/checks.md.

import unittest

from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json

PORTAS_DE_S2 = {"PAINEL@BD", "SEQ@CG", "SEQ@DG", "SEQ@EG", "AUT@DF", "AUT@FH"}
RESUMO_DO_MAPA = """(() => ({
    vertices: document.querySelectorAll('.f3-vertice').length,
    arestas: document.querySelectorAll('.f3-mapa .mapa-aresta').length,
    portas: Object.fromEntries([...document.querySelectorAll('.f3-mapa .porta')]
        .map((p) => [p.dataset.porta, p.dataset.aberta])),
    ficha: document.querySelector('.f3-ficha-letra').textContent,
    pistas: [...document.querySelectorAll('.f3-marcas .f3-ficha-pista text')]
        .map((t) => t.textContent),
    energia: document.querySelector('.f3-energia .placar-menor').textContent.replace(/\\s+/g, ' '),
    trilha: document.querySelector('.f3-trilha-texto').textContent,
    selos: [...document.querySelectorAll('.selos .selo-ganho')].map((s) => s.dataset.selo),
}))()"""


def mover(porta, destino):
    return pedir_json(porta, "POST", "/api/fase/3/acao",
                      {"acao": {"tipo": "MOVER", "destino": destino}})[1]


def iniciar(porta, cenario="s2"):
    return pedir_json(porta, "POST", "/api/fase/3/iniciar", {"cenario": cenario})[1]


def jogar_ate_o_destino(porta):
    iniciar(porta)
    return [mover(porta, destino) for destino in ("C", "E", "G", "D", "F")][-1]


class TestWebS2(TesteNoNavegador):
    # C168: voltar a uma configuração já ocupada com mais energia avisa JÁ EXPLORADO
    def test_c168(self):
        with no_ar() as servidor:
            iniciar(servidor.server_port)
            mover(servidor.server_port, "B")
            volta = mover(servidor.server_port, "A")
        self.assertEqual((volta["resultado"], volta["aviso"], volta["estado"]["energia"]),
                         ("ACEITO", "JÁ EXPLORADO", 6))

    # C170: chegar a F dá o Selo 3; resolver S2 pela busca não muda os selos
    def test_c170(self):
        with no_ar() as servidor:
            porta = servidor.server_port
            status, busca = pedir_json(porta, "POST", "/api/resolver",
                                       {"cenario": "s2", "algoritmo": "bfs"})
            self.assertEqual((status, busca["sucesso"]), (200, True))
            self.assertEqual(pedir_json(porta, "GET", "/api/estado")[1]["selos"], [])
            ultima = jogar_ate_o_destino(porta)
        self.assertEqual(ultima["resultado"], "OBJETIVO")
        self.assertIn({"t": "selo", "i": 3}, ultima["eventos"])
        self.assertIn(3, ultima["selos"])

    # C171: reiniciar a Fase 3 não tira o selo ganho
    def test_c171(self):
        with no_ar() as servidor:
            porta = servidor.server_port
            jogar_ate_o_destino(porta)
            reiniciada = pedir_json(porta, "POST", "/api/fase/3/reiniciar", {})[1]
            estado = pedir_json(porta, "GET", "/api/estado")[1]
        self.assertEqual(reiniciada["selos"], [3])
        self.assertEqual(estado["selos"], [3])

    # C174: S2 na escolha do cenário e a aba dominância vão para a API e são reproduzidos
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c174(self):
        api = ApiEspia()
        pedido = {"cenario": "s2", "algoritmo": "bfs", "politica": "exata", "eventos": True}
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/resolver?movimento=0")
            navegador.avaliar("document.querySelector('[data-cenario=s2]').click()")
            navegador.esperar("document.querySelector('.passo-contador')")
            self.assertEqual(api.posts(), [("/api/resolver", pedido)])
            self.assertIn("A BFS achou A-C-E-G-D-F", self.texto(".manchete"))
            self.assertIn("já estavam na AVL", self.texto(".resolver-duplicados"))
            navegador.avaliar("document.querySelector('[data-politica=dominancia]').click()")
            navegador.esperar("document.querySelector('.resolver-duplicados')?.textContent"
                              ".includes('dominados')")
            self.assertEqual(api.posts()[-1],
                             ("/api/resolver", {**pedido, "politica": "dominancia"}))
            self.assertEqual(self.texto(".manchete"),
                             "A BFS achou A-C-E-G-D-F visitando 17 estados")
            self.assertIn("dominados por um estado da AVL", self.texto(".resolver-duplicados"))
            self.assertNotIn("já estavam na AVL", self.texto(".resolver-duplicados"))
            self.assertEqual(navegador.erros(), [])

    # C178: S2 no início
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c178(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/3?cenario=s2&movimento=0")
            mapa = navegador.avaliar(RESUMO_DO_MAPA)
            saidas = self.textos(".f3-saida kbd")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual((mapa["vertices"], mapa["arestas"]), (8, 10))
        self.assertEqual(mapa["portas"], {porta: "nao" for porta in PORTAS_DE_S2})
        self.assertEqual((mapa["ficha"], mapa["energia"]), ("A", "8de 8"))
        self.assertEqual(saidas, ["B", "C", "H"])

    # C179: voltar a A mostra o aviso JÁ EXPLORADO
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c179(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/3?cenario=s2&jogadas=B,A&movimento=0")
            mapa = navegador.avaliar(RESUMO_DO_MAPA)
            resultado = self.texto(".f3-resultado")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual((mapa["ficha"], mapa["trilha"], mapa["energia"]),
                         ("A", "A → B → A", "6de 8"))
        self.assertEqual(resultado, "ACEITO·JÁ EXPLORADO")

    # C180: S2 resolvido, com as duas pistas, o resultado OBJETIVO e o ponto 3 cheio
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c180(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor,
                                   "#/fase/3?cenario=s2&jogadas=C,E,G,D,F&movimento=0")
            mapa = navegador.avaliar(RESUMO_DO_MAPA)
            resultado = self.texto(".f3-resultado")
            manchete = self.texto(".manchete")
            anuncio = self.texto(".f3-selo-anuncio")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual((mapa["ficha"], sorted(mapa["pistas"]), mapa["energia"]),
                         ("F", ["AUT", "SEQ"], "3de 8"))
        self.assertEqual(mapa["trilha"], "A → C → E → G → D → F")
        self.assertEqual((resultado, mapa["selos"]), ("OBJETIVO", ["3"]))
        self.assertEqual(manchete, "Rota concluída: A → C → E → G → D → F")
        self.assertEqual(anuncio, "Selo 3 recuperado: Rota")


if __name__ == "__main__":
    unittest.main()
