"""Dados que os testes da Fase 1 compartilham: as ordens de referência e CSVs temporários."""

import tempfile
from contextlib import contextmanager
from pathlib import Path

from tests.apoio_docs import RAIZ
from urna_logica.dominio.registro import Registro, carregar_registros, gerar_registros
from urna_logica.algoritmos.embaralhamento import embaralhar

ARQUIVO = RAIZ / "urna_logica" / "dados" / "registros_fase1.csv"
CABECALHO = "id_registro,zona,secao,opcao,timestamp,status"


def _ids(texto):
    return [f"VR-{numero}" for numero in texto.split()]


# design §5.1; T-REGV-05 (semente 2026) e T-ORD-03 (ordem de auditoria)
ORDEM_DO_ARQUIVO = _ids("0081 0007 0033 0052 0014 0090 0061 0045 0026 0072 0038 0019")
ORDEM_REGV05 = _ids("0026 0014 0061 0072 0033 0052 0019 0081 0045 0038 0090 0007")
ORDEM_ORD03 = _ids("0072 0052 0090 0007 0033 0026 0038 0061 0014 0019 0045 0081")


def ids(registros):
    return [registro.id_registro for registro in registros]


def embaralhados():
    """Os 12 registros na ordem de T-REGV-05, a que a Fase 1 mostra no começo."""
    return embaralhar(carregar_registros(ARQUIVO), 2026)


def amostra(n, seed=3):
    """n registros gerados e embaralhados com a mesma semente (a entrada de T-ORD-10)."""
    return embaralhar(gerar_registros(n, seed), seed)


def registro(numero, zona, secao, horario):
    """Registro de teste só com o que a ordenação olha; opção e situação não importam aqui."""
    return Registro(f"VR-{numero:04d}", zona, secao, "OPC-1", horario, "PENDENTE")


def casos_manuais():
    """Os quatro registros de T-ORD-11, na ordem dada pelo teste."""
    return [registro(4, "02", "001", "08:00:00"), registro(3, "01", "002", "08:00:00"),
            registro(2, "01", "001", "09:00:00"), registro(1, "01", "001", "08:00:00")]


def com_cabecalho(*linhas):
    return "".join(f"{linha}\n" for linha in (CABECALHO, *linhas))


@contextmanager
def arquivo_csv(texto):
    """Caminho de um CSV temporário com exatamente este texto."""
    with tempfile.TemporaryDirectory() as pasta:
        caminho = Path(pasta) / "registros.csv"
        caminho.write_text(texto, encoding="utf-8")
        yield caminho
