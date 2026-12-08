"""T05 (S7): a AVL própria, os quatro casos de rotação, a busca, o `teto` e os eventos."""

import re
import textwrap
import unittest

from tests.apoio_docs import NOTAS, linhas_da_tarefa, secao_apresentacao
from urna_logica.estruturas.avl import AVL

ZERADAS = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
SEQUENCIA_05 = (10, 20, 30, 40, 50, 25)  # T-AVL-05
# A árvore de T-AVL-05 antes e depois da rotação dupla RL na chave 20.
DESENHO_ANTES = ("20 (h 4, fb −2)\n"
                 "    10 (h 1, fb 0)\n"
                 "    40 (h 3, fb +1)\n"
                 "        30 (h 2, fb +1)\n"
                 "            25 (h 1, fb 0)\n"
                 "            —\n"
                 "        50 (h 1, fb 0)")
DESENHO_DEPOIS = ("30 (h 3, fb 0)\n"
                  "    20 (h 2, fb 0)\n"
                  "        10 (h 1, fb 0)\n"
                  "        25 (h 1, fb 0)\n"
                  "    40 (h 2, fb −1)\n"
                  "        —\n"
                  "        50 (h 1, fb 0)")


def montar(*chaves, ao_evento=None):
    arvore = AVL(ao_evento=ao_evento)
    for chave in chaves:
        arvore.inserir(chave)
    return arvore


def forma(no):
    """A subárvore como no design: chave(esquerda,direita), com — na vaga vazia."""
    if no is None:
        return "—"
    if no.esq is None and no.dir is None:
        return str(no.chave)
    return f"{no.chave}({forma(no.esq)},{forma(no.dir)})"


def rotacoes_vistas(eventos):
    return [(e["caso"], e["no"]) for e in eventos if e["t"] == "rotacao"]


def retrato_do_desbalanceado(eventos, no):
    return next(e["nos"] for e in eventos if e["t"] == "desbalanceado" and e["no"] == no)


def alturas_e_fatores(nos):
    return {registro["chave"]: (registro["h"], registro["fb"]) for registro in nos}


