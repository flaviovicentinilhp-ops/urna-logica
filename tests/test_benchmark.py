"""T06 (S15): as medições de ordenação e o comando benchmark."""

import io
import json
import os
import platform
import re
import tempfile
import unittest
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_codigo import PROIBIDOS_NA_ORDENACAO, texto_do_modulo, textos_proibidos
from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao
from urna_logica.algoritmos.embaralhamento import embaralhar
from urna_logica.algoritmos.ordenacao import Contadores
from urna_logica.dominio.registro import CHAVE_TOTAL, gerar_registros
from urna_logica.interface import cli
from urna_logica.relatorios import benchmark

ALGORITMOS = ("bubble", "merge", "quick")
ENTRADAS = ("aleatoria", "ordenada", "inversa", "poucos_valores")
CHAVES_DA_LINHA = {"algoritmo", "n", "entrada", "repeticoes", "tempo_ms", "comparacoes",
                   "movimentacoes"}


@contextmanager
def pasta_de_trabalho():
    """Entra numa pasta temporária vazia e devolve o caminho dela."""
    anterior = os.getcwd()
    with tempfile.TemporaryDirectory() as pasta:
        os.chdir(pasta)
        try:
            yield Path(pasta)
        finally:
            os.chdir(anterior)


def comando(*argumentos):
    """Roda `benchmark` no próprio processo e devolve (código, stdout, stderr)."""
    saida, erros = io.StringIO(), io.StringIO()
    with redirect_stdout(saida), redirect_stderr(erros):
        codigo = cli.principal(["benchmark", *argumentos])
    return codigo, saida.getvalue(), erros.getvalue()


def sem_ordenar(chamadas):
    """Troca a ordenação medida por um registro das chamadas, para o teste ser rápido."""
    def falsa(v, criterio, algoritmo, contadores=None, ao_evento=None):
        chamadas.append((algoritmo, len(v), criterio))
    return mock.patch.object(benchmark, "ordenar", falsa)


def retrato_da_pasta(pasta):
    if not pasta.exists():
        return None
    return {p.name: p.read_bytes() for p in pasta.iterdir() if p.is_file()}


