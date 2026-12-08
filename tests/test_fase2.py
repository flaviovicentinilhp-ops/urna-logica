"""T07 (S19): a Fase 2 jogada na sessão e no terminal, até o Selo 2."""

import ast
import io
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.apoio_cli import rodar
from tests.apoio_codigo import texto_do_modulo
from tests.apoio_custodia import (ALVO, EVIDENCIAS, PARTIDA_COM_DESFAZER, SOLUCAO,
                                  SOLUCAO_ALTERNATIVA, TRANSFERENCIAS, acao, caminhos_alcancaveis,
                                  retrato)
from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao
from urna_logica.algoritmos.busca import bfs
from urna_logica.dominio.fase2 import carregar_custodia
from urna_logica.dominio.progresso import Progresso
from urna_logica.dominio.sessao import Resposta, SessaoManual
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.interface import cli, telas

TITULO = "FASE 2 · A CENTRAL DE TRIAGEM"
EP = RAIZ / "outputs" / "oraculo" / "ep.txt"
INICIAL = (list(EVIDENCIAS), [], [], [])
FINAL = ([], [], list(ALVO), ["E3", "E5"])
ACEITO = Resposta("ACEITO", None, None)
NADA = Resposta("BLOQUEADO", "nada a desfazer", None)
CONCLUIDA = Resposta("BLOQUEADO", "fase concluída", None)
COMANDOS = ("consultar", "aceitar", "guardar", "retirar", "arquivar", "dica", "desfazer",
            "reiniciar", "estado", "ajuda", "voltar")
PREFIXOS_DA_TELA = ("Fila:", "Pilha temporária", "Custódia:", "Arquivo:", "esperada:",
                    "Últimas ações:")


def bloqueado(motivo):
    return Resposta("BLOQUEADO", motivo, None)


def progresso_com(*selos):
    progresso = Progresso()
    for selo in selos:
        progresso.conceder(selo)
    return progresso


def sessao(*tipos, progresso=None):
    """Partida da Fase 2 depois das jogadas, conferindo que cada uma é aceita."""
    partida = SessaoManual(carregar_custodia(), progresso)
    for tipo in tipos:
        resposta = partida.jogar(acao(tipo))
        assert resposta.resultado != "BLOQUEADO", (tipo, resposta)
    return partida


def tudo(partida):
    """O que não pode mudar numa recusa: estruturas, histórico e se a fase acabou."""
    return retrato(partida.estado), list(partida.historico.iterar()), partida.concluida


def no_terminal(*linhas, progresso=None):
    """Roda o modo texto, em Jogar, com estas linhas digitadas e devolve o que apareceu."""
    entrada = io.StringIO("".join(f"{linha}\n" for linha in ("1", *linhas)))
    saida = io.StringIO()
    with mock.patch("sys.stdin", entrada), redirect_stdout(saida):
        codigo = cli.modo_texto(progresso=progresso)
    assert codigo == 0, codigo
    return saida.getvalue()


def respostas(*comandos, progresso=None):
    """O que cada comando mostrou, dentro da Fase 2."""
    saida = no_terminal("2", *comandos, "voltar", "0", progresso=progresso)
    return saida.split("> ")[1:len(comandos) + 1]


def linha(tela, prefixo):
    """A única linha da tela que começa com o prefixo."""
    achadas = [item for item in tela.splitlines() if item.startswith(prefixo)]
    assert len(achadas) == 1, (prefixo, tela)
    return achadas[0]


def pilha_da_tela(tela):
    """(cabeçalho, itens) do bloco da pilha: as linhas recuadas depois dele."""
    linhas = tela.splitlines()
    inicio = next(i for i, item in enumerate(linhas) if item.startswith("Pilha temporária"))
    itens = []
    for item in linhas[inicio + 1:]:
        if not item.startswith(" "):
            break
        itens.append(item.strip())
    return linhas[inicio], itens


