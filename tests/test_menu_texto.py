"""T11: o menu do RF01 no --texto, a Fase 5 no terminal, o Cofre, salvar, carregar e o Resolver."""

import io
import json
import os
import re
import unittest
from contextlib import redirect_stdout
from itertools import permutations
from pathlib import Path
from unittest import mock

from tests.apoio_cli import pasta_de_trabalho, rodar
from tests.apoio_docs import RAIZ
from tests.apoio_fase5 import progresso_com
from urna_logica.interface import cli

NA_SUITE_PRINCIPAL = unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"),
                                     "roda só na suíte principal")
MENU_INICIAL = ["1 Jogar", "2 Resolver", "3 Instruções", "4 Resultados", "0 Sair"]
OPCOES_DO_INICIO = "opção inválida: escolha 1, 2, 3, 4 ou 0"
OPCOES_DE_JOGAR = "opção inválida: escolha 1, 2, 3, 4, 5, 6, s, c ou 0"
TITULOS = ["O Arquivo Embaralhado", "A Central de Triagem", "O Mapa das Seções",
           "O Cofre dos Estados", "A Auditoria Final"]
FASES_ABERTAS = {"1": "FASE 1 · O ARQUIVO", "2": "FASE 2 · A CENTRAL", "3": "FASE 3 · O MAPA",
                 "4": "FASE 4 · O COFRE"}
FASE_5 = "FASE 5 · A AUDITORIA FINAL"
COFRE_ABERTO = ("Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é "
                "consistente.")
ROTEIRO_DA_AUDITORIA = (
    "1", "c", "demo", "5", "lote 1", "ordenar merge zona,secao,timestamp", "guardar", "aceitar",
    "arquivar", "aceitar", "arquivar", "retirar", "aceitar", "C", "E", "C", "J", "I", "J", "K",
    "L", "G", "D", "F")


def jogar_menu(*linhas, progresso=None):
    """Roda o modo texto com estas linhas digitadas e devolve o que apareceu."""
    entrada = io.StringIO("".join(f"{linha}\n" for linha in linhas))
    saida = io.StringIO()
    with mock.patch("sys.stdin", entrada), redirect_stdout(saida):
        codigo = cli.modo_texto(progresso=progresso)
    assert codigo == 0, codigo
    return saida.getvalue()


def normalizadas(texto):
    """As linhas com os espaços reduzidos a um e sem os das pontas."""
    return [" ".join(linha.split()) for linha in texto.splitlines()]


def salvo(selos, nome="demo"):
    """Um progresso/<nome>.json com os selos, na pasta atual."""
    Path("progresso").mkdir(exist_ok=True)
    dados = {"versao": 1, "selos": list(selos), "log": []}
    Path("progresso", f"{nome}.json").write_text(json.dumps(dados), encoding="utf-8")


def ultima_barra(saida):
    return re.findall(r"(?:\[\d.\]){5}", saida)[-1]