class TestBenchmark(unittest.TestCase):
    # C237: por padrão mede 3 algoritmos x 4 tamanhos x 4 entradas, imprime e grava 48 linhas
    def test_c237(self):
        chamadas = []
        with pasta_de_trabalho() as pasta, sem_ordenar(chamadas):
            codigo, saida, erros = comando()
            gravado = json.loads(
                (pasta / "docs" / "relatorio" / "benchmark.json").read_text(encoding="utf-8"))
        self.assertEqual((codigo, erros), (0, ""))
        combinacoes = [(l["algoritmo"], l["n"], l["entrada"]) for l in gravado["linhas"]]
        esperadas = [(a, n, e) for a in ALGORITMOS for n in (100, 1000, 2000, 5000)
                     for e in ENTRADAS]
        self.assertEqual(len(combinacoes), 48)
        self.assertEqual(sorted(combinacoes), sorted(esperadas))
        self.assertEqual({(a, n) for a, n, _ in chamadas},
                         {(a, n) for a, n, _ in esperadas})
        self.assertIn(f"Python {platform.python_version()}", saida)
        self.assertIn("CPU ", saida)
        self.assertIn("SO ", saida)
        self.assertRegex(saida, r"(?m)^\| algoritmo \| n \| entrada \| repetições \|")
        self.assertRegex(saida, r"(?m)^\|(-+:?\|){7}$")
        tabela = re.findall(r"(?m)^\| (bubble|merge|quick) \| (\d+) \| (\w+) \|", saida)
        self.assertEqual([(a, int(n), e) for a, n, e in tabela], combinacoes)

    # C238: as quatro entradas, com a semente 3 e as chaves de cada uma
    def test_c238(self):
        montadas = {nome: (vetor, criterio) for nome, vetor, criterio in benchmark.entradas(60)}
        self.assertEqual(list(montadas), list(ENTRADAS))
        aleatoria = embaralhar(gerar_registros(60, 3), 3)
        ordenada = sorted(aleatoria, key=lambda r: tuple(getattr(r, c) for c in CHAVE_TOTAL))
        esperado = {"aleatoria": (aleatoria, CHAVE_TOTAL), "ordenada": (ordenada, CHAVE_TOTAL),
                    "inversa": (ordenada[::-1], CHAVE_TOTAL),
                    "poucos_valores": (aleatoria, ("zona",))}
        for nome, valor in esperado.items():
            with self.subTest(entrada=nome):
                self.assertEqual(montadas[nome], valor)
        grandes = {nome: (vetor, criterio)
                   for nome, vetor, criterio in benchmark.entradas(5000)}
        vetor, criterio = grandes["poucos_valores"]
        for algoritmo, contagem in (("quick", (10057, 15171)), ("merge", (48469, 123616))):
            with self.subTest(algoritmo=algoritmo):
                _, contadores = benchmark.medir(vetor, criterio, algoritmo, 1)
                self.assertEqual((contadores.comparacoes, contadores.movimentacoes), contagem)
                self.assertEqual(vetor, grandes["aleatoria"][0])  # cada execução usa uma cópia

    # C239: mediana de r execuções, cronometrando só a ordenação
    def test_c239(self):
        entrada = gerar_registros(8, 1)
        for duracoes, mediana in (((3, 1, 6), 3), ((2, 4, 6, 8), 5), ((7,), 7)):
            relogio = [valor for ms in duracoes for valor in (0.0, ms / 1000)]
            with self.subTest(duracoes=duracoes), mock.patch("time.perf_counter",
                                                             side_effect=relogio):
                tempo, _ = benchmark.medir(entrada, CHAVE_TOTAL, "merge", len(duracoes))
                self.assertAlmostEqual(tempo, mediana)
        diario = []

        class Espiada(list):
            def __iter__(self):
                diario.append("copiar")
                return super().__iter__()

        def anotar(nome, funcao=None):
            def espia(*argumentos, **opcoes):
                diario.append(nome)
                return funcao(*argumentos, **opcoes) if funcao else 0.0
            return espia

        with mock.patch("time.perf_counter", anotar("relógio")), \
                mock.patch.object(benchmark, "ordenar", anotar("ordenar", benchmark.ordenar)):
            benchmark.medir(Espiada(entrada), CHAVE_TOTAL, "quick", 3)
        with self.subTest(caso="a cópia fica fora do relógio"):
            self.assertEqual(diario, ["copiar", "relógio", "ordenar", "relógio"] * 3)
        diario.clear()
        with mock.patch("time.perf_counter", anotar("relógio")), \
                mock.patch.object(benchmark, "ordenar", anotar("ordenar", benchmark.ordenar)), \
                mock.patch.object(benchmark, "gerar_registros",
                                  anotar("gerar", benchmark.gerar_registros)), \
                mock.patch.object(benchmark, "embaralhar",
                                  anotar("embaralhar", benchmark.embaralhar)):
            benchmark.executar((10,), 2)
        with self.subTest(caso="gerar e embaralhar também ficam fora"):
            self.assertEqual(diario.count("ordenar"), 3 * 4 * 2)
            self.assertIn("gerar", diario)
            self.assertIn("embaralhar", diario)
            relogios = [i for i, passo in enumerate(diario) if passo == "relógio"]
            for inicio, fim in zip(relogios[::2], relogios[1::2]):
                self.assertEqual(diario[inicio + 1:fim], ["ordenar"])
        chamadas = []
        with sem_ordenar(chamadas):
            resultado = benchmark.executar((2000, 2001), 5)
        repeticoes = {(l["algoritmo"], l["n"], l["entrada"]): l["repeticoes"]
                      for l in resultado["linhas"]}
        for algoritmo in ALGORITMOS:
            for n in (2000, 2001):
                esperado = 1 if (algoritmo, n) == ("bubble", 2001) else 5
                with self.subTest(algoritmo=algoritmo, n=n):
                    self.assertEqual({repeticoes[algoritmo, n, e] for e in ENTRADAS}, {esperado})
                    feitas = [c for c in chamadas if c[:2] == (algoritmo, n)]
                    self.assertEqual(len(feitas), 4 * esperado)

    # C240: o ambiente, os campos de cada linha e a ordem por tempo, com empates na ordem medida
    def test_c240(self):
        tempos = (3.0, 1.0, 2.0, 1.0, 3.0, 2.0)
        medidas = []

        def medir_falso(vetor, criterio, algoritmo, repeticoes):
            contadores = Contadores()
            contadores.comparacoes = len(medidas)  # identifica a medição
            medidas.append(tempos[len(medidas) % len(tempos)])
            return medidas[-1], contadores

        with pasta_de_trabalho() as pasta, mock.patch.object(benchmark, "medir", medir_falso), \
                mock.patch.object(benchmark, "merge_sort",
                                  wraps=benchmark.merge_sort) as merge:
            codigo, _, _ = comando("--tamanhos", "10,20", "--saida", "b.json")
            gravado = json.loads((pasta / "b.json").read_text(encoding="utf-8"))
        self.assertEqual(codigo, 0)
        self.assertEqual(set(gravado), {"ambiente", "linhas"})
        self.assertEqual(set(gravado["ambiente"]), {"cpu", "so", "python"})
        self.assertEqual(gravado["ambiente"]["python"], platform.python_version())
        self.assertTrue(gravado["ambiente"]["cpu"] and gravado["ambiente"]["so"])
        linhas = gravado["linhas"]
        self.assertTrue(all(set(linha) == CHAVES_DA_LINHA for linha in linhas))
        self.assertEqual([l["tempo_ms"] for l in linhas], sorted(medidas))
        self.assertEqual([l["comparacoes"] for l in linhas],
                         sorted(range(len(medidas)), key=medidas.__getitem__))
        self.assertTrue(any(chamada.args[0] and isinstance(chamada.args[0][0], dict)
                            for chamada in merge.call_args_list))

    # C241: o Bubble faz o mínimo em ordem e o máximo invertido; o M do Merge só depende de n
    def test_c241(self):
        linhas = benchmark.executar((10, 20), 3)["linhas"]
        self.assertEqual(len(linhas), 24)
        por_combinacao = {(l["algoritmo"], l["n"], l["entrada"]): l for l in linhas}
        esperado = {("bubble", 10, "ordenada"): (9, 0), ("bubble", 20, "ordenada"): (19, 0),
                    ("bubble", 10, "inversa"): (45, 135), ("bubble", 20, "inversa"): (190, 570)}
        for chave, contagem in esperado.items():
            with self.subTest(combinacao=chave):
                linha = por_combinacao[chave]
                self.assertEqual((linha["comparacoes"], linha["movimentacoes"]), contagem)
        for n, movimentacoes in ((10, 68), (20, 176)):
            with self.subTest(merge=n):
                self.assertEqual({por_combinacao["merge", n, e]["movimentacoes"]
                                  for e in ENTRADAS}, {movimentacoes})

    # C242: as opções trocam tamanhos, repetições e arquivo, sem tocar no relatório
    def test_c242(self):
        relatorio = RAIZ / "docs" / "relatorio"
        antes = retrato_da_pasta(relatorio)
        with pasta_de_trabalho() as pasta:
            destino = pasta / "sub" / "b.json"
            codigo, saida, erros = comando("--tamanhos", "10,20", "--repeticoes", "3",
                                           "--saida", str(destino))
            linhas = json.loads(destino.read_text(encoding="utf-8"))["linhas"]
            self.assertFalse((pasta / "docs").exists())
            self.assertEqual([p.name for p in destino.parent.iterdir()], ["b.json"])
        self.assertEqual((codigo, erros), (0, ""))
        self.assertEqual(len(linhas), 24)
        self.assertEqual({l["n"] for l in linhas}, {10, 20})
        self.assertEqual({l["repeticoes"] for l in linhas}, {3})
        self.assertIn(str(destino), saida)
        self.assertEqual(retrato_da_pasta(relatorio), antes)
        if not os.environ.get("URNA_SUITE_ANINHADA"):
            processo = rodar("benchmark", "--tamanhos", "10", "--repeticoes", "1")
            self.assertEqual(processo.returncode, 0, processo.stderr)
            self.assertIn("| merge | 10 | aleatoria |", processo.stdout)

    # C243: valor inválido sai com 2, sem medir nem gravar
    def test_c243(self):
        casos = (("--tamanhos", "abc"), ("--repeticoes", "0"), ("--tamanhos", "10,,20"),
                 ("--tamanhos", "10,0"), ("--tamanhos", "-5"), ("--repeticoes", "2.5"))
        for opcao, valor in casos:
            with self.subTest(opcao=opcao, valor=valor), pasta_de_trabalho() as pasta, \
                    mock.patch.object(benchmark, "executar") as executar:
                codigo, saida, erros = comando(opcao, valor)
                self.assertEqual(codigo, 2)
                self.assertEqual(erros.strip(), f"valor inválido para {opcao}: {valor}")
                self.assertEqual((saida, list(pasta.iterdir())), ("", []))
                executar.assert_not_called()
        for argumentos in (("--tamanhos",), ("--xyz", "1"), ("10",)):
            with self.subTest(argumentos=argumentos), pasta_de_trabalho() as pasta:
                codigo, _, erros = comando(*argumentos)
                self.assertEqual((codigo, list(pasta.iterdir())), (2, []))
                self.assertIn("uso: python3 -m urna_logica benchmark", erros)

    # C244: interrompido ou sem poder gravar, o arquivo anterior fica como estava
    def test_c244(self):
        with pasta_de_trabalho() as pasta:
            anterior = pasta / "b.json"
            anterior.write_bytes(b'{"linhas": "antigas"}\n')
            medidas = [(1.0, Contadores()), (1.0, Contadores()), KeyboardInterrupt()]
            with mock.patch.object(benchmark, "medir", side_effect=medidas) as medir:
                codigo, _, erros = comando("--tamanhos", "10", "--saida", "b.json")
            self.assertEqual(medir.call_count, 3)
            self.assertEqual((codigo, erros.strip()), (1, "benchmark interrompido: nada gravado"))
            self.assertEqual(anterior.read_bytes(), b'{"linhas": "antigas"}\n')
            self.assertEqual([p.name for p in pasta.iterdir()], ["b.json"])
            (pasta / "arquivo").write_text("não é pasta", encoding="utf-8")
            (pasta / "diretorio").mkdir()
            for destino in ("arquivo/b.json", "diretorio"):
                with self.subTest(destino=destino):
                    codigo, _, erros = comando("--tamanhos", "10", "--repeticoes", "1",
                                               "--saida", destino)
                    self.assertEqual(codigo, 1)
                    self.assertTrue(erros.startswith(f"não foi possível gravar {destino}: "),
                                    erros)
                    self.assertEqual(sorted(p.name for p in pasta.iterdir()),
                                     ["arquivo", "b.json", "diretorio"])
            self.assertEqual(list((pasta / "diretorio").iterdir()), [])
            self.assertEqual(anterior.read_bytes(), b'{"linhas": "antigas"}\n')

    # C245: sem atalhos de ordenação, sem statistics e sem relógio de parede
    def test_c245(self):
        proibidos = (*PROIBIDOS_NA_ORDENACAO, "statistics", "time.time(")
        self.assertEqual(textos_proibidos("import statistics\ntime.time()\n", proibidos),
                         ["statistics", "time.time("])
        texto = texto_do_modulo("relatorios/benchmark.py")
        self.assertEqual(textos_proibidos(texto, proibidos), [])

    # C246: nota de T06 e linha de T06 no registro de IAG
    def test_c246(self):
        secao = secao_apresentacao((NOTAS / "T06.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("- Ideia:", "- Complexidade:", "- Onde está:", "Invariante", "estável",
                        "Fisher–Yates", "O(n²)", "Θ(n log n)", "O(n log n)", "Θ(n)",
                        "bubble_sort", "merge_sort", "quick_sort", "embaralhar",
                        "urna_logica/algoritmos/ordenacao.py",
                        "urna_logica/algoritmos/embaralhamento.py", "zona, secao, timestamp",
                        "critério composto"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = linhas_da_tarefa("T06")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T06")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(linha[0].isdigit(), linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
