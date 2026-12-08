"""Revisão de jogabilidade: o que um jogador novo encontra no terminal e não pode travá-lo."""

import os
import re
import unittest
from pathlib import Path

from tests.apoio_cli import pasta_de_trabalho, rodar
from tests.test_mapa import mover
from urna_logica.dominio.fase4 import Fase4
from urna_logica.dominio.instrucoes import instrucoes
from urna_logica.dominio.mapa import carregar_cenario
from urna_logica.dominio.progresso import Progresso, nomes_salvos
from urna_logica.dominio.sessao import SessaoManual
from urna_logica.interface import cli, telas


def tela_depois(cenario, destinos, progresso=None):
    """A tela da Fase 3 depois de jogar os destinos, um a um, no cenário."""
    partida = SessaoManual(carregar_cenario(cenario), progresso)
    resposta = None
    for destino in destinos:
        resposta = partida.jogar(mover(destino))
    return partida, telas.tela_mapa(partida, () if progresso is None else progresso.selos,
                                    resposta)


class TestConclusaoDoMapa(unittest.TestCase):
    # Chegar a F num mapa de treino não dá selo: a tela diz isso e aponta o mapa que dá.
    def test_treino_avisa_que_o_selo_3_e_de_s2(self):
        for cenario, destinos in (("s0", "BDBF"), ("s1", "BDF")):
            with self.subTest(cenario=cenario):
                progresso = Progresso()
                partida, tela = tela_depois(cenario, destinos, progresso)
                self.assertTrue(partida.concluida)
                self.assertEqual(progresso.selos, [])
                self.assertIn("mapa de treino", tela)
                self.assertIn("o Selo 3 vem do mapa S2", tela)
                self.assertNotIn("Selo 3 recuperado", tela)

    # Chegar a F em S2 dá o selo 3, e a tela o anuncia como nas outras fases.
    def test_s2_anuncia_o_selo_3(self):
        progresso = Progresso()
        partida, tela = tela_depois("s2", "HABDF", progresso)
        self.assertTrue(partida.concluida)
        self.assertEqual(progresso.selos, [3])
        self.assertIn("Trilha reconstruída. Selo 3 recuperado.", tela)
        self.assertNotIn("mapa de treino", tela)

    # As Instruções da Fase 3 avisam antes de jogar qual mapa dá o selo.
    def test_instrucoes_dizem_qual_mapa_da_o_selo(self):
        texto = telas.texto_instrucoes_da_fase(3)
        self.assertIn("S0 e S1 são treino", texto)
        self.assertIn("o Selo 3 vem do mapa S2", texto)
        self.assertNotIn("<selo>", texto)


def respostas(saida):
    """O que vem depois de "Resultado:" em cada tela, na ordem."""
    return re.findall(r"(?m)^Resultado: (.*)$", saida)


class TestComandosComoOJogadorDigita(unittest.TestCase):
    """Maiúsculas e acentos não podem virar "comando desconhecido": a tela escreve "critério"."""

    # Fase 1: o comando, os campos e o algoritmo valem em qualquer caixa e com acento.
    def test_fase1_aceita_maiusculas_e_acentos(self):
        self.assertEqual(cli._acao_do_arquivo("Critério Zona, Seção, Timestamp"),
                         {"tipo": "ESCOLHER_CRITERIO", "campos": ["zona", "secao", "timestamp"]})
        self.assertEqual(cli._acao_do_arquivo("ALGORITMO Merge"),
                         {"tipo": "ESCOLHER_ALGORITMO", "algoritmo": "merge"})
        self.assertEqual(cli._acao_do_arquivo("Validar"), {"tipo": "VALIDAR"})
        # Um campo que não existe continua recusado pelas regras, já em minúsculas.
        self.assertEqual(cli._acao_do_arquivo("criterio Hora"),
                         {"tipo": "ESCOLHER_CRITERIO", "campos": ["hora"]})

    # Fase 5: o lote pelo nome, sem acento e em qualquer caixa.
    def test_fase5_aceita_o_lote_sem_acento(self):
        lotes = ["Verídia-Centro", "Verídia-Norte"]
        for digitado in ("veridia-centro", "VERÍDIA-CENTRO", "Verídia-Centro", "1"):
            with self.subTest(digitado=digitado):
                self.assertEqual(cli._lote_digitado(digitado, lotes), "Verídia-Centro")
        self.assertEqual(cli._lote_digitado("Verídia-Sul", lotes), "Verídia-Sul")

    # No terminal, a Fase 1 inteira com o que a tela mostra escrito com acento e maiúscula.
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_terminal_com_acentos_e_maiusculas(self):
        entrada = ("1\n1\nCritério Zona, Seção, Timestamp\nAlgoritmo Merge\nOrdenar\nValidar\n"
                   "voltar\n4\nPróximo\nDiferente\nQual 2\nPróximo\nRelatório\nvoltar\n0\n0\n")
        processo = rodar("--texto", entrada=entrada)
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertNotIn("comando desconhecido", processo.stdout)
        self.assertEqual(respostas(processo.stdout), [
            "ACEITO", "ACEITO", "ACEITO", "OBJETIVO",
            "BLOQUEADO: responda o par atual primeiro", "ACEITO", "ACEITO", "ACEITO"])
        self.assertIn("Relatório da Fase 4", processo.stdout)



