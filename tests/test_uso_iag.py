"""T13: o registro de uso de IAG (EP §14.4) e as notas de tarefa."""

import re
import unittest

from tests.apoio_docs import (COLUNAS, NOTAS, REGISTRO, TITULO_APRESENTACAO, linhas_da_tabela,
                              secao_apresentacao)

ITENS = ("- Ideia:", "- Complexidade:", "- Onde está:")
LINHAS_MINIMAS = 5
# Tarefas já integradas; as próximas são cobertas pelas notas e linhas que o teste encontrar.
JA_INTEGRADAS = ("T00", "T01", "T13")


def problemas_da_tabela(texto):
    """As seis colunas na ordem, seis células em cada linha e ao menos 5 linhas de dados."""
    linhas = linhas_da_tabela(texto)
    if not linhas or linhas[0] != COLUNAS:
        return [f"o cabeçalho não é {COLUNAS}"]
    dados = linhas[1:]
    problemas = [f"linha {numero}: {len(linha)} células em vez de {len(COLUNAS)}"
                 for numero, linha in enumerate(dados, 1) if len(linha) != len(COLUNAS)]
    if len(dados) < LINHAS_MINIMAS:
        problemas.append(f"só {len(dados)} linhas de dados")
    return problemas


def problemas_da_nota(tarefa, nota, dados):
    """A seção de apresentação com os três itens e uma linha do registro que cite a tarefa."""
    problemas = []
    secao = secao_apresentacao(nota)
    if secao is None:
        problemas.append(f"{tarefa}: sem a seção {TITULO_APRESENTACAO}")
    else:
        problemas += [f"{tarefa}: sem o item {item}" for item in ITENS
                      if not re.search(rf"(?m)^{re.escape(item)}", secao)]
    if not any(re.search(rf"\b{tarefa}\b", " ".join(linha)) for linha in dados):
        problemas.append(f"{tarefa}: nenhuma linha de docs/uso_iag.md a cita")
    return problemas


def dados_do_registro():
    return linhas_da_tabela(REGISTRO.read_text(encoding="utf-8"))[1:]


class TestUsoIag(unittest.TestCase):
    # C36: as seis colunas do EP §14.4, em ordem, e ao menos 5 linhas
    def test_c036(self):
        cabecalho = "| " + " | ".join(COLUNAS) + " |\n|---|---|---|---|---|---|\n"
        linha = "| 1 | a | b | c | d | e |\n"
        certa = cabecalho + linha * 5
        with self.subTest(caso="tabela certa"):
            self.assertEqual(problemas_da_tabela(certa), [])
        erradas = {
            "linha com 5 células": certa + "| 6 | a | b | c | d |\n",
            "colunas fora de ordem": certa.replace("| # | Ferramenta e data |",
                                                   "| Ferramenta e data | # |"),
            "só 4 linhas": cabecalho + linha * 4,
        }
        for caso, texto in erradas.items():
            with self.subTest(caso=caso):
                self.assertEqual(len(problemas_da_tabela(texto)), 1)
        with self.subTest(caso="docs/uso_iag.md"):
            self.assertEqual(problemas_da_tabela(REGISTRO.read_text(encoding="utf-8")), [])

    # C37: as duas primeiras linhas são as análises que geraram o contexto
    def test_c037(self):
        por_numero = {linha[0]: linha for linha in dados_do_registro()}
        esperado = {
            "1": ("Codex, 06/12/2026", "contexto-urna/"),
            "2": ("Claude Code, 06/12/2026", "outputs/contexto-final/"),
        }
        for numero, (ferramenta, pasta) in esperado.items():
            with self.subTest(linha=numero):
                self.assertIn(ferramenta, por_numero[numero][1])
                self.assertIn(pasta, " ".join(por_numero[numero]))

    # C38: toda tarefa tem nota completa e linha no registro
    def test_c038(self):
        registro = [["1", "x", "T90: tarefa de exemplo", "x", "x", "x"]]
        certa = f"# T90\n\n{TITULO_APRESENTACAO}\n\n- Ideia: a\n- Complexidade: b\n- Onde está: c\n"
        with self.subTest(caso="nota certa"):
            self.assertEqual(problemas_da_nota("T90", certa, registro), [])
        erradas = {
            "sem a seção": ("T90", certa.replace(TITULO_APRESENTACAO, "## Outra")),
            "sem Ideia": ("T90", certa.replace("- Ideia: a\n", "")),
            "sem Complexidade": ("T90", certa.replace("- Complexidade: b\n", "")),
            "sem Onde está": ("T90", certa.replace("- Onde está: c\n", "")),
            "item fora da seção": ("T90", "- Ideia: a\n" + certa.replace("- Ideia: a\n", "")),
            "sem linha no registro": ("T91", certa),
        }
        for caso, (tarefa, nota) in erradas.items():
            with self.subTest(caso=caso):
                self.assertEqual(len(problemas_da_nota(tarefa, nota, registro)), 1)

        dados = dados_do_registro()
        notas = {arquivo.stem: arquivo for arquivo in NOTAS.glob("T*.md")}
        for tarefa in JA_INTEGRADAS:
            with self.subTest(tarefa=tarefa):
                self.assertIn(tarefa, notas)
        for linha in dados:  # linha de tarefa ("T00 (S1): ...") sem a nota dela também reprova
            tarefa = re.match(r"T\d+", linha[2])
            if tarefa:
                with self.subTest(linha=linha[0]):
                    self.assertIn(tarefa.group(), notas)
        for tarefa, arquivo in sorted(notas.items()):
            with self.subTest(nota=arquivo.name):
                nota = arquivo.read_text(encoding="utf-8")
                self.assertEqual(problemas_da_nota(tarefa, nota, dados), [])


if __name__ == "__main__":
    unittest.main()