class TestFase2(unittest.TestCase):
    # C289: a opção 2 mostra a abertura do EP e logo depois o estado inicial
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c289(self):
        processo = rodar("--texto", entrada="1\n2\nvoltar\n0\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(processo.stderr, "")
        self.assertIn("  2  Fase 2 — A Central de Triagem", processo.stdout.splitlines())
        if not (RAIZ / "outputs" / "oraculo" / "ep.txt").exists():
            self.skipTest("o enunciado do EP não é distribuído neste repositório")
        abertura = "\n".join(EP.read_text(encoding="utf-8").split("\n")[290:293])
        self.assertTrue(abertura.startswith("Os registros foram organizados."), abertura)
        self.assertIn(abertura, processo.stdout)
        depois = processo.stdout.split(abertura, 1)[1].lstrip("\n")
        self.assertTrue(depois.startswith(TITULO), depois[:200])
        self.assertEqual(linha(depois.split("> ")[0], "Fila:"),
                         "Fila: frente → [E1 E2 E3 E4 E5 E6] ← fim")

    # C290: os 11 comandos valem em qualquer caixa e a ajuda lista um por linha
    def test_c290(self):
        saida = no_terminal("2", *[comando.upper() for comando in COMANDOS], "0")
        self.assertNotIn("comando desconhecido", saida)
        self.assertNotIn("opção inválida", saida)
        ajuda = respostas("ajuda")[0]
        primeiras = [item.split()[0] for item in ajuda.splitlines() if item.startswith("  ")]
        self.assertEqual(primeiras, list(COMANDOS))
        self.assertEqual(respostas("GUARDAR"), respostas("guardar"))
        self.assertIn("comando desconhecido: pular", no_terminal("2", "pular", "voltar", "0"))

    # C291: a recusa diz BLOQUEADO com o motivo do domínio e não muda nada
    def test_c291(self):
        casos = (
            ((), "ACEITAR", "E1 não é a próxima da cadeia (esperada: E2)"),
            (("GUARDAR", "ACEITAR", "GUARDAR"), "RETIRAR", "topo E3 não é a esperada (E4)"),
        )
        for antes, tipo, motivo in casos:
            with self.subTest(tipo=tipo):
                partida = sessao(*antes)
                retratado = tudo(partida)
                self.assertEqual(partida.jogar(acao(tipo)), bloqueado(motivo))
                self.assertEqual(tudo(partida), retratado)
                comandos = [passo.lower() for passo in (*antes, tipo, "estado")]
                *_, recusa, estado = respostas(*comandos)
                self.assertIn(f"Resultado: BLOQUEADO: {motivo}", recusa.splitlines())
                self.assertEqual(linha(recusa, "Fila:"), linha(estado, "Fila:"))
                self.assertEqual(linha(recusa, "Últimas ações:"), linha(estado, "Últimas ações:"))

    # C292: o desfazer da sessão entrega o registro do topo da pilha à Fase 2
    def test_c292(self):
        partida = sessao("GUARDAR", "ACEITAR", "ARQUIVAR")
        self.assertEqual(partida.historico.tamanho(), 3)
        self.assertEqual(partida.historico.topo(), ("ARQUIVAR", "E3", "fila", "arquivo"))
        self.assertFalse(any(hasattr(partida.estado, nome) for nome in ("historico", "registros")))
        for _ in range(3):
            self.assertEqual(partida.desfazer(), ACEITO)
        self.assertTrue(partida.historico.vazia())
        self.assertEqual(retrato(partida.estado), INICIAL)

    # C293: pela sessão, os pares válidos voltam ao desfazer e os recusados não mudam nada
    def test_c293(self):
        # Os 2 pares que vencem a fase não voltam: depois do OBJETIVO o desfazer é recusado
        # (AD-014, critério 296), e o teste confere essa recusa.
        validos = recusados = vitorias = 0
        for caminho in caminhos_alcancaveis(carregar_custodia()):
            for tipo in TRANSFERENCIAS:
                partida = sessao(*caminho)
                antes = tudo(partida)
                resposta = partida.jogar(acao(tipo))
                if resposta.resultado == "BLOQUEADO":
                    recusados += 1
                    self.assertEqual(tudo(partida), antes, (caminho, tipo))
                    continue
                validos += 1
                if resposta.resultado == "OBJETIVO":
                    vitorias += 1
                    depois = tudo(partida)
                    self.assertEqual(partida.desfazer(), CONCLUIDA)
                    self.assertEqual(tudo(partida), depois)
                else:
                    self.assertEqual(partida.desfazer(), ACEITO)
                    self.assertEqual(tudo(partida), antes, (caminho, tipo))
        self.assertEqual((validos, recusados, vitorias), (40, 88, 2))

    # C294: sem histórico, desfazer responde "nada a desfazer" sem erro
    def test_c294(self):
        partida = sessao()
        self.assertEqual(partida.desfazer(), NADA)
        self.assertEqual(retrato(partida.estado), INICIAL)
        partida = sessao("GUARDAR")
        self.assertEqual(partida.desfazer(), ACEITO)
        self.assertEqual(partida.desfazer(), NADA)
        self.assertEqual(retrato(partida.estado), INICIAL)
        saida = respostas("guardar", "desfazer", "desfazer")
        self.assertIn("Resultado: BLOQUEADO: nada a desfazer", saida[2].splitlines())

    # C295: a 7ª jogada dá OBJETIVO, o Selo 2 e as estruturas finais na tela
    def test_c295(self):
        for solucao in (SOLUCAO, SOLUCAO_ALTERNATIVA):
            with self.subTest(solucao=solucao):
                progresso = progresso_com(1, 3)
                partida = sessao(*solucao[:-1], progresso=progresso)
                self.assertEqual(progresso.selos, [1, 3])
                self.assertEqual(partida.jogar(acao(solucao[-1])), Resposta("OBJETIVO", None, None))
                self.assertEqual(progresso.selos, [1, 2, 3])
                self.assertEqual(retrato(partida.estado), FINAL)
        progresso = progresso_com(1, 3)
        final = respostas(*[tipo.lower() for tipo in SOLUCAO], progresso=progresso)[-1]
        self.assertEqual(progresso.selos, [1, 2, 3])
        self.assertIn("Resultado: OBJETIVO", final.splitlines())
        self.assertIn("[1✓][2✓][3✓][4 ][5 ]", final)
        self.assertEqual(linha(final, "Fila:"), "Fila: frente → [] ← fim")
        self.assertEqual(pilha_da_tela(final)[1], ["vazia"])
        self.assertIn("E2 ⇄ E4 ⇄ E1 ⇄ E6", linha(final, "Custódia:"))
        self.assertEqual(linha(final, "Arquivo:"), "Arquivo: E3, E5")

    # C296: concluída, a fase recusa jogada e desfazer, mas consulta e reinício continuam
    def test_c296(self):
        progresso = Progresso()
        partida = sessao(*SOLUCAO, progresso=progresso)
        antes = tudo(partida), list(progresso.selos), partida.estado.confirmacao()
        for tipo in TRANSFERENCIAS:
            self.assertEqual(partida.jogar(acao(tipo)), CONCLUIDA)
        self.assertEqual(partida.desfazer(), CONCLUIDA)
        self.assertEqual((tudo(partida), list(progresso.selos), partida.estado.confirmacao()),
                         antes)
        comandos = [tipo.lower() for tipo in SOLUCAO] + [
            "aceitar", "desfazer", "estado", "consultar", "dica", "ajuda", "reiniciar"]
        saida = respostas(*comandos)[len(SOLUCAO):]
        aceitar, desfazer, estado, consultar, dica, ajuda, reiniciar = saida
        for recusa in (aceitar, desfazer):
            self.assertIn("Resultado: BLOQUEADO: fase concluída", recusa.splitlines())
        self.assertIn("E2 ⇄ E4 ⇄ E1 ⇄ E6", estado)
        self.assertIn("fila vazia", consultar)
        self.assertIn("há solução", dica)
        self.assertIn("reiniciar", ajuda)
        self.assertNotIn("BLOQUEADO", estado + consultar + dica + ajuda + reiniciar)
        self.assertEqual(linha(reiniciar, "Fila:"), "Fila: frente → [E1 E2 E3 E4 E5 E6] ← fim")

    # C297: reiniciar no meio volta ao começo sem tocar nos selos
    def test_c297(self):
        progresso = progresso_com(1, 3)
        partida = sessao("GUARDAR", "ACEITAR", progresso=progresso)
        self.assertEqual(partida.reiniciar(), ACEITO)
        self.assertEqual(retrato(partida.estado), INICIAL)
        self.assertTrue(partida.historico.vazia())
        self.assertEqual(progresso.selos, [1, 3])
        estado = partida.estado
        self.assertEqual((estado.insercoes_lista, estado.remocoes_lista, estado.devolucoes_frente),
                         (0, 0, 0))
        final = respostas("guardar", "aceitar", "reiniciar", progresso=progresso_com(1, 3))[-1]
        self.assertIn("[1✓][2 ][3✓][4 ][5 ]", final)
        self.assertEqual(linha(final, "Últimas ações:"), "Últimas ações: nenhuma")

    # C298: depois da vitória, reiniciar mantém o Selo 2 e zera a confirmação
    def test_c298(self):
        progresso = Progresso()
        partida = sessao(*SOLUCAO, progresso=progresso)
        self.assertIsNotNone(partida.estado.confirmacao())
        partida.reiniciar()
        self.assertEqual(progresso.selos, [2])
        self.assertFalse(partida.concluida)
        self.assertEqual(retrato(partida.estado), INICIAL)
        self.assertIsNone(partida.estado.confirmacao())
        for tipo in SOLUCAO:
            self.assertNotEqual(partida.jogar(acao(tipo)).resultado, "BLOQUEADO")
        self.assertIsNotNone(partida.estado.confirmacao())

    # C299: só a partida da Fase 2 dá o Selo 2; a dica e o solver, não
    def test_c299(self):
        progresso = progresso_com(1)
        fase = carregar_custodia()
        fase.dica(fase.estado_inicial())
        self.assertTrue(bfs(fase)["sucesso"])
        estado = fase.estado_inicial()
        for tipo in SOLUCAO:
            fase.aplicar(estado, acao(tipo))
        self.assertTrue(fase.objetivo(estado))
        self.assertEqual(progresso.selos, [1])
        importados = []
        for no in ast.walk(ast.parse(texto_do_modulo("dominio/fase2.py"))):
            if isinstance(no, ast.ImportFrom):
                importados += [f"{no.module}.{apelido.name}" for apelido in no.names]
            elif isinstance(no, ast.Import):
                importados += [apelido.name for apelido in no.names]
        self.assertTrue(importados)
        self.assertEqual([nome for nome in importados if "progresso" in nome.lower()], [])

    # C300: ficar sem jogada avisa na hora, depois das estruturas
    def test_c300(self):
        partida = sessao("GUARDAR", "GUARDAR")
        aviso = "sem jogadas: desfaça ou reinicie"
        self.assertEqual(partida.jogar(acao("GUARDAR")), Resposta("ACEITO", None, aviso))
        partida = sessao("GUARDAR", "ACEITAR")
        self.assertEqual(partida.jogar(acao("GUARDAR")), ACEITO)
        preso = respostas("guardar", "guardar", "guardar")[-1]
        self.assertIn(aviso, preso)
        self.assertLess(preso.index("Últimas ações:"), preso.index(aviso))
        self.assertNotIn(aviso, respostas("guardar", "aceitar", "guardar")[-1])

    # C301: a tela mostra as quatro estruturas, a esperada e as 5 últimas ações
    def test_c301(self):
        tela = respostas("guardar", "aceitar", "arquivar")[-1]
        self.assertEqual(linha(tela, "Fila:"), "Fila: frente → [E4 E5 E6] ← fim")
        cabecalho, itens = pilha_da_tela(tela)
        self.assertIn("capacidade 3", cabecalho)
        self.assertEqual(len(itens), 1)
        self.assertTrue(itens[0].startswith("E1") and "topo" in itens[0], itens)
        custodia = linha(tela, "Custódia:")
        self.assertIn("E2", custodia)
        self.assertIn("início: E2", custodia)
        self.assertIn("fim: E2", custodia)
        self.assertEqual(linha(tela, "Arquivo:"), "Arquivo: E3")
        self.assertEqual(linha(tela, "esperada:"), "esperada: E4")
        self.assertEqual(linha(tela, "Últimas ações:"),
                         "Últimas ações: GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3)")

        tela = respostas("guardar", "aceitar", "arquivar", "aceitar", "retirar", "arquivar")[-1]
        self.assertEqual(
            linha(tela, "Últimas ações:"),
            "Últimas ações: ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), RETIRAR(E1), ARQUIVAR(E5)")
        custodia = linha(tela, "Custódia:")
        self.assertIn("E2 ⇄ E4 ⇄ E1", custodia)
        self.assertIn("início: E2", custodia)
        self.assertIn("fim: E1", custodia)
        self.assertEqual(linha(tela, "Arquivo:"), "Arquivo: E3, E5")

        itens = pilha_da_tela(respostas("guardar", "aceitar", "guardar")[-1])[1]
        self.assertEqual([item.split()[0] for item in itens], ["E3", "E1"])
        self.assertIn("topo", itens[0])
        self.assertNotIn("topo", itens[1])

        inicial = respostas("estado")[0]
        self.assertEqual(pilha_da_tela(inicial)[1], ["vazia"])
        self.assertEqual(linha(inicial, "Custódia:"), "Custódia: vazia")
        self.assertEqual(linha(inicial, "Arquivo:"), "Arquivo: vazio")
        final = respostas(*[tipo.lower() for tipo in SOLUCAO])[-1]
        self.assertEqual(linha(final, "Fila:"), "Fila: frente → [] ← fim")
        self.assertEqual(linha(final, "esperada:"), "esperada: nenhuma (cadeia completa)")

        # A tela volta depois de jogar, desfazer, reiniciar e estado.
        for saida in respostas("guardar", "desfazer", "reiniciar", "estado"):
            self.assertIn(TITULO, saida)
            for prefixo in PREFIXOS_DA_TELA:
                linha(saida, prefixo)

    # C302: consultar mostra o que há sem mudar nada e nunca é bloqueado
    def test_c302(self):
        consulta, estado = respostas("consultar", "estado")
        self.assertIn("frente da fila: E1", consulta)
        self.assertIn("topo da pilha: pilha vazia", consulta)
        self.assertIn("custódia: vazia", consulta)
        self.assertIn("arquivo: vazio", consulta)
        self.assertIn("esperada: E2", consulta)
        self.assertNotIn("BLOQUEADO", consulta)
        self.assertEqual(linha(estado, "Últimas ações:"), "Últimas ações: nenhuma")
        self.assertEqual(linha(estado, "Fila:"), "Fila: frente → [E1 E2 E3 E4 E5 E6] ← fim")
        comandos = [tipo.lower() for tipo in SOLUCAO[:-1]] + ["consultar"]
        self.assertIn("frente da fila: E6", respostas(*comandos)[-1])
        comandos = ["guardar", "aceitar", "guardar", "aceitar", "arquivar", "guardar",
                    "consultar"]
        vazia = respostas(*comandos)[-1]
        self.assertIn("frente da fila: fila vazia", vazia)
        self.assertIn("topo da pilha: E6", vazia)
        self.assertNotIn("BLOQUEADO", vazia)

    # C303: a dica no terminal responde e não entra no histórico
    def test_c303(self):
        comandos = ("guardar", "aceitar", "guardar", "dica", "desfazer", "dica", "estado")
        saida = respostas(*comandos)
        self.assertEqual(saida[3].strip(), "Dica: sem saída")
        self.assertEqual(saida[5].strip(), "Dica: há solução")
        self.assertEqual(linha(saida[6], "Últimas ações:"),
                         "Últimas ações: GUARDAR(E1), ACEITAR(E2)")

    # C304: a rota da BFS, jogada na sessão, é aceita até o OBJETIVO
    def test_c304(self):
        resultado = bfs(carregar_custodia())
        partida = sessao()
        respondidas = [partida.jogar(jogada).resultado for jogada in resultado["acoes"]]
        self.assertEqual(respondidas, ["ACEITO"] * 6 + ["OBJETIVO"])

    # C305: o domínio e a tela usam as operações da lista dupla que o EP pede
    def test_c305(self):
        partida = sessao()
        estado = partida.estado
        metodos = ("inserir_fim", "remover_fim", "buscar", "iterar", "primeiro", "ultimo")
        chamadas = {nome: 0 for nome in metodos}

        def espiao(nome, original):
            def chamar(lista, *argumentos):
                if lista is estado.lista or lista is estado.arquivo:
                    chamadas[nome] += 1
                return original(lista, *argumentos)
            return chamar

        with mock.patch.multiple(ListaDupla, **{
                nome: espiao(nome, getattr(ListaDupla, nome)) for nome in metodos}):
            for passo in PARTIDA_COM_DESFAZER:
                if passo == "desfazer":
                    partida.desfazer()
                else:
                    partida.jogar(acao(passo))
                telas.tela_custodia(partida, [])
        self.assertTrue(partida.concluida)
        for nome in metodos:
            with self.subTest(metodo=nome):
                self.assertGreater(chamadas[nome], 0)
        self.assertEqual(chamadas["remover_fim"], 2)

    # C306: a nota de T07 e a linha do registro de IAG
    def test_c306(self):
        secao = secao_apresentacao((NOTAS / "T07.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("operação inversa", "lista duplamente ligada", "O(1)",
                        "urna_logica/dominio/fase2.py", "Fase2.aplicar", "Fase2.desfazer",
                        "- Ideia:", "- Complexidade:", "- Onde está:"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto.lower(), secao.lower())
        linhas = linhas_da_tarefa("T07")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T07")
        for item in linhas:
            self.assertEqual(len(item), 6, item)
            self.assertTrue(item[0].isdigit() and all(item), item)

    # C307: os casos do EP §6.4 no nível da fase
    def test_c307(self):
        with self.subTest(caso="vazia"):
            self.assertEqual(sessao().jogar(acao("RETIRAR")), bloqueado("pilha vazia"))
            vazia = sessao("GUARDAR", "ACEITAR", "GUARDAR", "ACEITAR", "ARQUIVAR", "GUARDAR")
            self.assertTrue(vazia.estado.fila.vazia())
            self.assertEqual(vazia.jogar(acao("ACEITAR")), bloqueado("fila vazia"))
            self.assertEqual(sessao().desfazer(), NADA)
        with self.subTest(caso="um elemento"):
            partida = sessao(*SOLUCAO[:5])
            self.assertEqual(partida.estado.pilha.tamanho(), 1)
            self.assertEqual(partida.jogar(acao(SOLUCAO[5])), ACEITO)
            self.assertTrue(partida.estado.pilha.vazia())
            self.assertEqual(partida.estado.fila.tamanho(), 1)
            self.assertEqual(partida.jogar(acao(SOLUCAO[6])).resultado, "OBJETIVO")
            self.assertTrue(partida.estado.fila.vazia())
        with self.subTest(caso="vários elementos"):
            cheia = sessao("GUARDAR", "GUARDAR", "GUARDAR")
            self.assertEqual(cheia.estado.pilha.tamanho(), 3)
            self.assertEqual(cheia.jogar(acao("GUARDAR")),
                             bloqueado("pilha temporária cheia (capacidade 3)"))
            errado = sessao("GUARDAR", "ACEITAR", "GUARDAR")
            self.assertEqual(errado.jogar(acao("RETIRAR")),
                             bloqueado("topo E3 não é a esperada (E4)"))
        with self.subTest(caso="remoção do início e do fim"):
            partida = sessao("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR")
            self.assertEqual(retrato(partida.estado)[0], ["E5", "E6"])  # saíram pela frente
            self.assertEqual(partida.desfazer(), ACEITO)
            self.assertEqual(retrato(partida.estado)[2], ["E2"])  # a E4 saiu do fim
            self.assertEqual(partida.estado.fila.frente(), "E4")
        with self.subTest(caso="tentativas inválidas"):
            partida = sessao()
            for tipo, motivo in (("ACEITAR", "E1 não é a próxima da cadeia (esperada: E2)"),
                                 ("ARQUIVAR", "E1 pertence à cadeia; não pode ser arquivada"),
                                 ("RETIRAR", "pilha vazia"),
                                 ("PULAR", "ação desconhecida: PULAR")):
                antes = tudo(partida)
                self.assertEqual(partida.jogar(acao(tipo)), bloqueado(motivo))
                self.assertEqual(tudo(partida), antes)


if __name__ == "__main__":
    unittest.main()
