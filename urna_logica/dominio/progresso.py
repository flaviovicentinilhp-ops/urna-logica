"""A campanha: selos, log das jogadas, trava da Fase 5, Cofre e o arquivo salvo (design §9).

O arquivo é um JSON em `progresso/<nome>.json` (porta P53). Carregar é tudo ou nada: o arquivo
inteiro é conferido antes de trocar os selos e o log, e qualquer desvio é "corrompido".
Não há assinatura contra edição manual.
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from urna_logica.algoritmos.ordenacao import comparar_valores, merge_sort
from urna_logica.estruturas.lista_dupla import ListaDupla

SELOS = (1, 2, 3, 4, 5)
NOMES_SELOS = ("Arquivo", "Custódia", "Rota", "Estados", "Auditoria")
SELOS_DA_TRAVA = (1, 2, 3, 4)  # a Fase 5 só abre com eles (DEC-02, DEC-15)
RESULTADOS = ("ACEITO", "BLOQUEADO", "OBJETIVO")
PASTA = Path("progresso")  # na pasta de trabalho
NOME_VALIDO = r"[a-z0-9-]{1,32}"
VERSAO = 1

MENSAGENS = {
    "falta_um": "falta: selo {numeros}",
    "faltam": "faltam: selos {numeros}",
    "cofre_aberto": ("Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é "
                     "consistente."),
    "cofre_fechado": "Cofre de Verificação fechado — {faltantes}",
    "nome_invalido": "nome inválido: use de 1 a 32 letras minúsculas, algarismos ou hífen",
    "salvo": "progresso salvo em {caminho}",
    "nao_salvo": "progresso não salvo em {caminho}: {erro}",
    "carregado": "progresso carregado de {caminho}: {selos}",
    "um_selo": "selo {numeros}",
    "varios_selos": "selos {numeros}",
    "nenhum_selo": "nenhum selo",
    "nao_existe": "progresso não carregado: {caminho} não existe",
    "salvos": "Progressos salvos: {nomes}",
    "nenhum_salvo": "Nenhum progresso salvo nesta pasta.",
    "corrompido": "progresso não carregado: {caminho} está corrompido ({motivo})",
}


class EntradaLog(NamedTuple):
    fase: int
    acao: str  # o tipo seguido dos parâmetros, como "MOVER C"
    resultado: str  # "ACEITO", "BLOQUEADO" ou "OBJETIVO"
    instante: str  # ISO 8601 local, com segundos


class _Corrompido(ValueError):
    """O conteúdo do arquivo não segue o formato; a mensagem é o motivo."""


def texto_da_acao(acao):
    """A ação em texto, com os parâmetros: "REEMBARALHAR 2027", "ORDENAR merge zona,secao"."""
    partes = [str(acao.get("tipo"))]
    for campo, valor in acao.items():
        if campo != "tipo":
            lista = isinstance(valor, (list, tuple))
            partes.append(",".join(str(item) for item in valor) if lista else str(valor))
    return " ".join(partes)


def caminho_progresso(nome):
    """(True, progresso/<nome>.json) ou (False, motivo), sem tocar no disco."""
    if not re.fullmatch(NOME_VALIDO, nome):
        return False, MENSAGENS["nome_invalido"]
    return True, PASTA / f"{nome}.json"


def nomes_salvos():
    """Os nomes que `carregar_como` aceita e que existem em progresso/, em ordem alfabética
    pelo Merge Sort do projeto. O(n log n)."""
    if not PASTA.is_dir():
        return []
    nomes = [arquivo.stem for arquivo in PASTA.glob("*.json")
             if arquivo.is_file() and re.fullmatch(NOME_VALIDO, arquivo.stem)]
    merge_sort(nomes, comparar_valores)
    return nomes


def texto_dos_salvos():
    """A linha que o carregar mostra antes de pedir o nome."""
    nomes = nomes_salvos()
    if not nomes:
        return MENSAGENS["nenhum_salvo"]
    return MENSAGENS["salvos"].format(nomes=", ".join(nomes))


class Progresso:
    def __init__(self, relogio=datetime.now):
        self.selos = []  # números dos selos ganhos, em ordem crescente
        self.log = ListaDupla()  # uma `EntradaLog` por jogada, da mais antiga à mais nova
        self._relogio = relogio

    def conceder(self, selo):
        """Concede o selo; devolve True só na primeira vez. O 5 exige os selos 1 a 4."""
        if selo not in SELOS:
            raise ValueError(f"selo inexistente: {selo}")
        if selo in self.selos or (selo == 5 and not self.fase5_liberada()):
            return False
        posicao = 0
        while posicao < len(self.selos) and self.selos[posicao] < selo:
            posicao += 1
        self.selos.insert(posicao, selo)
        return True

    def registrar(self, fase, acao, resultado):
        """Põe a jogada no fim do log. O(1)."""
        instante = self._relogio().isoformat(timespec="seconds")
        self.log.inserir_fim(EntradaLog(fase, texto_da_acao(acao), resultado, instante))

    # Selos, trava e Cofre

    def faltantes(self, necessarios):
        """Os selos pedidos que ainda não foram ganhos, em ordem crescente."""
        return [selo for selo in SELOS if selo in necessarios and selo not in self.selos]

    @staticmethod
    def texto_faltantes(lista):
        """"falta: selo 4" ou "faltam: selos 3, 4"."""
        modelo = MENSAGENS["falta_um"] if len(lista) == 1 else MENSAGENS["faltam"]
        return modelo.format(numeros=", ".join(str(selo) for selo in lista))

    def fase5_liberada(self):
        return not self.faltantes(SELOS_DA_TRAVA)

    def motivo_da_trava(self):
        """None com a Fase 5 liberada; senão o que falta."""
        faltantes = self.faltantes(SELOS_DA_TRAVA)
        return self.texto_faltantes(faltantes) if faltantes else None

    def cofre_aberto(self):
        """O Cofre de Verificação abre só com os cinco selos (design §9)."""
        return not self.faltantes(SELOS)

    def texto_do_cofre(self):
        if self.cofre_aberto():
            return MENSAGENS["cofre_aberto"]
        faltantes = self.texto_faltantes(self.faltantes(SELOS))
        return MENSAGENS["cofre_fechado"].format(faltantes=faltantes)

    # Arquivo

    def salvar_como(self, nome):
        """(ok, mensagem): salva em progresso/<nome>.json."""
        ok, caminho = caminho_progresso(nome)
        return self.salvar(caminho) if ok else (False, caminho)

    def carregar_como(self, nome):
        """(ok, mensagem): carrega progresso/<nome>.json; recusado, nada muda."""
        ok, caminho = caminho_progresso(nome)
        return self.carregar(caminho) if ok else (False, caminho)

    def salvar(self, caminho):
        """Grava o arquivo inteiro ao lado e só então troca: nunca fica pela metade."""
        destino = Path(caminho)
        dados = {"versao": VERSAO, "selos": list(self.selos),
                 "log": [entrada._asdict() for entrada in self.log.iterar()]}
        provisorio = destino.with_name(destino.name + ".tmp")
        try:
            destino.parent.mkdir(parents=True, exist_ok=True)
            try:
                provisorio.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8")
                os.replace(provisorio, destino)
            finally:
                provisorio.unlink(missing_ok=True)
        except OSError as erro:
            return False, MENSAGENS["nao_salvo"].format(caminho=destino.as_posix(), erro=erro)
        return True, MENSAGENS["salvo"].format(caminho=destino.as_posix())

    def carregar(self, caminho):
        """(ok, mensagem): troca selos e log só depois de conferir o arquivo todo."""
        nome = Path(caminho).as_posix()
        try:
            selos, log = _ler_arquivo(Path(caminho))
        except FileNotFoundError:
            return False, MENSAGENS["nao_existe"].format(caminho=nome)
        except _Corrompido as erro:
            return False, MENSAGENS["corrompido"].format(caminho=nome, motivo=erro)
        self.selos, self.log = selos, log
        return True, MENSAGENS["carregado"].format(caminho=nome, selos=_texto_dos_selos(selos))


def _texto_dos_selos(selos):
    if not selos:
        return MENSAGENS["nenhum_selo"]
    modelo = MENSAGENS["um_selo" if len(selos) == 1 else "varios_selos"]
    return modelo.format(numeros=", ".join(str(selo) for selo in selos))


def _ler_arquivo(caminho):
    """(selos, log) do arquivo; um desvio lança `_Corrompido` e a falta dele, FileNotFoundError."""
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise
    except json.JSONDecodeError:
        raise _Corrompido("JSON inválido") from None
    except (OSError, ValueError, RecursionError):
        raise _Corrompido("arquivo ilegível") from None
    _exigir_campos(dados, ("versao", "selos", "log"), "o arquivo")
    if type(dados["versao"]) is not int or dados["versao"] != VERSAO:
        raise _Corrompido(f"versão desconhecida: {dados['versao']}")
    return _selos_validos(dados["selos"]), _log_valido(dados["log"])


def _exigir_campos(dados, campos, nome):
    """Um objeto com exatamente esses campos, nem mais nem menos."""
    if (not isinstance(dados, dict) or len(dados) != len(campos)
            or any(campo not in dados for campo in campos)):
        raise _Corrompido(f"{nome} deve ter os campos {', '.join(campos)}")


def _selos_validos(selos):
    """Números de 1 a 5, em ordem crescente e sem repetição; o 5 só com os outros quatro."""
    validos = (isinstance(selos, list)
               and all(type(selo) is int and selo in SELOS for selo in selos)
               and all(menor < maior for menor, maior in zip(selos, selos[1:]))
               and (5 not in selos or selos == list(SELOS)))
    if not validos:
        raise _Corrompido(f"selos inválidos: {selos}")
    return list(selos)


def _log_valido(entradas):
    if not isinstance(entradas, list):
        raise _Corrompido("o log deve ser uma lista")
    log = ListaDupla()
    for numero, entrada in enumerate(entradas, start=1):
        _exigir_campos(entrada, EntradaLog._fields, f"a entrada {numero} do log")
        if (type(entrada["fase"]) is not int or entrada["fase"] not in SELOS
                or entrada["resultado"] not in RESULTADOS
                or not all(isinstance(entrada[campo], str) for campo in ("acao", "instante"))):
            raise _Corrompido(f"a entrada {numero} do log tem um valor inválido")
        log.inserir_fim(EntradaLog(**entrada))
    return log
