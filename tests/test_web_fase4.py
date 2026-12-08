# W7 da interface web: a Fase 4 pela API e no navegador. test_cNNN prova o critério NNN de
# .specs/features/interface-web/checks.md.

import unittest

from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import ApiEspia, TesteNoNavegador, pedir_json
from urna_logica.estruturas.avl import AVL
from urna_logica.interface.web.eventos import Coletor

CHAVES_DA_BFS_DE_S0 = (
    (0, 0, 0, 0, 4), (1, 0, 0, 0, 3), (0, 0, 0, 0, 2), (2, 1, 1, 0, 2), (1, 0, 0, 0, 1),
    (1, 1, 1, 0, 1), (0, 0, 0, 0, 0), (2, 1, 1, 0, 0), (0, 1, 1, 0, 0), (3, 1, 1, 0, 0))
# as respostas certas dos seis pares (design §8.3): a da chave e, nos dois primeiros, a de F
RESPOSTAS = (("diferente", 2), ("diferente", 2), ("diferente", None), ("mesma", None),
             ("mesma", None), ("diferente", None))
# até a recusa de LL na sequência 4, [10,30,20] (critérios 200 e 201)
ATE_O_RL = ("parte:b,inserir,inserir,inserir,ll,inserir,inserir,inserir,rr,"
            "inserir,inserir,inserir,lr,inserir,inserir,inserir")
ARVORE = """[...document.querySelectorAll('.f4-avl [data-chave]')].map((no) => ({
    chave: no.dataset.chave,
    h: no.querySelector('.f4-avl-h')?.textContent,
    fb: no.querySelector('.f4-avl-fb')?.textContent,
    desbalanceado: !!no.querySelector('.f4-avl-no-desbalanceado'),
    azul: !!no.querySelector('.f4-avl-no-comparado, .f4-avl-no-girando'),
}))"""


class Cofre:
    def __init__(self, porta):
        self.porta = porta

    def post(self, comando, dados):
        status, corpo = pedir_json(self.porta, "POST", f"/api/fase/4/{comando}", dados)
        assert status == 200, (status, corpo)
        return corpo

    def acao(self, tipo, **campos):
        return self.post("acao", {"acao": {"tipo": tipo, **campos}})

    def inserir(self):
        return self.acao("INSERIR_PROXIMA")

    def identificar(self, caso):
        return self.acao("IDENTIFICAR_ROTACAO", caso=caso)

    def sequencias(self, *casos):
        # cada sequência de três chaves termina numa rotação
        for caso in casos:
            for _ in range(3):
                self.inserir()
            ultima = self.identificar(caso)
        return ultima

    def pares(self, respostas=RESPOSTAS):
        for numero, (chave, destino) in enumerate(respostas):
            if numero:
                self.acao("PROXIMO_PAR")
            ultima = self.acao("RESPONDER_CHAVE", resposta=chave)
            if destino is not None:
                ultima = self.acao("RESPONDER_F", estado=destino)
        return ultima


