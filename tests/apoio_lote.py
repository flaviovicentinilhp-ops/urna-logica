"""Os lotes da Fase 5 como o design §10.2 os descreve, e arquivos de lote para os testes."""

from tests.apoio_docs import RAIZ
from tests.apoio_registros import arquivo_csv

ARQUIVO_LOTES = RAIZ / "urna_logica" / "dados" / "lotes_fase5.csv"
CABECALHO_LOTES = "lote,id_registro,zona,secao,opcao,timestamp,status"
CENTRO, NORTE = "Verídia-Centro", "Verídia-Norte"
# (id, zona, secao, horário, situação), na ordem da tabela do design §10.2
TABELA = (
    ("VR-0107", "01", "011", "17:41:30", "DIVERGENTE"),
    ("VR-0112", "01", "012", "17:05:00", "DIVERGENTE"),
    ("VR-0103", "01", "013", "17:20:10", "DIVERGENTE"),
    ("VR-0110", "02", "021", "17:20:10", "DIVERGENTE"),
    ("VR-0101", "02", "022", "17:58:40", "DIVERGENTE"),
    ("VR-0105", "03", "031", "18:02:50", "DIVERGENTE"),
    ("VR-0109", "01", "011", "17:12:00", "CONFERIDO"),
    ("VR-0102", "01", "012", "17:44:20", "PENDENTE"),
    ("VR-0111", "02", "021", "17:05:00", "CONFERIDO"),
    ("VR-0104", "03", "031", "17:30:30", "PENDENTE"),
    ("VR-0108", "03", "032", "18:10:00", "CONFERIDO"),
    ("VR-0106", "02", "022", "17:58:40", "PENDENTE"),
)
IDS_DO_ARQUIVO = [linha[0] for linha in TABELA]
# o 13º registro de "Verídia-Norte": o mesmo id com outros dados
LINHA_REPETIDA = f"{NORTE},VR-0107,02,021,OPC-2,17:50:00,PENDENTE"
EVIDENCIAS = ["VR-0107", "VR-0112", "VR-0103", "VR-0110", "VR-0101", "VR-0105"]  # E1 a E6
CADEIA = ["E2", "E4", "E1", "E6"]
LOCAIS = ["J", "I", "K", "L"]
AUDITORIA = ["zona", "secao", "timestamp"]


def selecionar(lote=CENTRO):
    return {"tipo": "SELECIONAR", "lote": lote}


def ordenar(algoritmo="merge", criterio=tuple(AUDITORIA)):
    return {"tipo": "ORDENAR", "algoritmo": algoritmo, "criterio": list(criterio)}


def linhas_do_lote(nome, tabela=TABELA):
    """Linhas de um lote, com a opção em ciclo de OPC-1 a OPC-5 na ordem da tabela."""
    return [f"{nome},{ident},{zona},{secao},OPC-{posicao % 5 + 1},{horario},{situacao}"
            for posicao, (ident, zona, secao, horario, situacao) in enumerate(tabela)]


def alterada(tabela=TABELA, **horarios):
    """A tabela com o horário de alguns registros trocado: alterada(VR_0110="17:05:00")."""
    novos = {ident.replace("_", "-"): horario for ident, horario in horarios.items()}
    return tuple((ident, zona, secao, novos.get(ident, horario), situacao)
                 for ident, zona, secao, horario, situacao in tabela)


def arquivo_de_lotes(*linhas):
    """Caminho de um CSV de lotes temporário, com o cabeçalho e as linhas dadas."""
    return arquivo_csv("".join(f"{linha}\n" for linha in (CABECALHO_LOTES, *linhas)))
