"""O que Resultados mostra: o encerramento, as buscas, os benchmarks e o uso de IAG.

A conferência do encerramento é do domínio (`dominio/fase5.py`); aqui só se mede e se monta o texto (design §10.5).
A tabela entra numa ordem fixa, (S2, S3) × (BFS, DFS) × (exata, dominância), e sai ordenada pelo
Merge Sort do projeto por estados expandidos: estável, empates ficam na ordem de entrada.
"""

import json
import re
from functools import partial
from pathlib import Path

from urna_logica.algoritmos.busca import bfs, dfs, medir
from urna_logica.algoritmos.ordenacao import comparar_valores, merge_sort
from urna_logica.dominio import fase5 as dominio_fase5
from urna_logica.dominio.mapa import carregar_cenario
from urna_logica.estruturas.arvore_busca import ArvoreBusca
from urna_logica.relatorios import benchmark

USO_IAG = Path("docs/uso_iag.md")  # como o benchmark.json, a partir da pasta de onde o jogo roda
MENSAGENS = {
    "sem_execucoes": "nenhuma execução neste processo: use 2 Resolver",
    "sem_benchmark": "benchmark ainda não rodado: use python3 -m urna_logica benchmark",
    "benchmark_ilegivel": "benchmark ilegível: {caminho} ({erro})",
    "sem_relatorio": "relatório de encerramento ainda não emitido: conclua a Fase 5",
    "sem_uso_iag": "docs/uso_iag.md não encontrado",
    "uso_iag_ilegivel": "docs/uso_iag.md ilegível ({erro})",
}

EXECUCOES = 3  # o tempo é a mediana de 3 execuções
BUSCAS = (bfs, dfs)
POLITICAS = ("exata", "dominancia")
NOMES = {"exata": "exata", "dominancia": "dominância"}
ROTACOES = ("LL", "RR", "LR", "RL")


def medida(mapa, busca, politica="exata"):
    """Uma busca no mapa: contagens, rota, AVL dos visitados e a mediana do tempo."""
    executar = partial(busca, politica=politica)
    resultado = executar(mapa)
    metricas = resultado["metricas"]
    return {"algoritmo": busca.__name__, "politica": politica,
            "movimentos": metricas["comprimento"],
            **{nome: metricas[nome]
               for nome in ("descobertos", "visitados", "expandidos", "altura_avl", "rotacoes",
                            "rotacoes_primitivas")},
            "altura_sem_balanceamento": altura_sem_balanceamento(resultado["ordem_descoberta"]),
            "tempo_ms": medir(executar, mapa, r=EXECUCOES)}


def altura_sem_balanceamento(chaves):
    """Altura que a árvore teria sem rotações, inserindo as chaves na ordem de descoberta."""
    arvore = ArvoreBusca()
    for chave in chaves:
        arvore.inserir(chave)
    return arvore.altura()


def tabela_bfs_dfs(s3=None):
    """As 8 linhas de S2 e S3, da busca que expandiu menos para a que expandiu mais."""
    mapas = (("S2", carregar_cenario("s2")),
             ("S3", dominio_fase5.cenario_s3() if s3 is None else s3))
    linhas = [{"cenario": cenario, **medida(mapa, busca, politica)}
              for cenario, mapa in mapas for busca in BUSCAS for politica in POLITICAS]
    merge_sort(linhas, lambda a, b: comparar_valores(a["expandidos"], b["expandidos"]))
    return linhas


def montar_relatorio(sessao):
    """O relatório de uma auditoria encerrada: itens, rota do jogador, buscas em S3 e tabela."""
    mapa, rota = sessao.sessao_rota.fase, sessao.rota_percorrida()
    return {
        "itens": sessao.relatorio.itens,
        "consistente": sessao.relatorio.consistente,
        "jogador": {"rota": "-".join(rota), "movimentos": len(rota) - 1,
                    "energia_gasta": mapa.energia_inicial - sessao.sessao_rota.estado.energia},
        "buscas": [medida(mapa, busca) for busca in BUSCAS],
        "tabela": tabela_bfs_dfs(mapa),
    }


def texto_relatorio(relatorio):
    """O relatório em texto, para a tela da Fase 5 e para Resultados."""
    veredito = dominio_fase5.MENSAGENS["consistente" if relatorio["consistente"]
                                       else "inconsistente"]
    jogador = relatorio["jogador"]
    linhas = ["Relatório de encerramento"]
    linhas += [f"  {'✓' if certo else '✗'} {item}" + (f": {motivo}" if motivo else "")
               for item, certo, motivo in relatorio["itens"]]
    linhas += [f"Veredito: {veredito}",
               f"Rota do jogador: {jogador['rota']} · {jogador['movimentos']} movimentos · "
               f"energia gasta {jogador['energia_gasta']}"]
    linhas += [_linha_da_busca(busca) for busca in relatorio["buscas"]]
    return "\n".join(linhas + [texto_tabela(relatorio["tabela"])])