class TestWebFase4(TesteNoNavegador):
    # C181: as duas rotações das chaves da BFS de S0, já em JSON
    def test_c181(self):
        coletor = Coletor()
        arvore = AVL(ao_evento=coletor)
        for chave in CHAVES_DA_BFS_DE_S0:
            arvore.inserir(chave)
        rotacoes = [(e["caso"], e["no"]) for e in coletor.eventos if e["t"] == "rotacao"]
        self.assertEqual(rotacoes, [("RR", [0, 0, 0, 0, 4]), ("LR", [2, 1, 1, 0, 2])])
        self.assertEqual(arvore.rotacoes_primitivas, 3)

    # C186: a Fase 4 começa na Parte A, no par 1 de 6, com as chaves ocultas
    def test_c186(self):
        with no_ar() as servidor:
            resposta = Cofre(servidor.server_port).post("iniciar", {})
        estado, par = resposta["estado"], resposta["estado"]["parte_a"]
        self.assertEqual(estado["parte"], "A")
        self.assertEqual((par["indice"], par["total"], par["cenario"]), (1, 6, "s1"))
        self.assertEqual([e["rotulo"] for e in par["estados"]],
                         ["(E,{SEQ},e2)", "(E,{AUT,SEQ},e2)"])
        self.assertEqual(par["rotas"], ["A-B-A-C-E", "A-B-D-C-E"])
        self.assertEqual((par["revelado"], par["chaves"], par["difere"], par["movimentos"]),
                         (False, None, None, None))
        self.assertEqual([saida["acao"] for saida in resposta["saidas"]],
                         [{"tipo": "RESPONDER_CHAVE", "resposta": "mesma"},
                          {"tipo": "RESPONDER_CHAVE", "resposta": "diferente"}])
        self.assertEqual([saida["ok"] for saida in resposta["saidas"]], [None, None])

    # C187: [10,30,20] desbalanceia o 10; LL é recusado com os fatores e RL gira
    def test_c187(self):
        with no_ar() as servidor:
            cofre = Cofre(servidor.server_port)
            cofre.post("iniciar", {})
            cofre.acao("ESCOLHER_PARTE", parte="B")
            cofre.sequencias("LL", "RR", "LR")
            cofre.inserir()
            cofre.inserir()
            terceira = cofre.inserir()
            errada = cofre.identificar("LL")
            certa = cofre.identificar("RL")
        eventos = {evento["t"]: evento for evento in terceira["eventos"]}
        self.assertEqual([e["t"] for e in terceira["eventos"]], ["inserir", "desbalanceado"])
        self.assertEqual((eventos["desbalanceado"]["no"], eventos["desbalanceado"]["fb"]),
                         (10, -2))
        self.assertTrue(eventos["desbalanceado"]["nos"])
        self.assertEqual(terceira["estado"]["parte_b"]["pendente"]["no"], 10)
        self.assertEqual((errada["resultado"], errada["motivo"]),
                         ("BLOQUEADO", "fb(10) = −2 e fb(30) = +1 → caso RL"))
        self.assertEqual(certa["resultado"], "ACEITO")
        self.assertEqual([e["t"] for e in certa["eventos"]], ["rotacao", "arvore"])
        self.assertEqual((certa["eventos"][0]["caso"], certa["eventos"][0]["no"]), ("RL", 10))
        self.assertEqual(certa["estado"]["parte_b"]["arvore"][0]["chave"], 20)

    # C189: o selo 4 sai na resposta que completa as duas partes, em qualquer ordem
    def test_c189(self):
        for ordem in ("A depois B", "B depois A"):
            with self.subTest(ordem=ordem), no_ar() as servidor:
                cofre = Cofre(servidor.server_port)
                cofre.post("iniciar", {})
                if ordem == "A depois B":
                    self.assertEqual(cofre.pares()["selos"], [])
                    cofre.acao("ESCOLHER_PARTE", parte="B")
                    ultima = cofre.sequencias("LL", "RR", "LR", "RL")
                else:
                    cofre.acao("ESCOLHER_PARTE", parte="B")
                    self.assertEqual(cofre.sequencias("LL", "RR", "LR", "RL")["selos"], [])
                    cofre.acao("ESCOLHER_PARTE", parte="A")
                    ultima = cofre.pares()
                self.assertEqual(ultima["resultado"], "OBJETIVO")
                self.assertIn({"t": "selo", "i": 4}, ultima["eventos"])
                self.assertIn(4, ultima["selos"])

    # C190: desfazer sem histórico
    def test_c190(self):
        with no_ar() as servidor:
            cofre = Cofre(servidor.server_port)
            cofre.post("iniciar", {})
            resposta = cofre.post("desfazer", {})
        self.assertEqual((resposta["ok"], resposta["resultado"], resposta["motivo"]),
                         (False, "BLOQUEADO", "nada a desfazer"))

    # C192: as abas mandam ESCOLHER_PARTE e cada parte guarda o próprio progresso
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c192(self):
        api = ApiEspia()
        escolher = lambda parte: ("/api/fase/4/acao",
                                  {"acao": {"tipo": "ESCOLHER_PARTE", "parte": parte}})
        with no_ar(api) as servidor:
            navegador = self.abrir(servidor, "#/fase/4?jogadas=diferente&movimento=0")
            self.clicar("[data-parte=B]")
            self.assertEqual(api.posts()[-1], escolher("B"))
            self.tecla("i")
            self.assertEqual(self.textos(".f4-seq-item:not(.f4-seq-falta)"), ["30"])
            self.clicar("[data-parte=A]")
            self.assertEqual(api.posts()[-1], escolher("A"))
            self.assertEqual(self.texto(".f4-pergunta"), "qual permite entrar em F?")
            self.clicar("[data-parte=B]")
            self.assertEqual(self.textos(".f4-seq-item:not(.f4-seq-falta)"), ["30"])
            self.assertEqual(navegador.erros(), [])

    # C194: depois da resposta, as chaves com o que difere aceso e os movimentos no mapa pequeno
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c194(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/4?jogadas=diferente&movimento=0")
            cartoes = navegador.avaliar("""[...document.querySelectorAll('.f4-cartao')].map(
                (cartao) => ({
                    chave: [...cartao.querySelectorAll('.f4-chave-grade .chave-estado')]
                        .map((n) => n.textContent).join(''),
                    acesos: [...cartao.querySelectorAll('.f4-letra-difere')]
                        .map((n) => n.textContent),
                    setas: [...cartao.querySelectorAll('.f4-mapa .f4-movimento')]
                        .map((n) => n.dataset.destino),
                }))""")
            self.assertEqual(navegador.erros(), [])
        self.assertEqual(cartoes, [
            {"chave": "(4,2,0,0,2)", "acesos": ["P", "L"], "setas": ["C"]},
            {"chave": "(4,3,3,0,2)", "acesos": ["P", "L"], "setas": ["C", "F"]}])

    # C195: resposta errada mostra o motivo e deixa tentar de novo
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c195(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/4?jogadas=mesma&movimento=0")
            self.assertEqual(self.texto(".f4-motivo .callout-texto"),
                             "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]")
            self.assertEqual(self.textos(".f4-acoes .botao"),
                             ["Mesma chave", "Chaves diferentes"])
            self.tecla("n")
            self.assertEqual(self.texto(".f4-resultado"), "ACEITO")
            self.assertEqual(navegador.erros(), [])

    # C197: o caso certo gira a árvore, com azul só durante a reprodução, até o `arvore`
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c197(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/4?jogadas=parte:b,inserir,inserir,inserir")
            self.assertEqual([no["chave"] for no in navegador.avaliar(ARVORE)
                              if no["desbalanceado"]], ["30"])
            navegador.tecla("1")
            navegador.esperar("document.querySelector('.f4-rodape .passo-contador')"
                              "?.textContent === 'passo 1 de 2'")
            self.assertTrue(any(no["azul"] for no in navegador.avaliar(ARVORE)))
            navegador.esperar("document.querySelector('[data-inserir]')", 20)
            self.parar()
            arvore = navegador.avaliar(ARVORE)
            self.assertEqual([no["chave"] for no in arvore], ["20", "10", "30"])
            self.assertFalse(any(no["azul"] or no["desbalanceado"] for no in arvore))
            self.assertEqual(self.texto(".execucao"), "eventos da API · resultado final")
            self.assertEqual(navegador.erros(), [])

    # C198: a Parte A no começo
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c198(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, "#/fase/4?movimento=0")
            self.assertEqual(self.texto("[data-parte=A][aria-selected=true]"), "Parte A")
            self.assertIn("par 1 de 6", self.texto(".f4-palco-topo"))
            self.assertEqual(self.textos(".f4-estado-rotulo .estado"),
                             ["(E,{SEQ},e2)", "(E,{AUT,SEQ},e2)"])
            self.assertEqual(self.textos(".f4-rota"), ["pela rota A → B → A → C → E",
                                                       "pela rota A → B → D → C → E"])
            self.assertEqual(self.texto(".f4-pergunta"), "mesma chave?")
            self.assertEqual(navegador.avaliar(
                "[...document.querySelectorAll('.f4-chave-grade')].map((g) => [...g"
                ".querySelectorAll('.chave-estado')].map((n) => n.textContent).join(''))"),
                ["(?,?,?,?,?)"] * 2)
            self.assertEqual(navegador.erros(), [])

    # C199: a resposta do par 1, com os movimentos [C] e [C, F]
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c199(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor,
                                   "#/fase/4?jogadas=diferente,qual:2&movimento=0")
            self.assertEqual(self.texto(".f4-resultado"), "ACEITO")
            self.assertEqual(self.textos(".f4-letra-difere"), ["P", "L", "P", "L"])
            movimentos = self.textos(".f4-movimento-item")
            self.assertIn("movimentos válidos: [C]", movimentos[0])
            self.assertIn("F: porta AUT@EF fechada (requer AUT)", movimentos[1])
            self.assertIn("movimentos válidos: [C, F]", movimentos[2])
            self.assertEqual(self.textos(".manchete"), ["Só o estado 2 entra em F."])
            self.assertEqual(navegador.erros(), [])

    # C200: a sequência 4 antes da rotação, depois de LL recusado
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c200(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, f"#/fase/4?jogadas={ATE_O_RL},ll&movimento=0")
            self.assertIn("sequência 4 de 5", self.texto(".f4-sequencia .sobretitulo"))
            self.assertEqual(self.textos(".f4-seq-item"), ["10", "30", "20"])
            arvore = {no["chave"]: no for no in navegador.avaliar(ARVORE)}
            self.assertEqual({c: (no["h"], no["fb"]) for c, no in arvore.items()},
                             {"10": ("h 3", "fb −2"), "30": ("h 2", "fb +1"),
                              "20": ("h 1", "fb 0")})
            self.assertEqual([c for c, no in arvore.items() if no["desbalanceado"]], ["10"])
            self.assertEqual(self.texto(".f4-motivo .callout-texto"),
                             "fb(10) = −2 e fb(30) = +1 → caso RL")
            self.assertEqual(self.texto(".f4-resultado"), "BLOQUEADO")
            self.assertIsNone(self.texto(".execucao"))
            self.assertEqual(navegador.erros(), [])

    # C201: passo=1 para entre o inserir e o desbalanceado; no fim voltam as ações da fase
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c201(self):
        with no_ar() as servidor:
            navegador = self.abrir(servidor, f"#/fase/4?jogadas={ATE_O_RL}&passo=1")
            self.assertEqual(self.texto(".f4-rodape .passo-contador"), "passo 1 de 2")
            self.assertEqual(self.texto("[data-papel=passo-principal]"), "Reproduzir")
            self.assertEqual(self.texto(".execucao"), "eventos da API · pausado")
            arvore = {no["chave"]: no for no in navegador.avaliar(ARVORE)}
            self.assertEqual(sorted(arvore), ["10", "20", "30"])
            self.assertFalse(any(no["desbalanceado"] for no in arvore.values()))
            self.assertEqual(sorted(c for c, no in arvore.items() if no["azul"]), ["10", "30"])
            self.assertIsNone(self.texto("[data-caso]"))
            self.tecla("End")
            self.assertIsNone(self.texto(".f4-rodape .passo-contador"))
            self.assertEqual(self.textos(".f4-acoes [data-caso]"), ["LL", "RR", "LR", "RL"])
            self.assertEqual([c for c, no in {n["chave"]: n for n in navegador.avaliar(ARVORE)}
                              .items() if no["desbalanceado"]], ["10"])
            self.tecla("1")  # LL recusado: uma resposta sem eventos tira o selo da tela
            self.assertEqual(self.texto(".f4-resultado"), "BLOQUEADO")
            self.assertIsNone(self.texto(".execucao"))
            self.assertEqual(navegador.erros(), [])


if __name__ == "__main__":
    unittest.main()