class TestAvl(unittest.TestCase):
    def _um_caso(self, chaves, caso, no, primitivas):
        # As quatro sequências de três chaves terminam iguais: raiz 20, filhos 10 e 30.
        eventos = []
        arvore = montar(*chaves, ao_evento=eventos.append)
        self.assertEqual(rotacoes_vistas(eventos), [(caso, no)])
        self.assertEqual(arvore.raiz.chave, 20)
        self.assertEqual(forma(arvore.raiz), "20(10,30)")
        self.assertEqual(arvore.em_ordem(), [10, 20, 30])
        self.assertEqual(arvore.altura(), 2)
        self.assertEqual(arvore.rotacoes, dict(ZERADAS, **{caso: 1}))
        self.assertEqual(arvore.rotacoes_primitivas, primitivas)

    def _com_valores(self):
        arvore = AVL()
        for chave in SEQUENCIA_05:
            arvore.inserir(chave, f"valor de {chave}")
        return arvore

    # C121: a árvore nova está vazia e já tem os quatro contadores zerados
    def test_c121(self):
        arvore = AVL()
        self.assertEqual(arvore.altura(), 0)
        self.assertEqual(arvore.tamanho(), 0)
        self.assertEqual(arvore.em_ordem(), [])
        self.assertIsNone(arvore.teto(1))
        self.assertEqual(arvore.desenhar(), "")
        self.assertEqual(arvore.rotacoes, ZERADAS)
        self.assertEqual(arvore.rotacoes_primitivas, 0)

    # C122: 30, 20, 10 é o caso LL na chave 30 (uma rotação simples à direita)
    def test_c122(self):
        self._um_caso((30, 20, 10), "LL", 30, 1)

    # C123: 10, 20, 30 é o caso RR na chave 10 (uma rotação simples à esquerda)
    def test_c123(self):
        self._um_caso((10, 20, 30), "RR", 10, 1)

    # C124: 30, 10, 20 é a rotação dupla LR na chave 30
    def test_c124(self):
        self._um_caso((30, 10, 20), "LR", 30, 2)

    # C125: 10, 30, 20 é a rotação dupla RL na chave 10
    def test_c125(self):
        self._um_caso((10, 30, 20), "RL", 10, 2)

    # C126: T-AVL-05 gira três vezes, na ordem, e termina na forma conhecida
    def test_c126(self):
        eventos = []
        arvore = montar(*SEQUENCIA_05, ao_evento=eventos.append)
        self.assertEqual(rotacoes_vistas(eventos), [("RR", 10), ("RR", 30), ("RL", 20)])
        self.assertEqual(forma(arvore.raiz), "30(20(10,25),40(—,50))")
        self.assertEqual((arvore.altura(), arvore.tamanho()), (3, 6))
        self.assertEqual(arvore.rotacoes, dict(ZERADAS, RR=2, RL=1))
        self.assertEqual(arvore.rotacoes_primitivas, 4)

    # C127: o desenho traz um nó por linha, com h e fb, e — na vaga que tem irmão
    def test_c127(self):
        self.assertEqual(montar(*SEQUENCIA_05).desenhar(), DESENHO_DEPOIS)

    # C128: o retrato do desbalanceado desenha a árvore de antes da rotação
    def test_c128(self):
        eventos = []
        arvore = montar(*SEQUENCIA_05, ao_evento=eventos.append)
        self.assertEqual(arvore.desenhar(retrato_do_desbalanceado(eventos, 20)), DESENHO_ANTES)

    # C129: a busca que acha devolve o valor e conta os nós comparados (30, 20, 25)
    def test_c129(self):
        self.assertEqual(self._com_valores().buscar(25), ("valor de 25", 3))

    # C130: a busca que não acha devolve None depois de comparar 30 e 40
    def test_c130(self):
        self.assertEqual(self._com_valores().buscar(35), (None, 2))

    # C131: teto é a menor chave maior ou igual à pedida
    def test_c131(self):
        arvore = self._com_valores()
        for chave, esperado in ((35, 40), (25, 25), (5, 10), (51, None)):
            with self.subTest(chave=chave):
                self.assertEqual(arvore.teto(chave), esperado)

    # C132: a chave repetida é recusada sem mudar valor, forma nem contadores
    def test_c132(self):
        arvore = self._com_valores()
        antes = forma(arvore.raiz)
        self.assertIs(arvore.inserir(25, "outro valor"), False)
        self.assertEqual((arvore.tamanho(), arvore.altura()), (6, 3))
        self.assertEqual(arvore.rotacoes, dict(ZERADAS, RR=2, RL=1))
        self.assertEqual(arvore.rotacoes_primitivas, 4)
        self.assertEqual(arvore.buscar(25), ("valor de 25", 3))
        self.assertEqual(forma(arvore.raiz), antes)

    # C133: chave guardada com valor None continua presente
    def test_c133(self):
        arvore = AVL()
        self.assertIs(arvore.inserir(7, None), True)
        self.assertIs(arvore.contem(7), True)
        self.assertIs(arvore.contem(8), False)
        self.assertEqual(arvore.buscar(7), (None, 1))

    # C134: a mesma posição com pistas diferentes são duas chaves
    def test_c134(self):
        arvore = AVL()
        self.assertIs(arvore.inserir((3, 1, 0, 0, 4)), True)
        self.assertIs(arvore.inserir((3, 0, 0, 0, 4)), True)
        self.assertEqual(arvore.tamanho(), 2)

    # C135: a tupla repetida é recusada
    def test_c135(self):
        arvore = montar((3, 1, 0, 0, 4), (3, 0, 0, 0, 4))
        self.assertIs(arvore.inserir((3, 1, 0, 0, 4)), False)
        self.assertEqual(arvore.tamanho(), 2)

    # C136: o teto de uma tupla é a mesma configuração com mais energia
    def test_c136(self):
        arvore = montar((3, 1, 0, 0, 4), (3, 0, 0, 0, 4), (3, 1, 0, 0, 6))
        self.assertEqual(arvore.teto((3, 1, 0, 0, 5)), (3, 1, 0, 0, 6))

    # C137: o observador recebe inserir, desbalanceado, rotacao e arvore, nesta ordem
    def test_c137(self):
        eventos = []
        montar(10, 20, 30, ao_evento=eventos.append)
        self.assertTrue(all(isinstance(evento, dict) for evento in eventos))
        self.assertEqual([evento["t"] for evento in eventos],
                         ["inserir", "arvore", "inserir", "arvore", "inserir", "desbalanceado",
                          "rotacao", "arvore"])
        self.assertEqual((eventos[0]["chave"], eventos[0]["caminho"]), (10, []))

    # C138: cada rotação vem logo depois do desbalanceado do mesmo nó; o caminho é o percorrido
    def test_c138(self):
        eventos = []
        montar(*SEQUENCIA_05, ao_evento=eventos.append)
        giros = [i for i, evento in enumerate(eventos) if evento["t"] == "rotacao"]
        self.assertEqual([eventos[i] for i in giros],
                         [{"t": "rotacao", "caso": "RR", "no": 10},
                          {"t": "rotacao", "caso": "RR", "no": 30},
                          {"t": "rotacao", "caso": "RL", "no": 20}])
        for i in giros:
            with self.subTest(no=eventos[i]["no"]):
                antes = eventos[i - 1]
                self.assertEqual((antes["t"], antes["no"], antes["fb"]),
                                 ("desbalanceado", eventos[i]["no"], -2))
        do_25 = [e["caminho"] for e in eventos if e["t"] == "inserir" and e["chave"] == 25]
        self.assertEqual(do_25, [[20, 40, 30]])

    # C139: a chave repetida emite só inserir e repetida
    def test_c139(self):
        eventos = []
        arvore = montar(10, 20, 30, ao_evento=eventos.append)
        del eventos[:]
        arvore.inserir(20)
        self.assertEqual(eventos, [{"t": "inserir", "chave": 20, "caminho": [20]},
                                   {"t": "repetida", "chave": 20}])

    # C140: o retrato é a pré-ordem com h, fb e os filhos pela chave
    def test_c140(self):
        esperado = [{"chave": 20, "h": 2, "fb": 0, "esq": 10, "dir": 30},
                    {"chave": 10, "h": 1, "fb": 0, "esq": None, "dir": None},
                    {"chave": 30, "h": 1, "fb": 0, "esq": None, "dir": None}]
        eventos = []
        arvore = montar(10, 20, 30, ao_evento=eventos.append)
        self.assertEqual(arvore.retrato(), esperado)
        self.assertEqual([e["nos"] for e in eventos if e["t"] == "arvore"][-1], esperado)

    # C141: no LR, fb(30) = +2 e fb(10) = −1 antes da rotação
    def test_c141(self):
        eventos = []
        montar(30, 10, 20, ao_evento=eventos.append)
        nos = alturas_e_fatores(retrato_do_desbalanceado(eventos, 30))
        self.assertEqual((nos[30][1], nos[10][1]), (2, -1))

    # C142: no RL, fb(10) = −2 e fb(30) = +1 antes da rotação
    def test_c142(self):
        eventos = []
        montar(10, 30, 20, ao_evento=eventos.append)
        nos = alturas_e_fatores(retrato_do_desbalanceado(eventos, 10))
        self.assertEqual((nos[10][1], nos[30][1]), (-2, 1))

    # C143: h e fb do retrato são os da forma naquele instante, mesmo acima do nó desbalanceado
    def test_c143(self):
        eventos = []
        arvore = montar(10, 20, 30, 40, ao_evento=eventos.append)
        del eventos[:]
        arvore.inserir(50)
        self.assertEqual(alturas_e_fatores(retrato_do_desbalanceado(eventos, 30)),
                         {20: (4, -2), 10: (1, 0), 30: (3, -2), 40: (2, -1), 50: (1, 0)})

    # C144: ter observador não muda nenhum resultado
    def test_c144(self):
        for chaves in ((30, 10, 20), SEQUENCIA_05):
            with self.subTest(chaves=chaves):
                sem = montar(*chaves)
                com = montar(*chaves, ao_evento=lambda evento: None)
                self.assertEqual(
                    (sem.rotacoes, sem.rotacoes_primitivas, sem.altura(), sem.tamanho(),
                     sem.em_ordem()),
                    (com.rotacoes, com.rotacoes_primitivas, com.altura(), com.tamanho(),
                     com.em_ordem()))

    # C145: os eventos batem com os contadores e todo retrato final está balanceado
    def test_c145(self):
        eventos = []
        arvore = montar(*SEQUENCIA_05, ao_evento=eventos.append)
        casos = [caso for caso, _ in rotacoes_vistas(eventos)]
        self.assertEqual({caso: casos.count(caso) for caso in ZERADAS}, arvore.rotacoes)
        por_caso = arvore.rotacoes
        self.assertEqual(arvore.rotacoes_primitivas,
                         por_caso["LL"] + por_caso["RR"] + 2 * (por_caso["LR"] + por_caso["RL"]))
        self.assertEqual(arvore.rotacoes_primitivas, 4)
        retratos = [evento["nos"] for evento in eventos if evento["t"] == "arvore"]
        self.assertEqual([len(nos) for nos in retratos], [1, 2, 3, 4, 5, 6])
        for nos in retratos:
            alturas = {registro["chave"]: registro["h"] for registro in nos}
            for registro in nos:
                with self.subTest(tamanho=len(nos), no=registro["chave"]):
                    filhos = [0 if registro[lado] is None else alturas[registro[lado]]
                              for lado in ("esq", "dir")]
                    self.assertLessEqual(abs(registro["fb"]), 1)
                    self.assertEqual(registro["h"], 1 + max(filhos))

    # C146: a nota de T05 explica as convenções, a RL do exemplo e a busca; há linha no registro
    def test_c146(self):
        secao = secao_apresentacao((NOTAS / "T05.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("nulo 0", "folha 1", "fb = altura(esq) − altura(dir)",
                        "caminho da inserção", "2 primitivas", "urna_logica/estruturas/avl.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        blocos = [textwrap.dedent(bloco).rstrip("\n") for bloco in
                  re.findall(r"(?ms)^[ \t]*```[a-z]*\n(.*?)^[ \t]*```", secao)]
        for nome, desenho in (("antes", DESENHO_ANTES), ("depois", DESENHO_DEPOIS)):
            with self.subTest(desenho=nome):
                self.assertIn(desenho, blocos)
        for padrao in (r"buscar\(25\)[^\n]*\b3 passos", r"buscar\(35\)[^\n]*\b2 passos"):
            with self.subTest(padrao=padrao):
                self.assertRegex(secao, padrao)
        linhas = [linha for linha in linhas_da_tarefa("T05") if linha[2].startswith("T05 (S7):")]
        self.assertTrue(linhas, "docs/uso_iag.md sem a linha de T05 (S7)")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(linha[0].isdigit(), linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
