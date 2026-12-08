"""T11: Instruções com os textos de recusa do domínio e Resultados ordenados por Merge Sort."""

import json
import os
import re
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from tests.apoio_cli import pasta_de_trabalho
from tests.apoio_codigo import texto_do_modulo, textos_proibidos
from tests.apoio_docs import NOTAS, RAIZ, secao_apresentacao
from tests.apoio_fase5 import progresso_com
from tests.test_menu_texto import ROTEIRO_DA_AUDITORIA, jogar_menu, normalizadas
from urna_logica.algoritmos.busca import alcancaveis
from urna_logica.algoritmos.ordenacao import merge_sort
from urna_logica.dominio import fase1, fase2, fase4, fase5, mapa
from urna_logica.dominio.instrucoes import instrucoes, sessao_de_exemplo
from urna_logica.dominio.mapa import carregar_cenario
from urna_logica.dominio.sessao import SessaoManual
from urna_logica.relatorios import relatorio_final

SELOS = {1: ("ordem de auditoria", "conservado"), 2: ("alvo", "fila e a pilha vazias"),
         3: ("F no mapa S2", "jogando à mão"), 4: ("Parte A", "LL"), 5: ("consistente",)}
# Textos que a tela de cada fase precisa mostrar (critério 448).
EXIGIDOS = {
    2: ("E1 não é a próxima da cadeia (esperada: E2)", "pilha temporária cheia (capacidade 3)",
        "topo E3 não é a esperada (E4)", "pilha vazia", "nada a desfazer"),
    3: ("sem conexão", "porta AUT@BF fechada (requer AUT)", "energia insuficiente",
        "nada a desfazer", "fase concluída", "JÁ EXPLORADO"),
    5: ("id VR-0107 repetido", "cadeia incompleta: faltam E1, E6",
        "lote → ordenação → custódia → rota → relatório"),
}
ENTRAR_NA_FASE = {1: ("1", "1"), 2: ("1", "2"), 3: ("1", "3", "s0"), 4: ("1", "4"),
                  5: ("1", "5")}
COLUNAS_DE_IAG = ("Ferramenta e data", "Objetivo do prompt", "Trecho/ideia aproveitada",
                  "Alterações feitas por você", "Como foi validado")


def bloco_das_instrucoes(numero):
    """O texto que `3 Instruções` escreve para a fase, tirado da saída do terminal."""
    saida = jogar_menu("3", str(numero), "voltar", progresso=progresso_com(1, 2, 3, 4))
    trecho = saida.split("ou voltar: ")[1]
    return trecho.rsplit("Fase (", 1)[0].strip()


def combina(modelo, motivo):
    """O motivo é o modelo com os campos `{...}` preenchidos?"""
    pedacos = [re.escape(pedaco) for pedaco in re.split(r"\{\w+\}", modelo)]
    return re.fullmatch(".+".join(pedacos), motivo) is not None


@contextmanager
def na_raiz():
    anterior = os.getcwd()
    os.chdir(RAIZ)
    try:
        yield
    finally:
        os.chdir(anterior)


