"""Leitura dos documentos que os testes conferem: notas de tarefa e registro de IAG."""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "docs" / "uso_iag.md"
NOTAS = RAIZ / "docs" / "notas"
COLUNAS = [
    "#",
    "Ferramenta e data",
    "Objetivo do prompt",
    "Trecho/ideia aproveitada",
    "Alterações feitas por você",
    "Como foi validado",
]
TITULO_APRESENTACAO = "## Para explicar na apresentação"


def linhas_da_tabela(texto):
    """Linhas da tabela em Markdown, cada uma como lista de células; a primeira é o cabeçalho."""
    linhas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha.startswith("|"):
            continue
        corpo = linha[1:-1] if linha.endswith("|") else linha[1:]
        celulas = [celula.strip() for celula in re.split(r"(?<!\\)\|", corpo)]
        if not all(re.fullmatch(r":?-+:?", celula) for celula in celulas):
            linhas.append(celulas)
    return linhas


def linhas_da_tarefa(tarefa):
    """Linhas do registro cujo objetivo começa pela tarefa, como em "T00 (S1): ..."."""
    dados = linhas_da_tabela(REGISTRO.read_text(encoding="utf-8"))[1:]
    return [linha for linha in dados if len(linha) > 2 and re.match(rf"{tarefa}\b", linha[2])]


def secao_apresentacao(texto):
    """Conteúdo da seção "## Para explicar na apresentação", ou None se ela não existe."""
    titulo = re.escape(TITULO_APRESENTACAO)
    achado = re.search(rf"(?ms)^{titulo}[ \t]*\n(.*?)(?=^## |\Z)", texto)
    return achado.group(1) if achado else None
