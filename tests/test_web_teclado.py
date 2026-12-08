# T18 da interface web: jogabilidade. test_c263 prova o critério 263 de
# .specs/features/interface-web/checks.md.

import re
import unittest
from pathlib import Path

from tests.test_web_fase5 import com_selos
from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import TesteNoNavegador
from urna_logica.dominio import fase1, fase2, fase4, fase5, mapa

RAIZ = Path(__file__).resolve().parents[1]
RELATO = RAIZ / "docs" / "jogabilidade" / "T18.md"
TEXTOS = RAIZ / "urna_logica" / "interface" / "web" / "static" / "js" / "textos.js"
CATALOGOS = {"fase1": fase1.MENSAGENS, "fase2": fase2.MENSAGENS, "mapa": mapa.MENSAGENS,
             "fase4": fase4.MENSAGENS, "fase5": fase5.MENSAGENS}
CABECALHO = ["Tempo", "Onde travou", "Textos ajustados"]
PARTE_A = ("diferente,qual:2,proximo,diferente,qual:2,proximo,diferente,proximo,mesma,proximo,"
           "mesma,proximo,diferente")
ATE_A_ROTA = ("lote:Ver%C3%ADdia-Centro,ordenar:merge:zona.secao.timestamp,guardar,aceitar,"
              "arquivar,aceitar,arquivar,retirar,aceitar")


def tabelas_por_fase(texto):
    """{número da fase: linhas da tabela da seção dela, já separadas em células}."""
    tabelas = {}
    for secao in re.split(r"^## ", texto, flags=re.MULTILINE):
        fase = re.match(r"Fase ([1-5]):", secao)
        if fase:
            tabelas[int(fase[1])] = [[c.strip() for c in linha.strip().strip("|").split("|")]
                                     for linha in secao.splitlines() if linha.startswith("|")]
    return tabelas


class TestWebTeclado(TesteNoNavegador):
    def conferir_o_relato(self):
        tabelas = tabelas_por_fase(RELATO.read_text(encoding="utf-8"))
        self.assertEqual(sorted(tabelas), [1, 2, 3, 4, 5])
        textos_js = TEXTOS.read_text(encoding="utf-8")
        ajustes = 0
        for numero, linhas in tabelas.items():
            with self.subTest(fase=numero):
                cabecalho, _, *corpo = linhas
                self.assertEqual(cabecalho, CABECALHO)
                self.assertTrue(corpo)
                self.assertRegex(corpo[0][0], r"\d+ (s|min)")
                for _, travou, textos in corpo:
                    self.assertTrue(travou and textos)
                    # cada texto ajustado está mesmo num dos dois catálogos que o critério nomeia
                    for nome in re.findall(r"`textos\.js:(\w+)`", textos):
                        self.assertRegex(textos_js, rf"export (const|function) {nome}\b")
                        ajustes += 1
                    for fase, chave in re.findall(r"`MENSAGENS:(\w+)\.(\w+)`", textos):
                        self.assertIn(chave, CATALOGOS[fase])
                        ajustes += 1
        self.assertGreater(ajustes, 0)

    # C263: o relato de quem jogou sem conhecer o jogo e, no navegador, o que ele fez ajustar
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c263(self):
        self.conferir_o_relato()
        with no_ar(com_selos(1, 2, 3, 4)) as servidor:
            with self.subTest("Fase 1: o Enter confirma o critério montado com o mouse"):
                navegador = self.abrir(servidor, "#/fase/1?movimento=0")
                self.clicar("[data-criterio=montar]")
                for campo in ("zona", "secao", "timestamp"):
                    self.clicar(f"[data-campo={campo}]")
                self.tecla("Enter")
                self.assertEqual(self.textos(".f1-escolha [role=tab][aria-selected=true]"),
                                 ["montar… zona, seção, horário"])
            with self.subTest("Fase 1: pelo teclado o Enter continua marcando o campo em foco"):
                self.abrir(servidor, "#/fase/1?movimento=0")
                self.clicar("[data-criterio=montar]")
                self.tecla("Enter")
                self.assertEqual(self.texto(".f1-escolhidos"), "zona")
            with self.subTest("Fase 3: a escolha do mapa diz qual vale o selo"):
                self.abrir(servidor, "#/fase/3?movimento=0")
                self.assertIn("O Selo 3 vem do S2", self.texto(".f3-lede"))
            with self.subTest("Fase 4: a Parte B tem tecla e botão"):
                self.abrir(servidor, f"#/fase/4?jogadas={PARTE_A}&movimento=0")
                self.assertEqual(self.textos(".f4-aba kbd"), ["A", "B"])
                self.assertIn("Ir para a Parte B", self.textos(".f4-acoes .botao"))
                self.tecla("b")
                self.assertEqual(self.textos("[data-parte][aria-selected=true]"), ["Parte B"])
                self.tecla("a")
                self.assertEqual(self.textos("[data-parte][aria-selected=true]"), ["Parte A"])
            with self.subTest("Fase 5: a rota diz onde estão as pistas"):
                self.abrir(servidor, f"#/fase/5?jogadas={ATE_A_ROTA}&movimento=0")
                self.assertIn("pista AUT em D, pista SEQ em E e mecanismo PAINEL em H",
                              self.texto(".f5-momento .corpo-apoio"))
            with self.subTest("Fase 5: o atalho do Cofre é um botão com a tecla"):
                navegador = self.abrir(
                    servidor, f"#/fase/5?jogadas={ATE_A_ROTA},C,E,C,J,I,J,K,L,G,D,F&movimento=0")
                self.assertEqual((self.texto(".f5-cofre .botao"), self.texto(".f5-cofre kbd")),
                                 ("Abrir o Cofre", "C"))
                self.tecla("c")
                self.assertEqual(navegador.avaliar("location.hash"), "#/cofre")
            with self.subTest("Jogar: digitar o nome troca o sugerido"):
                self.abrir(servidor, "#/jogar?movimento=0")
                self.tecla("l")
                for letra in "aula":
                    self.tecla(letra)
                self.assertEqual(navegador.avaliar("document.querySelector('input').value"), "aula")
            self.assertEqual(navegador.erros(), [])


if __name__ == "__main__":
    unittest.main()
