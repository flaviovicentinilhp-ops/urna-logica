"""T06 (S14): a Fase 1 jogada no terminal."""

import io
import os
import re
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_registros import (ARQUIVO, ORDEM_ORD03, ORDEM_REGV05, arquivo_csv)
from urna_logica.dominio.fase1 import MENSAGENS, Fase1
from urna_logica.dominio.progresso import Progresso
from urna_logica.dominio.registro import carregar_registros
from urna_logica.dominio.sessao import SessaoManual
from urna_logica.interface import cli

TITULO = "FASE 1 · O ARQUIVO EMBARALHADO"
LINHA = re.compile(r"(?m)^ *(\d{1,2}) +(VR-\d{4}) +(\d{2}) +(\d{3}) +(OPC-\d) +([\d:]{8}) +"
                   r"([A-Z]+)(.*)$")
ERRO_DA_ZONA = "VR-0061 (02/014) antes de VR-0033 (02/009): seção"
SUCESSO = ("Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. "
           "Selo 1 recuperado.")
ROTEIRO_VITORIA = ("1", "algoritmo merge", "criterio zona", "ordenar", "validar", "desfazer",
                   "criterio zona,secao,timestamp", "ordenar", "validar")


def jogar(*linhas, fase1=None, progresso=None):
    """Roda o modo texto, em Jogar, com estas linhas digitadas e devolve o que apareceu."""
    entrada = io.StringIO("".join(f"{linha}\n" for linha in ("1", *linhas)))
    saida = io.StringIO()
    with mock.patch("sys.stdin", entrada), redirect_stdout(saida):
        codigo = cli.modo_texto(fase1, progresso)
    assert codigo == 0, codigo
    return saida.getvalue()


def telas_da_fase(saida):
    return saida.split(TITULO)[1:]


def linhas(tela):
    """(número, id, marca) de cada linha de registro da tela."""
    return [(int(m[1]), m[2], m[8].strip()) for m in LINHA.finditer(tela)]


def vetor(tela):
    registros = linhas(tela)
    assert [numero for numero, _, _ in registros] == list(range(1, 13)), registros
    return [ident for _, ident, _ in registros]


def resultados(saida):
    return re.findall(r"(?m)^Resultado: (.*)$", saida)