def texto_tabela(linhas):
    """A comparação BFS × DFS, uma linha por execução."""
    texto = ["Comparação BFS × DFS (ordenada por expandidos com o Merge Sort):",
             "  cenário  busca  política    expandidos  visitados  descobertos  movimentos"
             "  tempo (ms)"]
    texto += [f"  {linha['cenario']:<7}  {linha['algoritmo'].upper():<5}  "
              f"{NOMES[linha['politica']]:<10}  {linha['expandidos']:>10}  "
              f"{linha['visitados']:>9}  {linha['descobertos']:>11}  {linha['movimentos']:>10}  "
              f"{linha['tempo_ms']:>10.3f}" for linha in linhas]
    return "\n".join(texto)


def _linha_da_busca(busca):
    rotacoes = ", ".join(f"{caso} {busca['rotacoes'][caso]}" for caso in ROTACOES)
    return (f"{busca['algoritmo'].upper()} {NOMES[busca['politica']]} em S3: "
            f"{busca['movimentos']} movimentos · descobertos/visitados/expandidos "
            f"{busca['descobertos']}/{busca['visitados']}/{busca['expandidos']} · "
            f"tempo_ms {busca['tempo_ms']:.3f} · altura da AVL {busca['altura_avl']} "
            f"({busca['altura_sem_balanceamento']} sem balanceamento) · rotações {rotacoes} "
            f"({busca['rotacoes_primitivas']} primitivas)")


def texto_execucoes(execucoes):
    """As buscas do Resolver, da que expandiu menos à que expandiu mais (Merge Sort, estável)."""
    linhas = [{"numero": numero, **execucao}
              for numero, execucao in enumerate(execucoes, start=1)]
    if not linhas:
        return MENSAGENS["sem_execucoes"]
    merge_sort(linhas, lambda a, b: comparar_valores(a["expandidos"], b["expandidos"]))
    texto = ["Execuções do Resolver (ordenadas por expandidos com o Merge Sort):"]
    for linha in linhas:
        cenario = "custódia" if linha["cenario"] == "custodia" else linha["cenario"].upper()
        algoritmo = linha["algoritmo"].upper().replace("_ITERATIVA", " iterativa")
        movimentos = ("sem solução" if linha["comprimento"] is None
                      else f"{linha['comprimento']} movimentos")
        texto.append(f"  {cenario} {algoritmo} {linha['expandidos']} expandidos · política "
                     f"{NOMES[linha['politica']]} · {movimentos} · "
                     f"tempo_ms {linha['tempo_ms']:.3f} · execução {linha['numero']}")
    return "\n".join(texto)


def texto_benchmark(caminho=benchmark.SAIDA):
    """O ambiente e as linhas do benchmark.json, na ordem do arquivo (AD-016)."""
    try:
        resultado = json.loads(Path(caminho).read_text(encoding="utf-8"))
        return benchmark.tabela_markdown(resultado)
    except FileNotFoundError:
        return MENSAGENS["sem_benchmark"]
    except (OSError, ValueError, KeyError, TypeError) as erro:
        return MENSAGENS["benchmark_ilegivel"].format(caminho=caminho, erro=erro)


def texto_do_ultimo_relatorio(relatorio):
    """O relatório de encerramento emitido neste processo, se houve um."""
    return MENSAGENS["sem_relatorio"] if relatorio is None else texto_relatorio(relatorio)


def ler_benchmark(caminho=benchmark.SAIDA):
    """(conteúdo do benchmark.json, "") ou (None, o que dizer no lugar dele) (AD-016)."""
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8")), ""
    except FileNotFoundError:
        return None, MENSAGENS["sem_benchmark"]
    except (OSError, ValueError) as erro:
        return None, MENSAGENS["benchmark_ilegivel"].format(caminho=caminho, erro=erro)


def ler_uso_iag(caminho=USO_IAG):
    """A tabela do registro de IA: o cabeçalho, uma lista de células por linha e o aviso.

    Uma linha da tabela começa com "|"; a segunda é só o traçado. O(tamanho do arquivo).
    """
    try:
        texto = Path(caminho).read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"cabecalho": [], "linhas": [], "aviso": MENSAGENS["sem_uso_iag"]}
    except (OSError, UnicodeDecodeError) as erro:
        return {"cabecalho": [], "linhas": [],
                "aviso": MENSAGENS["uso_iag_ilegivel"].format(erro=erro)}
    tabela = [[celula.strip() for celula in re.split(r"(?<!\\)\|", linha.strip())[1:-1]]
              for linha in texto.splitlines() if linha.lstrip().startswith("|")]
    return {"cabecalho": tabela[0] if tabela else [], "linhas": tabela[2:], "aviso": ""}


def texto_uso_iag(caminho=USO_IAG):
    """O registro de uso de IA do projeto (RF12), como está no arquivo."""
    try:
        return Path(caminho).read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return MENSAGENS["sem_uso_iag"]
    except (OSError, UnicodeDecodeError) as erro:
        return MENSAGENS["uso_iag_ilegivel"].format(erro=erro)