def acao_digitada(numero, linha):
    """A ação que o terminal monta da linha, com o leitor de comandos da fase `numero`."""
    if numero == 1:
        return cli._acao_do_arquivo(linha)
    if numero == 2:
        comando = cli._normalizar(linha)
        return {"tipo": comando.upper()} if comando in cli.TRANSFERENCIAS_NO_TEXTO else None
    if numero == 3:
        return {"tipo": "MOVER", "destino": cli._destino(linha.split(), carregar_cenario("s0"))}
    if numero == 4:
        return cli.ACOES_DO_COFRE.get(cli._normalizar(linha))
    return cli._acao_da_auditoria(linha, ["Verídia-Centro", "Verídia-Norte"],
                                  carregar_cenario("s3"))


class TestExemploDasInstrucoes(unittest.TestCase):
    # O exemplo das Instruções mostra o que se digita, e o terminal lê de volta a mesma ação.
    def test_exemplo_mostra_os_comandos_do_terminal(self):
        for numero in range(1, 6):
            texto = telas.texto_instrucoes_da_fase(numero)
            exemplo = texto.split("jogado numa partida à parte:\n")[1].splitlines()
            acoes = instrucoes(numero)["exemplo"]["acoes"]
            self.assertEqual(len(exemplo), len(acoes))
            for linha, acao in zip(exemplo, acoes):
                with self.subTest(fase=numero, linha=linha):
                    digitado = linha[2:].split(" → ")[0]
                    self.assertEqual(acao_digitada(numero, digitado), acao)
                    self.assertNotIn("_", digitado)  # nada de ESCOLHER_CRITERIO na tela
        texto = telas.texto_instrucoes_da_fase(1)
        self.assertIn("- criterio zona → aceito", texto)
        self.assertIn("- algoritmo merge → aceito", texto)
        self.assertIn("- lote Verídia-Centro → aceito", telas.texto_instrucoes_da_fase(5))
        self.assertIn("- parte b → aceito", telas.texto_instrucoes_da_fase(4))



class TestAjudaDaLinhaDeComando(unittest.TestCase):
    # Quem tenta --help ou -h recebe o uso, como com --ajuda, e não "comando desconhecido".
    def test_help_e_h_mostram_o_uso(self):
        for opcao in ("--ajuda", "--help", "-h"):
            with self.subTest(opcao=opcao):
                processo = rodar(opcao)
                self.assertEqual(processo.returncode, 0, processo.stderr)
                self.assertTrue(processo.stdout.startswith("uso: python3 -m urna_logica"))
                self.assertIn("--texto", processo.stdout)
                self.assertEqual(processo.stderr, "")



class TestCarregarMostraOsNomes(unittest.TestCase):
    # Os nomes salvos, em ordem alfabética pelo Merge Sort; arquivo de outro nome não entra.
    def test_nomes_salvos_em_ordem(self):
        with pasta_de_trabalho() as pasta:
            self.assertEqual(nomes_salvos(), [])
            for nome in ("zeta", "alfa", "meio-2"):
                self.assertTrue(Progresso().salvar_como(nome)[0])
            (Path(pasta) / "progresso" / "Outro Nome.json").write_text("{}", encoding="utf-8")
            (Path(pasta) / "progresso" / "notas.txt").write_text("", encoding="utf-8")
            self.assertEqual(nomes_salvos(), ["alfa", "meio-2", "zeta"])

    # No terminal, carregar lista o que há para carregar antes de pedir o nome.
    def test_carregar_lista_os_salvos(self):
        with pasta_de_trabalho() as pasta:
            processo = rodar("--texto", entrada="1\nc\n\ns\npartida\nc\npartida\n0\n0\n",
                             pasta=pasta)
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertIn("Nenhum progresso salvo nesta pasta.", processo.stdout)
        self.assertIn("Progressos salvos: partida", processo.stdout)
        self.assertIn("progresso carregado de progresso/partida.json", processo.stdout)



def jogar_cofre(partida, comandos):
    """Joga os comandos do terminal da Fase 4 e devolve a tela depois do último."""
    resposta = None
    for comando in comandos:
        resposta = partida.jogar(cli.ACOES_DO_COFRE[comando])
    return telas.tela_cofre(partida, (), resposta)


PARTE_A = ["diferente", "qual 2", "proximo", "diferente", "qual 2", "proximo", "diferente",
           "proximo", "mesma", "proximo", "mesma", "proximo", "diferente"]
PARTE_B = ["parte b", *["inserir"] * 3, "ll", *["inserir"] * 3, "rr", *["inserir"] * 3, "lr",
           *["inserir"] * 3, "rl"]


class TestCofreApontaAParteQueFalta(unittest.TestCase):
    # Com os pares completos e as rotações não, a tela da Parte A manda para a Parte B.
    def test_parte_a_completa_aponta_a_parte_b(self):
        partida = SessaoManual(Fase4())
        antes = telas.tela_cofre(partida, ())
        self.assertNotIn("use parte b", antes)
        tela = jogar_cofre(partida, PARTE_A)
        self.assertFalse(partida.concluida)
        self.assertIn("Pares certos: 6 de 6", tela)
        self.assertIn("use parte b", tela)

    # Com as quatro rotações e pares faltando, a tela da Parte B manda de volta à Parte A.
    def test_rotacoes_completas_apontam_a_parte_a(self):
        partida = SessaoManual(Fase4())
        tela = jogar_cofre(partida, PARTE_B)
        self.assertFalse(partida.concluida)
        self.assertIn("Casos identificados: LL, RR, LR, RL", tela)
        self.assertIn("use parte a", tela)
        tela = jogar_cofre(partida, ["parte a", *PARTE_A])
        self.assertTrue(partida.concluida)
        self.assertNotIn("use parte", tela)


if __name__ == "__main__":
    unittest.main()