class TestMenuTexto(unittest.TestCase):
    # C429: o menu inicial tem os cinco itens do RF01, nessa ordem
    @NA_SUITE_PRINCIPAL
    def test_c429(self):
        processo = rodar("--texto", entrada="0\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        linhas = normalizadas(processo.stdout)
        inicio = linhas.index("1 Jogar")
        self.assertEqual(linhas[inicio:inicio + 5], MENU_INICIAL)

    # C430: opção inválida avisa e mostra o menu de novo
    def test_c430(self):
        for opcao in ("9", "x", ""):
            with self.subTest(opcao=opcao):
                saida = jogar_menu(opcao, "0")
                self.assertIn(OPCOES_DO_INICIO, saida)
                self.assertEqual(normalizadas(saida).count("1 Jogar"), 2)
        saida = jogar_menu("1", "9", "", "0", "0")
        self.assertEqual(saida.count(OPCOES_DE_JOGAR), 2)
        self.assertEqual(normalizadas(saida).count("6 Cofre de Verificação"), 3)
        saida = jogar_menu("2", "x", "voltar", "0")
        self.assertIn("opção inválida: escolha s0, s1, s2, s3, custodia ou voltar", saida)
        saida = jogar_menu("2", "s1", "zzz", "voltar", "0")
        self.assertIn("opção inválida: escolha bfs, dfs, dfs_iterativa ou voltar", saida)

    # C431: o fim da entrada encerra com 0 em qualquer menu ou fase, sem traceback
    @NA_SUITE_PRINCIPAL
    def test_c431(self):
        entradas = ("", "1\n", "1\n1\n", "1\n2\n", "1\n3\n", "1\n3\ns0\n", "1\n4\n", "1\n5\n",
                    "1\ns\n", "1\nc\n", "1\n6\n", "1\nc\ndemo\n5\n", "1\nc\ndemo\n5\nlote 1\n",
                    "2\n", "2\ns1\n", "2\ns1\nbfs\n", "2\ns1\nbfs\nexata\n", "3\n", "4\n")
        with pasta_de_trabalho() as pasta:
            salvo((1, 2, 3, 4))
            for entrada in entradas:
                with self.subTest(entrada=entrada):
                    processo = rodar("--texto", entrada=entrada, pasta=pasta)
                    self.assertEqual(processo.returncode, 0, processo.stderr)
                    self.assertEqual(processo.stderr, "")

    # C432: 0 no menu inicial encerra com 0
    @NA_SUITE_PRINCIPAL
    def test_c432(self):
        processo = rodar("--texto", entrada="0\n1\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertNotIn("6 Cofre de Verificação", normalizadas(processo.stdout))

    # C433: Jogar mostra os selos, as cinco fases, o Cofre, salvar, carregar e voltar
    def test_c433(self):
        saida = jogar_menu("1", "0", "0", progresso=progresso_com(1, 2, 3))
        self.assertIn("[1✓][2✓][3✓][4 ][5 ]", saida)
        self.assertIn("[1 ][2 ][3 ][4 ][5 ]", jogar_menu("1"))
        linhas = normalizadas(saida)
        for numero, titulo in enumerate(TITULOS[:4], start=1):
            self.assertIn(f"{numero} Fase {numero} — {titulo}", linhas)
        self.assertTrue(any(linha.startswith(f"5 Fase 5 — {TITULOS[4]}") for linha in linhas))
        for item in ("6 Cofre de Verificação", "s salvar progresso", "c carregar progresso",
                     "0 voltar"):
            self.assertIn(item, linhas)

    # C434: sem selo nenhum, as Fases 1 a 4 abrem, em qualquer ordem
    def test_c434(self):
        for ordem in permutations("1234"):
            with self.subTest(ordem=ordem):
                linhas = ["1"]
                for fase in ordem:
                    linhas += [fase, *(["s0"] if fase == "3" else []), "voltar"]
                saida = jogar_menu(*linhas)
                abertas = [FASES_ABERTAS[fase] for fase in ordem]
                posicoes = [saida.index(titulo) for titulo in abertas]
                self.assertEqual(posicoes, sorted(posicoes))
                self.assertNotIn("opção inválida", saida)
                self.assertNotIn("comando desconhecido", saida)

    # C435: sem o selo 4, a Fase 5 aparece travada e não abre
    def test_c435(self):
        saida = jogar_menu("1", "5", "0", "0", progresso=progresso_com(1, 2, 3))
        linha = next(l for l in normalizadas(saida) if l.startswith("5 Fase 5"))
        self.assertIn("travada", linha)
        self.assertIn("falta: selo 4", linha)
        self.assertEqual(saida.count("falta: selo 4"), 3)  # as duas linhas do menu e a recusa
        self.assertNotIn(FASE_5, saida)
        self.assertNotIn("Os quatro selos", saida)

    # C436: com os selos 1 a 4, a Fase 5 abre com a mensagem do EP ajustada
    def test_c436(self):
        saida = jogar_menu("1", "5", progresso=progresso_com(1, 2, 3, 4))
        if not (RAIZ / "outputs" / "oraculo" / "ep.txt").exists():
            self.skipTest("o enunciado do EP não é distribuído neste repositório")
        ep = (RAIZ / "outputs" / "oraculo" / "ep.txt").read_text(encoding="utf-8").split("\n")
        segunda = " ".join(" ".join(ep[506:508]).split())
        self.assertTrue(segunda.startswith("Agora é preciso reconstruir a trilha completa"))
        primeira = "Os quatro selos das fases anteriores foram recuperados."
        texto = " ".join(saida.split())
        self.assertIn(f"{primeira} {segunda}", texto)
        self.assertIn(FASE_5, saida)
        self.assertLess(texto.index(primeira), texto.index(FASE_5))

    # C437: a tela mostra as etapas com a atual marcada e o que cada uma precisa
    def test_c437(self):
        saida = jogar_menu(*ROTEIRO_DA_AUDITORIA[:1], "5", *ROTEIRO_DA_AUDITORIA[4:],
                           progresso=progresso_com(1, 2, 3, 4))
        telas = saida.split(FASE_5)[1:]
        etapas = "lote → ordenação → custódia → rota → relatório"
        marcadas = {nome: next(t for t in telas if f"[{nome}]" in t)
                    for nome in ("lote", "ordenação", "custódia", "rota", "relatório")}
        for nome, tela in marcadas.items():
            with self.subTest(etapa=nome):
                self.assertIn(f"Etapas: {etapas.replace(nome, f'[{nome}]')}", tela)
        self.assertIn("[1✓][2✓][3✓][4✓][5 ]", marcadas["lote"])
        for trecho in ("Verídia-Centro", "Verídia-Norte"):
            self.assertIn(trecho, marcadas["lote"])
        for numero in range(101, 113):
            self.assertIn(f"VR-0{numero}", marcadas["ordenação"])
        for trecho in ("E1", "E6", "E2 → E4 → E1 → E6", "J → I → K → L", "Fila:",
                       "Pilha temporária", "Custódia:", "Arquivo:", "esperada: E2"):
            with self.subTest(custodia=trecho):
                self.assertIn(trecho, marcadas["custódia"])
        for trecho in ("Posição: A", "Energia:", "14 de 14", "Trilha: A", "Saídas:", "  C: "):
            with self.subTest(rota=trecho):
                self.assertIn(trecho, marcadas["rota"])
        final = telas[-1]
        for trecho in ("Veredito: consistente", "BFS exata em S3", "DFS exata em S3",
                       "Comparação BFS × DFS", "[1✓][2✓][3✓][4✓][5✓]"):
            with self.subTest(relatorio=trecho):
                self.assertIn(trecho, final)
        self.assertEqual(len(re.findall(r"(?m)^ +✓ ", final)), 7)

    # C438: os comandos da Fase 5, em qualquer caixa, viram as ações da sessão
    def test_c438(self):
        progresso = progresso_com(1, 2, 3, 4)
        saida = jogar_menu("1", "5", "lote 2", "lote Verídia-Sul", "pular",
                           "lote verídia-centro", "ordenar merge zona",
                           "ORDENAR Merge Zona, Secao,TIMESTAMP", "Guardar", "ACEITAR",
                           "arquivar", "Aceitar", "ARQUIVAR", "retirar", "aceitar", "c",
                           "MOVER e", "desfazer", "estado", "ajuda", "reiniciar", "voltar",
                           progresso=progresso)
        self.assertIn("Resultado: BLOQUEADO: id VR-0107 repetido", saida)
        self.assertIn("Resultado: BLOQUEADO: lote desconhecido: Verídia-Sul", saida)
        self.assertIn("Resultado: BLOQUEADO: VR-0103 (01/013) antes de VR-0109 (01/011): seção",
                      saida)
        self.assertIn("comando desconhecido: pular (use ajuda)", saida)
        self.assertEqual(saida.count("comando desconhecido"), 1)
        acoes = [(entrada.acao, entrada.resultado) for entrada in progresso.log.iterar()]
        self.assertEqual([entrada.fase for entrada in progresso.log.iterar()], [5] * len(acoes))
        self.assertEqual([acao for acao, resultado in acoes if resultado == "ACEITO"], [
            "SELECIONAR Verídia-Centro", "ORDENAR merge zona,secao,timestamp", "GUARDAR",
            "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR", "RETIRAR", "ACEITAR", "MOVER C",
            "MOVER E", "DESFAZER", "REINICIAR"])

    # C439: o roteiro de T-INT-03 pela entrada padrão termina consistente, com o selo 5
    @NA_SUITE_PRINCIPAL
    def test_c439(self):
        with pasta_de_trabalho() as pasta:
            salvo((1, 2, 3, 4))
            processo = rodar("--texto", pasta=pasta,
                             entrada="".join(f"{linha}\n" for linha in ROTEIRO_DA_AUDITORIA))
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(processo.stderr, "")
        self.assertIn("Veredito: consistente", processo.stdout)
        self.assertNotIn("inconsistente", processo.stdout)
        self.assertEqual(len(re.findall(r"(?m)^ +✓ ", processo.stdout)), 7)
        self.assertEqual(ultima_barra(processo.stdout), "[1✓][2✓][3✓][4✓][5✓]")

    # C440: o Cofre de Verificação diz se abriu ou o que falta
    def test_c440(self):
        saida = jogar_menu("1", "6", progresso=progresso_com(1, 2, 3, 4, 5))
        self.assertIn(COFRE_ABERTO, saida)
        saida = jogar_menu("1", "6", progresso=progresso_com(1, 2, 3, 4))
        self.assertNotIn(COFRE_ABERTO, saida)
        linha = next(l for l in saida.splitlines() if "Cofre de Verificação fechado" in l)
        self.assertIn("falta: selo 5", linha)

    # C441: salvo num processo e carregado noutro, com a Fase 5 aberta
    @NA_SUITE_PRINCIPAL
    def test_c441(self):
        with pasta_de_trabalho() as pasta:
            saida = jogar_menu("1", "s", "demo", progresso=progresso_com(1, 2, 3, 4))
            self.assertIn("progresso salvo em progresso/demo.json", saida)
            processo = rodar("--texto", entrada="1\nc\ndemo\n5\n", pasta=pasta)
            self.assertEqual(processo.returncode, 0, processo.stderr)
            self.assertIn("progresso carregado de progresso/demo.json: selos 1, 2, 3, 4",
                          processo.stdout)
            depois = processo.stdout.split("progresso carregado")[1]
            self.assertIn("[1✓][2✓][3✓][4✓][5 ]", depois)
            self.assertIn("aberta", next(l for l in depois.splitlines() if "Fase 5 —" in l))
            self.assertIn(FASE_5, depois)
            Path("progresso/quebrado.json").write_text("{", encoding="utf-8")
            saida = jogar_menu("1", "c", "quebrado", progresso=progresso_com(2))
            self.assertIn("progresso não carregado: progresso/quebrado.json está corrompido "
                          "(JSON inválido)", saida)
            self.assertEqual(ultima_barra(saida), "[1 ][2✓][3 ][4 ][5 ]")
            self.assertIn("nome inválido", jogar_menu("1", "s", "../x"))

    # C442: carregar mantém as partidas das Fases 1 a 4 e fecha a 5 sem os selos
    def test_c442(self):
        with pasta_de_trabalho():
            salvo((1, 2), "menos")
            salvo((1, 2, 3, 4), "todos")
            saida = jogar_menu("1", "5", "lote 1", "voltar", "2", "guardar", "voltar", "c",
                               "menos", "5", "2", "voltar", "c", "todos", "5",
                               progresso=progresso_com(1, 2, 3, 4))
        carregado = saida.split("progresso carregado de progresso/menos.json")[1]
        linha = next(l for l in carregado.splitlines() if "Fase 5 —" in l)
        self.assertIn("faltam: selos 3, 4", linha)
        recusa = carregado.split("progresso carregado")[0]
        self.assertNotIn(FASE_5, recusa)
        self.assertIn("Fila: frente → [E2 E3 E4 E5 E6] ← fim", recusa)
        de_volta = saida.split("progresso carregado de progresso/todos.json")[1]
        self.assertIn("Etapas: [lote] →", de_volta)

    # C443: voltar e entrar de novo retoma a mesma partida
    def test_c443(self):
        progresso = progresso_com(1, 2, 3, 4)
        saida = jogar_menu("1", "2", "guardar", "aceitar", "voltar", "2", progresso=progresso)
        tela = saida.split("FASE 2 · A CENTRAL DE TRIAGEM")[-1]
        self.assertIn("Fila: frente → [E3 E4 E5 E6] ← fim", tela)
        self.assertIn("  E1  ← topo", tela)
        self.assertIn("Custódia: E2", tela)
        saida = jogar_menu("1", "3", "s1", "B", "voltar", "3", "s0", "voltar", "3", "s1",
                           progresso=progresso)
        self.assertEqual(saida.split("FASE 3 ·")[-1].count("Trilha: A → B"), 1)
        saida = jogar_menu("1", "5", "lote 1", "voltar", "5", progresso=progresso)
        self.assertIn("Etapas: lote → [ordenação]", saida.split(FASE_5)[-1])
        saida = jogar_menu("1", "4", "diferente", "voltar", "4")
        self.assertIn("qual permite entrar em F?", saida.split("FASE 4 ·")[-1])

    # C444: o Resolver escolhe cenário, algoritmo, política e árvore e imprime o resultado
    def test_c444(self):
        with mock.patch.object(cli, "medir", return_value=7.5) as medir:
            saida = jogar_menu("2", "custódia", "BFS", "exata", "n", "voltar")
        self.assertIn("ações na solução mínima 7", saida)
        self.assertIn("estados alcançáveis 32", saida)
        self.assertIn("tempo_ms 7.500", saida)
        self.assertEqual(medir.call_args.kwargs["r"], 3)
        saida = jogar_menu("2", "S1", "dfs iterativa", "exata", "s", "s2", "dfs", "dominância",
                           "n", "s0", "bfs", "exata", "s", "voltar")
        for trecho in ("rota: A-B-A-B-D-F", "árvore de busca:", "nós por nível: 1 1 2 2 4",
                       "cenário s2 · dfs · política dominancia", "visitados", "duplicados"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, saida)
        self.assertEqual(saida.count("tempo_ms "), 3)
        saida = jogar_menu("2", "custodia", "bfs", "dominancia", "exata", "n", "voltar")
        self.assertIn("política de dominância não vale para a custódia", saida)
        self.assertIn("ações na solução mínima 7", saida)
        saida = jogar_menu("2", "s0", "dfs_iterativa", "dominancia", "exata", "n", "voltar")
        self.assertIn("a DFS iterativa só aceita a política exata", saida)

    # C445: o Resolver roda S3 sem selo nenhum e não concede selo
    def test_c445(self):
        progresso = progresso_com()
        saida = jogar_menu("2", "s3", "bfs", "exata", "n", "voltar", progresso=progresso)
        for linha in ("rota: A-C-E-C-J-I-J-K-L-G-D-F", "descobertos 1444", "visitados 1146",
                      "expandidos 1145", "duplicados 2020"):
            with self.subTest(linha=linha):
                self.assertIn(linha, saida.splitlines())
        self.assertEqual(progresso.selos, [])

    # C446: o README traz os comandos, cada um com o que faz
    def test_c446(self):
        linhas = (RAIZ / "README.md").read_text(encoding="utf-8").splitlines()
        for comando in ("python3 -m urna_logica", "python3 -m urna_logica --texto",
                        "python3 -m urna_logica resolver s1 bfs",
                        "python3 -m urna_logica benchmark", "python3 -m unittest"):
            with self.subTest(comando=comando):
                explicadas = [linha for linha in linhas if f"`{comando}`" in linha
                              and len(linha.replace(f"`{comando}`", "").split()) >= 3]
                self.assertTrue(explicadas)

    # C447: as fases aparecem na ordem da narrativa, sem impor essa ordem
    def test_c447(self):
        saida = jogar_menu("1", "4", "voltar", "2", "voltar", "1", "voltar", "5", "0", "0")
        menu = [linha for linha in normalizadas(saida) if re.match(r"\d Fase \d — ", linha)][:5]
        self.assertEqual([linha.split(" — ")[1].split(" (")[0] for linha in menu], TITULOS)
        posicoes = [saida.index(FASES_ABERTAS[fase]) for fase in ("4", "2", "1")]
        self.assertEqual(posicoes, sorted(posicoes))
        self.assertIn("faltam: selos 1, 2, 3, 4", saida.split(FASES_ABERTAS["1"])[1])
        self.assertNotIn(FASE_5, saida)


if __name__ == "__main__":
    unittest.main()