class TestInstrucoesResultados(unittest.TestCase):
    # C448: título, objetivo, comandos, selo e regras vindos de instrucoes(n), dos catálogos
    def test_c448(self):
        for numero in range(1, 6):
            with self.subTest(fase=numero):
                ficha = instrucoes(numero)
                texto = bloco_das_instrucoes(numero)
                for trecho in (ficha["titulo"], ficha["objetivo"], ficha["selo"]):
                    self.assertIn(trecho, texto)
                for item in SELOS[numero]:
                    self.assertIn(item, ficha["selo"])
                for comando in ficha["comandos"]:
                    self.assertIn(comando["comando"], texto)
                    self.assertIn(comando["descricao"], texto)
                self.assertTrue(ficha["regras"])
                for regra in ficha["regras"]:
                    self.assertIn(regra["regra"], texto)
                    self.assertIn(regra["exemplo"], texto)
                for trecho in EXIGIDOS.get(numero, ()):
                    self.assertIn(trecho, texto)
        catalogos = ((1, fase1.MENSAGENS, "sem_algoritmo"), (2, fase2.MENSAGENS, "pilha_vazia"),
                     (3, mapa.MENSAGENS, "sem_conexao"), (4, fase4.MENSAGENS, "abra_b"),
                     (5, fase5.MENSAGENS, "sem_evidencias"))
        for numero, catalogo, chave in catalogos:
            with self.subTest(catalogo=chave):
                with mock.patch.dict(catalogo, {chave: "frase trocada no catálogo"}):
                    exemplos = [regra["exemplo"] for regra in instrucoes(numero)["regras"]]
                self.assertIn("frase trocada no catálogo", exemplos)

    # C449: toda recusa que o jogo emite casa com um modelo das regras da fase
    def test_c449(self):
        casos = ((2, [fase2.carregar_custodia()]),
                 (3, [carregar_cenario(nome) for nome in ("s0", "s1", "s2")]))
        for numero, fases in casos:
            modelos = [regra["modelo"] for regra in instrucoes(numero)["regras"]]
            motivos = []
            for fase in fases:
                estados, _ = alcancaveis(fase)
                if numero == 2:
                    self.assertEqual(len(estados), 32)
                for estado in estados:
                    for acao in fase.acoes_candidatas(estado):
                        ok, motivo = fase.validar(estado, acao)
                        if not ok:
                            motivos.append(motivo)
                partida = SessaoManual(fase)
                motivos.append(partida.desfazer().motivo)
            self.assertGreater(len(motivos), len(fases))
            for motivo in motivos:
                with self.subTest(fase=numero, motivo=motivo):
                    self.assertTrue(any(combina(modelo, motivo) for modelo in modelos))
        concluida = SessaoManual(carregar_cenario("s0"))
        for destino in "BDBF":
            concluida.jogar({"tipo": "MOVER", "destino": destino})
        modelos = [regra["modelo"] for regra in instrucoes(3)["regras"]]
        for _, ok, motivo in concluida.saidas():
            self.assertTrue(any(combina(modelo, motivo) for modelo in modelos), motivo)

    # C450: `ajuda` na fase mostra o mesmo texto de 3 Instruções
    def test_c450(self):
        for numero, caminho in ENTRAR_NA_FASE.items():
            with self.subTest(fase=numero):
                texto = bloco_das_instrucoes(numero)
                self.assertGreater(len(texto.splitlines()), 10)
                saida = jogar_menu(*caminho, "ajuda", progresso=progresso_com(1, 2, 3, 4))
                self.assertIn(texto, saida)

    # C451: o exemplo tem uma recusa das regras e roda numa partida temporária
    def test_c451(self):
        for numero in range(1, 6):
            with self.subTest(fase=numero):
                ficha = instrucoes(numero)
                self.assertIn("cenario", ficha["exemplo"])
                partida = sessao_de_exemplo(numero)
                recusas = [resposta.motivo for resposta in
                           (partida.jogar(acao) for acao in ficha["exemplo"]["acoes"])
                           if resposta.resultado == "BLOQUEADO"]
                exemplos = [regra["exemplo"] for regra in ficha["regras"]]
                self.assertTrue(any(motivo in exemplos for motivo in recusas), recusas)
        exemplo = instrucoes(3)["exemplo"]
        self.assertEqual(exemplo["cenario"], "s0")
        self.assertEqual([acao["destino"] for acao in exemplo["acoes"]], ["B", "F", "D", "B", "F"])
        partida = sessao_de_exemplo(3)
        respostas = [partida.jogar(acao) for acao in exemplo["acoes"]]
        self.assertEqual(respostas[1].motivo, "porta AUT@BF fechada (requer AUT)")
        self.assertEqual(respostas[-1].resultado, "OBJETIVO")
        primeira = instrucoes(5)["exemplo"]["acoes"][0]
        self.assertEqual(primeira, {"tipo": "SELECIONAR", "lote": "Verídia-Norte"})
        self.assertEqual(sessao_de_exemplo(5).jogar(primeira).motivo, "id VR-0107 repetido")

        progresso = progresso_com(1, 2, 3, 4)
        saida = jogar_menu("1", "3", "s0", "B", "ajuda", "estado", "voltar", "0", "3", "3",
                           "voltar", progresso=progresso)
        self.assertIn("recusado: porta AUT@BF fechada (requer AUT)", saida)
        self.assertIn("OBJETIVO", saida.split("Comandos da fase:")[1])
        depois = saida.split("FASE 3 · O MAPA DAS SEÇÕES")[-1]
        self.assertIn("Trilha: A → B", depois)
        self.assertIn("3 de 4", depois)
        self.assertEqual([entrada.acao for entrada in progresso.log.iterar()], ["MOVER B"])
        self.assertEqual(progresso.selos, [1, 2, 3, 4])
        progresso = progresso_com(1, 2, 3, 4)
        jogar_menu("1", "5", "ajuda", "voltar", "0", "3", "5", "voltar", progresso=progresso)
        self.assertEqual(progresso.log.tamanho(), 0)

    # C452: os cinco itens de Resultados
    def test_c452(self):
        saida = jogar_menu("4", "0")
        linhas = normalizadas(saida)
        inicio = linhas.index("1 Execuções")
        self.assertEqual(linhas[inicio:inicio + 5], [
            "1 Execuções", "2 Benchmarks", "3 Comparação BFS × DFS", "4 Relatório final",
            "5 Uso de IAG"])

    # C453: as execuções saem pelo Merge Sort por expandidos, estável
    def test_c453(self):
        def linhas_das_execucoes(saida):
            return re.findall(r"(S\d) (BFS|DFS) (\d+) expandidos .* execução (\d+)", saida)

        roteiro = ("2", "s1", "dfs", "exata", "n", "s1", "bfs", "exata", "n", "s0", "bfs",
                   "exata", "n", "voltar", "4", "1", "0")
        with mock.patch.object(relatorio_final, "merge_sort", wraps=merge_sort) as ordenou:
            saida = jogar_menu(*roteiro)
        self.assertTrue(ordenou.called)
        self.assertEqual(linhas_das_execucoes(saida), [
            ("S0", "BFS", "9", "3"), ("S1", "BFS", "10", "2"), ("S1", "DFS", "15", "1")])
        saida = jogar_menu("2", "s0", "bfs", "exata", "n", "s1", "dfs", "exata", "n", "s0",
                           "bfs", "exata", "n", "voltar", "4", "1", "0")
        self.assertEqual([(l[0], l[3]) for l in linhas_das_execucoes(saida)],
                         [("S0", "1"), ("S0", "3"), ("S1", "2")])
        self.assertIn("nenhuma execução neste processo: use 2 Resolver",
                      jogar_menu("4", "1", "0"))

    # C454: os benchmarks do arquivo, na ordem dele
    def test_c454(self):
        resultado = {"ambiente": {"cpu": "CPU Teste", "so": "SO Teste", "python": "3.99"},
                     "linhas": [
                         {"algoritmo": "quick", "n": 500, "entrada": "inversa", "repeticoes": 7,
                          "tempo_ms": 9.5, "comparacoes": 123, "movimentacoes": 456},
                         {"algoritmo": "bubble", "n": 20, "entrada": "aleatoria", "repeticoes": 3,
                          "tempo_ms": 0.25, "comparacoes": 77, "movimentacoes": 88}]}
        with pasta_de_trabalho():
            Path("docs/relatorio").mkdir(parents=True)
            Path("docs/relatorio/benchmark.json").write_text(json.dumps(resultado), "utf-8")
            saida = jogar_menu("4", "2", "0")
        for trecho in ("CPU Teste", "SO Teste", "3.99"):
            self.assertIn(trecho, saida)
        linhas = [linha for linha in saida.splitlines() if linha.startswith("| quick")
                  or linha.startswith("| bubble")]
        self.assertEqual(linhas, ["| quick | 500 | inversa | 7 | 9.500 | 123 | 456 |",
                                  "| bubble | 20 | aleatoria | 3 | 0.250 | 77 | 88 |"])

    # C455: sem o arquivo, Benchmarks diz o que rodar
    def test_c455(self):
        with pasta_de_trabalho():
            saida = jogar_menu("4", "2", "0")
            self.assertIn("benchmark ainda não rodado: use python3 -m urna_logica benchmark",
                          saida)
            self.assertNotIn("Traceback", saida)
            Path("docs/relatorio").mkdir(parents=True)
            Path("docs/relatorio/benchmark.json").write_text("{", "utf-8")
            self.assertIn("benchmark ilegível", jogar_menu("4", "2", "0"))

    # C456: a comparação BFS × DFS calculada na hora, nas 8 linhas do relatório
    def test_c456(self):
        saida = jogar_menu("4", "3", "0")
        linhas = re.findall(r"(?m)^\s+(S\d)\s+(BFS|DFS)\s+(exata|dominância)\s+(\d+)", saida)
        self.assertEqual(linhas, [
            ("S2", "BFS", "dominância", "16"), ("S2", "DFS", "dominância", "16"),
            ("S2", "BFS", "exata", "35"), ("S2", "DFS", "exata", "36"),
            ("S3", "BFS", "dominância", "241"), ("S3", "DFS", "dominância", "330"),
            ("S3", "DFS", "exata", "984"), ("S3", "BFS", "exata", "1145")])

    # C457: o relatório final só depois de concluir a Fase 5; depois, o último emitido
    def test_c457(self):
        aviso = "relatório de encerramento ainda não emitido: conclua a Fase 5"
        self.assertIn(aviso, jogar_menu("4", "4", "0"))
        auditoria = ("1", "5", *ROTEIRO_DA_AUDITORIA[4:], "voltar", "0", "4", "4", "0")
        saida = jogar_menu(*auditoria, progresso=progresso_com(1, 2, 3, 4))
        self.assertNotIn(aviso, saida)
        resultados = saida.split("5  Uso de IAG")[1]
        self.assertEqual(len(re.findall(r"(?m)^ +✓ ", resultados)), 7)
        for trecho in ("Veredito: consistente", "BFS exata em S3", "DFS exata em S3",
                       "altura da AVL 13", "Comparação BFS × DFS"):
            self.assertIn(trecho, resultados)

    # C458: o registro de uso de IAG aparece inteiro
    def test_c458(self):
        with na_raiz():
            saida = jogar_menu("4", "5", "0")
        conteudo = (RAIZ / "docs" / "uso_iag.md").read_text(encoding="utf-8")
        self.assertIn(conteudo.strip(), saida)
        for coluna in COLUNAS_DE_IAG:
            self.assertIn(coluna, saida)

    # C459: sem o arquivo, o aviso em vez de traceback
    def test_c459(self):
        with pasta_de_trabalho():
            saida = jogar_menu("4", "5", "0")
        self.assertIn("docs/uso_iag.md não encontrado", saida)
        self.assertNotIn("Traceback", saida)

    # C460: nada de ordenação pronta nos módulos da Fase 5, das instruções e do relatório
    def test_c460(self):
        for modulo in ("dominio/fase5.py", "dominio/instrucoes.py",
                       "relatorios/relatorio_final.py"):
            with self.subTest(modulo=modulo):
                self.assertEqual(textos_proibidos(texto_do_modulo(modulo),
                                                  ("sorted(", ".sort(")), [])

    # C461: a nota de T11 explica a trava, o arquivo e a ordenação dos Resultados
    def test_c461(self):
        secao = secao_apresentacao((NOTAS / "T11.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        texto = " ".join(secao.split())
        for assunto in ("trava da Fase 5 é decidida no domínio", "JSON",
                        "validado inteiro antes de trocar o estado",
                        "sem assinatura contra edição manual", "Resultados", "Merge Sort",
                        "estável", "O(n log n)"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, texto)


if __name__ == "__main__":
    unittest.main()