class TestTextoFase1(unittest.TestCase):
    # C221: o menu oferece a Fase 1
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c221(self):
        processo = rodar("--texto", entrada="1\n1\nvoltar\n0\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(processo.stderr, "")
        self.assertRegex(processo.stdout, r"(?m)^ *1 +Fase 1 — O Arquivo Embaralhado$")
        self.assertIn(TITULO, processo.stdout)
        self.assertLess(processo.stdout.index("Fase 1 — O Arquivo Embaralhado"),
                        processo.stdout.index("Fase 3 — O Mapa das Seções"))

    # C222: a abertura, os 12 registros numerados, a semente e nada escolhido
    def test_c222(self):
        saida = jogar("1", "desfazer")
        abertura = ("Alerta: o arquivo de registros chegou fora de ordem. A sequência original foi "
                    "perdida. Antes de investigar, precisamos organizar os dados sem perder nenhum "
                    "registro.")
        self.assertIn(abertura, saida)
        self.assertLess(saida.index(abertura), saida.index(TITULO))
        tela = telas_da_fase(saida)[0]
        self.assertEqual(vetor(tela), ORDEM_REGV05)
        por_id = {r.id_registro: r for r in carregar_registros(ARQUIVO)}
        for achado in LINHA.finditer(tela):
            self.assertEqual(achado.groups()[1:7], tuple(por_id[achado[2]]))
        for trecho in ("semente: 2026", "critério: nenhum", "algoritmo: nenhum",
                       "ordenados por zona, depois por seção e, em caso de empate, por horário"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, tela)
        self.assertEqual(resultados(saida), ["BLOQUEADO: nada a desfazer"])

    # C223: cada comando vira a ação do domínio e mostra a resposta dele
    def test_c223(self):
        with mock.patch.object(SessaoManual, "jogar", autospec=True,
                               side_effect=SessaoManual.jogar) as espia:
            saida = jogar("1", "criterio zona, secao ,timestamp", "algoritmo heap",
                          "algoritmo merge", "ordenar", "comparar", "reembaralhar 7",
                          "VALIDAR", "criterio", "pular", "ordenar agora")
        self.assertEqual([chamada.args[1] for chamada in espia.call_args_list], [
            {"tipo": "ESCOLHER_CRITERIO", "campos": ["zona", "secao", "timestamp"]},
            {"tipo": "ESCOLHER_ALGORITMO", "algoritmo": "heap"},
            {"tipo": "ESCOLHER_ALGORITMO", "algoritmo": "merge"},
            {"tipo": "ORDENAR"},
            {"tipo": "COMPARAR_ALGORITMOS"},
            {"tipo": "REEMBARALHAR", "seed": 7},
            {"tipo": "VALIDAR"},
            {"tipo": "ESCOLHER_CRITERIO", "campos": []},
        ])
        respostas = resultados(saida)
        self.assertEqual(respostas[:6], [
            "ACEITO", "BLOQUEADO: algoritmo desconhecido: heap (use bubble, merge ou quick)",
            "ACEITO", "ACEITO", "ACEITO", "ACEITO"])
        self.assertTrue(respostas[6].startswith("BLOQUEADO: "), respostas)
        self.assertEqual(respostas[7], "BLOQUEADO: critério vazio")
        self.assertEqual(len(respostas), 8)
        self.assertIn("critério: zona, secao, timestamp", saida)
        self.assertIn("comando desconhecido: pular", saida)
        self.assertIn("comando desconhecido: ordenar agora", saida)

    # C224: depois de ordenar, a lista nova, as contagens e o tempo
    def test_c224(self):
        saida = jogar("1", "algoritmo merge", "criterio zona,secao,timestamp", "ordenar")
        tela = telas_da_fase(saida)[-1]
        self.assertEqual(vetor(tela), ORDEM_ORD03)
        for trecho in ("comparações: 27", "movimentações: 88"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, tela)
        self.assertRegex(tela, r"tempo: \d+\.\d{3} ms")

    # C225: no erro de ordem, só as duas linhas do par levam marca
    def test_c225(self):
        saida = jogar("1", "algoritmo merge", "criterio zona", "ordenar", "validar")
        ordenada, recusada = telas_da_fase(saida)[-2:]
        self.assertIn("comparações: 29", ordenada)
        self.assertIn("movimentações: 88", ordenada)
        self.assertEqual(resultados(saida)[-1], f"BLOQUEADO: {ERRO_DA_ZONA}")
        marcadas = {numero: (ident, marca) for numero, ident, marca in linhas(recusada) if marca}
        self.assertEqual(sorted(marcadas), [6, 7])
        self.assertEqual([marcadas[6][0], marcadas[7][0]], ["VR-0061", "VR-0033"])
        self.assertEqual(marcadas[6][1], marcadas[7][1])
        self.assertEqual([marca for _, _, marca in linhas(ordenada) if marca], [])

    # C226: o roteiro inteiro chega ao OBJETIVO e dá o Selo 1
    def test_c226(self):
        progresso = Progresso()
        saida = jogar(*ROTEIRO_VITORIA, progresso=progresso)
        respostas = resultados(saida)
        self.assertEqual(respostas[3], f"BLOQUEADO: {ERRO_DA_ZONA}")
        self.assertEqual(respostas[-1], "OBJETIVO")
        penultima, ultima = telas_da_fase(saida)[-2:]
        self.assertIn("comparações: 27", penultima)
        self.assertIn("movimentações: 88", penultima)
        self.assertEqual(vetor(ultima), ORDEM_ORD03)
        self.assertIn(SUCESSO, ultima)
        self.assertIn("[1✓]", ultima)
        self.assertEqual(progresso.selos, [1])
        with self.subTest(caso="sem o último validar"):
            progresso = Progresso()
            saida = jogar(*ROTEIRO_VITORIA[:-1], progresso=progresso)
            self.assertNotIn(SUCESSO, saida)
            self.assertEqual(progresso.selos, [])

    # C227: desfazer volta o último ordenar ou reembaralhar, e só eles
    def test_c227(self):
        saida = jogar("1", "algoritmo merge", "criterio zona", "ordenar", "ordenar", "desfazer",
                      "desfazer")
        self.assertEqual(vetor(telas_da_fase(saida)[-1]), ORDEM_REGV05)
        self.assertEqual(resultados(saida)[-2:], ["ACEITO", "ACEITO"])
        with self.subTest(caso="a escolha depois da ordenação continua"):
            saida = jogar("1", "algoritmo merge", "criterio zona", "ordenar", "criterio secao",
                          "desfazer")
            ultima = telas_da_fase(saida)[-1]
            self.assertEqual(vetor(ultima), ORDEM_REGV05)
            self.assertRegex(ultima, r"(?m)^critério: secao$")
        with self.subTest(caso="um reembaralhar desfeito"):
            saida = jogar("1", "reembaralhar 2027", "desfazer")
            self.assertEqual(vetor(telas_da_fase(saida)[-1]), ORDEM_REGV05)
            self.assertIn("semente: 2026", telas_da_fase(saida)[-1])
        with self.subTest(caso="comparar não entra no histórico"):
            saida = jogar("1", "criterio zona", "comparar", "validar", "desfazer")
            self.assertEqual(resultados(saida)[-1], "BLOQUEADO: nada a desfazer")

    # C228: sem nada para desfazer, avisa e não muda nada
    def test_c228(self):
        saida = jogar("1", "criterio zona", "algoritmo merge", "desfazer")
        self.assertEqual(resultados(saida)[-1], "BLOQUEADO: nada a desfazer")
        ultima = telas_da_fase(saida)[-1]
        self.assertEqual(vetor(ultima), ORDEM_REGV05)
        self.assertRegex(ultima, r"(?m)^critério: zona$")
        self.assertRegex(ultima, r"(?m)^algoritmo: merge$")

    # C229: reiniciar volta ao começo da fase e não tira selo nenhum
    def test_c229(self):
        saida = jogar("1", "criterio zona", "algoritmo merge", "reembaralhar 2027", "reiniciar",
                      "desfazer")
        reiniciada = telas_da_fase(saida)[-2]
        self.assertEqual(vetor(reiniciada), ORDEM_REGV05)
        for trecho in ("semente: 2026", "critério: nenhum", "algoritmo: nenhum",
                       "última ordenação: nenhuma"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, reiniciada)
        self.assertEqual(resultados(saida)[-1], "BLOQUEADO: nada a desfazer")
        with self.subTest(caso="selos depois do OBJETIVO"):
            progresso = Progresso()
            progresso.conceder(3)
            saida = jogar(*ROTEIRO_VITORIA, "reiniciar", progresso=progresso)
            self.assertEqual(progresso.selos, [1, 3])
            self.assertEqual(vetor(telas_da_fase(saida)[-1]), ORDEM_REGV05)
            self.assertIn("[1✓][2 ][3✓]", telas_da_fase(saida)[-1])

    # C230: concluída, só reiniciar, estado, ajuda e voltar continuam valendo
    def test_c230(self):
        comandos = ("criterio zona", "algoritmo quick", "ordenar", "validar", "comparar",
                    "reembaralhar 5", "desfazer")
        saida = jogar(*ROTEIRO_VITORIA, *comandos)
        self.assertEqual(resultados(saida)[-7:], ["BLOQUEADO: fase concluída"] * 7)
        self.assertEqual(vetor(telas_da_fase(saida)[-1]), ORDEM_ORD03)
        saida = jogar(*ROTEIRO_VITORIA, "estado", "ajuda", "voltar", "1", "reiniciar", "ordenar")
        self.assertIn("Comandos da fase:", saida)
        self.assertNotIn("comando desconhecido", saida)
        self.assertEqual(resultados(saida)[-3:], [
            "OBJETIVO", "ACEITO", "BLOQUEADO: escolha o critério antes de ordenar"])

    # C231: estado mostra tudo sem mudar nada
    def test_c231(self):
        saida = jogar("1", "estado", "algoritmo merge", "criterio zona,secao,timestamp",
                      "ordenar", "estado", "estado")
        telas = telas_da_fase(saida)
        antes = telas[1]
        self.assertEqual(vetor(antes), ORDEM_REGV05)
        for trecho in ("semente: 2026", "critério: nenhum", "algoritmo: nenhum",
                       "última ordenação: nenhuma"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, antes)
        depois, repetida = telas[-2], telas[-1]
        self.assertEqual(vetor(depois), ORDEM_ORD03)
        for trecho in ("critério: zona, secao, timestamp", "algoritmo: merge", "comparações: 27",
                       "movimentações: 88"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, depois)
        self.assertRegex(depois, r"tempo: \d+\.\d{3} ms")
        self.assertEqual(depois.split("\n> ")[0], repetida.split("\n> ")[0])
        self.assertEqual(resultados(saida), ["ACEITO", "ACEITO", "ACEITO"])

    # C232: comparar mostra o trabalho dos três
    def test_c232(self):
        saida = jogar("1", "criterio zona,secao,timestamp", "comparar")
        ultima = telas_da_fase(saida)[-1]
        placar = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(
            r"(?m)^ +(Bubble|Merge|Quick) +(\d+) +(\d+) +\d+\.\d{3}$", ultima)}
        self.assertEqual(placar, {"Bubble": (63, 99), "Merge": (27, 88), "Quick": (54, 95)})
        self.assertIn("comparações", ultima)
        self.assertIn("movimentações", ultima)
        self.assertEqual(vetor(ultima), ORDEM_REGV05)

    # C233: reembaralhar com outra semente mostra o vetor novo
    def test_c233(self):
        saida = jogar("1", "reembaralhar 2027", "reembaralhar abc", "reembaralhar -1",
                      "reembaralhar")
        telas = telas_da_fase(saida)
        self.assertEqual(vetor(telas[1])[:3], ["VR-0045", "VR-0038", "VR-0014"])
        self.assertIn("semente: 2027", telas[1])
        recusa = "BLOQUEADO: semente deve ser um inteiro maior ou igual a 0"
        self.assertEqual(resultados(saida), ["ACEITO", recusa, recusa, recusa])
        self.assertIn("semente: 2027", telas[-1])

    # C234: a ajuda lista os comandos e os campos do critério, sem entregar a resposta
    def test_c234(self):
        saida = jogar("1", "ajuda")
        ajuda = saida[saida.index("Comandos da fase:"):]
        for comando in ("criterio", "algoritmo", "ordenar", "validar", "comparar",
                        "reembaralhar", "desfazer", "reiniciar", "estado", "voltar"):
            with self.subTest(comando=comando):
                self.assertRegex(ajuda, rf"(?m)^ +{comando}\b")
        for campo in ("id_registro", "zona", "secao", "opcao", "timestamp", "status"):
            with self.subTest(campo=campo):
                self.assertRegex(ajuda, rf"\b{campo}\b")
        self.assertNotRegex(ajuda, r"zona, ?secao, ?timestamp")

    # C235: voltar e entrar de novo retoma a partida
    def test_c235(self):
        saida = jogar("1", "algoritmo merge", "criterio zona", "ordenar", "voltar", "1")
        antes, depois = telas_da_fase(saida)[-2:]
        self.assertEqual(vetor(depois), vetor(antes))
        self.assertNotEqual(vetor(depois), ORDEM_REGV05)
        self.assertRegex(depois, r"(?m)^critério: zona$")
        self.assertRegex(depois, r"(?m)^algoritmo: merge$")

    # C236: arquivo que não carrega mostra o motivo e volta ao menu
    def test_c236(self):
        texto = ARQUIVO.read_text(encoding="utf-8").rstrip("\n")
        texto += "\nVR-0081,03,014,OPC-2,18:42:10,PENDENTE\n"
        with arquivo_csv(texto) as caminho:
            saida = jogar("1", "1", "0", fase1=Fase1(caminho))
        self.assertEqual(saida.count("id VR-0081 repetido"), 2)
        self.assertEqual(saida.count("URNA LÓGICA — modo texto"), 3)
        self.assertNotIn("Traceback", saida)
        self.assertNotIn(TITULO, saida)
        self.assertNotIn(MENSAGENS["abertura"], saida)


if __name__ == "__main__":
    unittest.main()
