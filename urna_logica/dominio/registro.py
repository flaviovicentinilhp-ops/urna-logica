"""Registros da urna (fictícios): o formato, as chaves de ordenação, a carga e o gerador.

A carga é tudo ou nada (DEC-14): a primeira linha fora do formato, ou o primeiro id repetido,
recusa o arquivo inteiro, com o motivo em `ErroCarga`. A Fase 5 usa o mesmo validador.
"""

import csv
import random
import re
from pathlib import Path
from typing import NamedTuple


class Registro(NamedTuple):
    """Um registro, imutável: seis textos de largura fixa (design §3.1, DEC-16).

    Com largura fixa e zeros à esquerda, a ordem dos textos é a ordem dos números e dos horários.
    """

    id_registro: str  # "VR-0081", único no arquivo
    zona: str  # "03"
    secao: str  # "014"
    opcao: str  # "OPC-1" a "OPC-5": um código, nunca um número de verdade
    timestamp: str  # "18:42:10"
    status: str  # PENDENTE, CONFERIDO ou DIVERGENTE


ARQUIVO_FASE1 = Path(__file__).resolve().parents[1] / "dados" / "registros_fase1.csv"
CABECALHO = ",".join(Registro._fields)
SITUACOES = ("PENDENTE", "CONFERIDO", "DIVERGENTE")
REGRA_AUDITORIA = ("zona", "secao", "timestamp")  # a ordem que a auditoria exige
CHAVE_TOTAL = REGRA_AUDITORIA + ("id_registro",)  # sem empates (DEC-10)

# Campo -> (o que o valor inteiro precisa casar, o formato mostrado na recusa).
FORMATOS = {
    "id_registro": (r"VR-[0-9]{4}", "VR- seguido de 4 algarismos"),
    "zona": (r"[0-9]{2}", "2 algarismos"),
    "secao": (r"[0-9]{3}", "3 algarismos"),
    "opcao": (r"OPC-[1-5]", "OPC-1 a OPC-5"),
    "timestamp": (r"([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]",
                  "HH:MM:SS de 00:00:00 a 23:59:59"),
    "status": ("|".join(SITUACOES), "PENDENTE, CONFERIDO ou DIVERGENTE"),
}


MENSAGENS = {"id_repetido": "id {id} repetido"}  # a Fase 5 mostra nas Instruções


class ErroCarga(ValueError):
    """O arquivo de registros foi recusado; a mensagem diz o motivo (porta P28)."""


class IdRepetido(ErroCarga):
    """A carga recusada por um id repetido (a Fase 5 tem manchete própria para isso)."""


def ler_linhas(caminho):
    """[(número da linha, campos)] do CSV, sem as vazias; erro de leitura vira ErroCarga."""
    try:
        with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
            leitor = csv.reader(arquivo)
            return [(leitor.line_num, campos) for campos in leitor if campos]
    except FileNotFoundError:
        raise ErroCarga(f"arquivo não encontrado: {caminho}") from None
    except (OSError, UnicodeDecodeError, csv.Error) as erro:
        raise ErroCarga(f"arquivo ilegível: {caminho} ({erro})") from erro


def carregar_registros(caminho):
    """Lê o CSV e devolve os registros na ordem das linhas; um defeito recusa tudo. O(n)."""
    linhas = ler_linhas(caminho)
    if not linhas:
        return []
    if linhas[0][1] != list(Registro._fields):
        raise ErroCarga(f"cabeçalho esperado: {CABECALHO}")
    return validar_linhas(linhas[1:])


def validar_linhas(linhas):
    """`[(número da linha, [6 textos na ordem do cabeçalho]), ...]` -> `[Registro, ...]`.

    Linha a linha, confere a quantidade de campos, o formato de cada um e se o id já apareceu.
    O primeiro problema recusa tudo. O(n): o dicionário de ids responde em O(1).
    """
    registros = []
    ids_vistos = {}
    for numero, campos in linhas:
        if len(campos) != len(Registro._fields):
            raise ErroCarga(f"linha {numero}: esperados {len(Registro._fields)} campos, "
                            f"encontrados {len(campos)}")
        for campo, valor in zip(Registro._fields, campos):
            expressao, formato = FORMATOS[campo]
            if not re.fullmatch(expressao, valor):
                raise ErroCarga(f'linha {numero}: campo {campo} "{valor}" inválido '
                                f"(esperado: {formato})")
        registro = Registro(*campos)
        if registro.id_registro in ids_vistos:
            raise IdRepetido(MENSAGENS["id_repetido"].format(id=registro.id_registro))
        ids_vistos[registro.id_registro] = True
        registros.append(registro)
    return registros


def gerar_registros(n, seed, zonas=3, secoes=4, fabrica_rng=random.Random):
    """n registros fictícios com ids VR-0001 em diante, para as medições (design §5.1). O(n).

    Cada registro consome sete sorteios de `random()`, sempre nesta ordem: zona, seção, hora,
    minuto, segundo, opção e situação. `int(u() * m)` é um inteiro de 0 a m - 1 (DEC-21).
    """
    u = fabrica_rng(seed).random
    registros = []
    for i in range(1, n + 1):
        zona = 1 + int(u() * zonas)
        secao = 1 + int(u() * secoes)
        hora = 17 + int(u() * 2)
        minuto = int(u() * 60)
        segundo = 10 * int(u() * 6)
        opcao = 1 + int(u() * 5)
        situacao = SITUACOES[int(u() * len(SITUACOES))]
        registros.append(Registro(f"VR-{i:04d}", f"{zona:02d}", f"{10 * zona + secao:03d}",
                                  f"OPC-{opcao}", f"{hora:02d}:{minuto:02d}:{segundo:02d}",
                                  situacao))
    return registros
