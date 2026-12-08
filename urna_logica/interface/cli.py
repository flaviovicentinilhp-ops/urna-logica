"""Linha de comando do jogo (porta P20 do plano nucleo): lê os argumentos e chama o domínio."""

import functools
import sys
import unicodedata

from urna_logica.algoritmos.busca import (POLITICAS, SO_EXATA_NA_ITERATIVA, analisar_espaco,
                                          bfs, dfs, dfs_iterativa, medir)
from urna_logica.dominio import fase1 as dominio_fase1
from urna_logica.dominio import fase2 as dominio_fase2
from urna_logica.dominio import fase4 as dominio_fase4
from urna_logica.dominio import fase5 as dominio_fase5
from urna_logica.dominio import mapa as dominio_mapa
from urna_logica.dominio.mapa import DADOS, ErroCenario, carregar_cenario
from urna_logica.dominio.progresso import Progresso, texto_dos_salvos
from urna_logica.dominio.registro import ErroCarga
from urna_logica.dominio.sessao import SessaoManual
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.interface import telas
from urna_logica.relatorios import benchmark, relatorio_final

USO_RESOLVER = ("uso: python3 -m urna_logica resolver <cenário> <algoritmo> "
                "[--politica exata|dominancia] [--arvore]")
USO = """uso: python3 -m urna_logica [--ajuda | --texto | resolver <cenário> <algoritmo> | benchmark]
     python3 -m urna_logica [--sem-navegador] [--porta N]

  (sem argumentos)                 sobe o jogo em 127.0.0.1 e abre o navegador
  --sem-navegador                  sobe o servidor sem abrir o navegador
  --porta N                        fixa a porta (sem ela: a primeira livre de 8765 a 8775)
  --ajuda                          mostra este texto
  --texto                          joga no terminal
  resolver <cenário> <algoritmo>   roda a busca e mostra a rota, a ordem de visita e as métricas
           [--politica dominancia] política de visitados: exata (padrão) ou dominancia
           [--arvore]              mostra também a árvore de busca
  benchmark                        mede Bubble, Merge e Quick e grava o relatório de tempos
           [--tamanhos 100,1000]   quantidades de registros (padrão: 100,1000,2000,5000)
           [--repeticoes 5]        execuções de cada medição; vale a mediana
           [--saida arquivo.json]  onde gravar (padrão: docs/relatorio/benchmark.json)"""
USO_BENCHMARK = ("uso: python3 -m urna_logica benchmark [--tamanhos 100,1000] [--repeticoes 5] "
                 "[--saida arquivo.json]")
OPCOES_DO_BENCHMARK = ("--tamanhos", "--repeticoes", "--saida")

# Ordem fixa dos cenários do resolver; cada um vale quando o arquivo dele existe em dados/.
CENARIOS = (("s0", "cenario_s0.json"), ("s1", "cenario_s1.json"), ("s2", "cenario_s2.json"),
            ("s3", "cenario_s3.json"), ("custodia", "custodia_fase2.json"))
ALGORITMOS = {"bfs": bfs, "dfs": dfs, "dfs_iterativa": dfs_iterativa}
EXECUCOES_DO_TEMPO = 3  # o resolver mostra a mediana de 3 execuções
CENARIOS_DO_MAPA = ("s0", "s1", "s2")
MENU_INICIAL = (("1", "Jogar"), ("2", "Resolver"), ("3", "Instruções"), ("4", "Resultados"),
                ("0", "Sair"))
MENU_RESULTADOS = (("1", "Execuções"), ("2", "Benchmarks"), ("3", "Comparação BFS × DFS"),
                   ("4", "Relatório final"), ("5", "Uso de IAG"), ("0", "voltar"))
# O que se digita no Resolver, com os sinônimos aceitos.
SINONIMOS = {"custódia": "custodia", "dominância": "dominancia", "dfs iterativa": "dfs_iterativa",
             "dfs-iterativa": "dfs_iterativa", "sim": "s", "não": "n", "nao": "n", "0": "voltar"}
# Comandos da Fase 2 que movem uma evidência; a ação do domínio é o nome em maiúsculas.
TRANSFERENCIAS_NO_TEXTO = ("aceitar", "guardar", "retirar", "arquivar")
# Comandos da Fase 1 sem argumento -> ação do domínio.
ACOES_SEM_ARGUMENTO = {"ordenar": "ORDENAR", "validar": "VALIDAR",
                       "comparar": "COMPARAR_ALGORITMOS"}
# Comandos da Fase 4 -> ação do domínio (porta P12).
ACOES_DO_COFRE = {
    "parte a": {"tipo": "ESCOLHER_PARTE", "parte": "A"},
    "parte b": {"tipo": "ESCOLHER_PARTE", "parte": "B"},
    **{resposta: {"tipo": "RESPONDER_CHAVE", "resposta": resposta}
       for resposta in dominio_fase4.RESPOSTAS_DE_CHAVE},
    **{f"qual {numero}": {"tipo": "RESPONDER_F", "estado": numero} for numero in (1, 2)},
    "proximo": {"tipo": "PROXIMO_PAR"},
    "inserir": {"tipo": "INSERIR_PROXIMA"},
    **{caso.lower(): {"tipo": "IDENTIFICAR_ROTACAO", "caso": caso}
       for caso in dominio_fase4.CASOS},
}


def principal(argumentos):
    """Executa o comando pedido e devolve o código de saída: 0 certo, 1 sem porta livre,
    2 erro de uso. Sem argumentos, sobe a interface web."""
    if not argumentos or argumentos[0] in ("--sem-navegador", "--porta"):
        return _web(argumentos)
    if argumentos[0] in ("--ajuda", "--help", "-h"):
        print(USO)
        return 0
    if argumentos[0] == "--texto":
        return modo_texto() if len(argumentos) == 1 else _erro(USO)
    if argumentos[0] == "resolver":
        return _resolver(argumentos[1:])
    if argumentos[0] == "benchmark":
        return _benchmark(argumentos[1:])
    return _erro(f"comando desconhecido: {argumentos[0]}")


def _erro(mensagem):
    print(mensagem, file=sys.stderr)
    return 2


def _web(argumentos):
    porta, navegador = None, True
    itens = iter(argumentos)
    for item in itens:
        if item == "--sem-navegador":
            navegador = False
        elif item == "--porta":
            numero = next(itens, "")
            if not (numero.isascii() and numero.isdigit() and int(numero) <= 65535):
                return _erro(USO)
            porta = int(numero)
        else:
            return _erro(USO)
    # Importado aqui: as outras interfaces não carregam o servidor.
    from urna_logica.interface.web import servidor
    return servidor.servir(porta, navegador)


def _resolver(argumentos):
    posicionais, politica, arvore = [], "exata", False
    itens = iter(argumentos)
    for item in itens:
        if item == "--arvore":
            arvore = True
        elif item == "--politica":
            politica = next(itens, None)
            if politica is None:
                return _erro(USO_RESOLVER)
        elif item.startswith("--"):
            return _erro(f"opção desconhecida: {item}\n{USO_RESOLVER}")
        else:
            posicionais.append(item)
    if len(posicionais) != 2:
        return _erro(USO_RESOLVER)
    cenario, algoritmo = posicionais
    aceitos = _cenarios_do_resolver()
    if cenario not in aceitos:
        return _erro(f"cenário desconhecido: {cenario} (aceitos: {', '.join(aceitos)})")
    if algoritmo not in ALGORITMOS:
        return _erro(f"algoritmo desconhecido: {algoritmo} (aceitos: {', '.join(ALGORITMOS)})")
    if politica not in POLITICAS:
        return _erro(f"política desconhecida: {politica} (aceitas: {', '.join(POLITICAS)})")
    recusa = _recusa_da_politica(cenario, algoritmo, politica)
    if recusa is not None:
        return _erro(recusa)
    try:
        _executar_busca(cenario, algoritmo, politica, arvore)
    except (ErroCarga, ErroCenario, dominio_fase2.ErroCustodia) as erro:
        return _erro(str(erro))
    return 0


def _cenarios_do_resolver():
    return [nome for nome, arquivo in CENARIOS if (DADOS / arquivo).is_file()]


def _recusa_da_politica(cenario, algoritmo, politica):
    """Por que a combinação não vale (a custódia não tem energia; a iterativa só é exata)."""
    if politica != "dominancia":
        return None
    if cenario == "custodia":
        return dominio_fase2.MENSAGENS["dominancia"]
    return SO_EXATA_NA_ITERATIVA if algoritmo == "dfs_iterativa" else None


def _executar_busca(cenario, algoritmo, politica, arvore):
    """Roda a busca, mostra o resultado e devolve as métricas, com a mediana de 3 tempos."""
    fase = _fase_do_resolver(cenario)
    busca = functools.partial(ALGORITMOS[algoritmo], politica=politica)
    resultado = busca(fase)
    tempo = medir(busca, fase, r=EXECUCOES_DO_TEMPO)
    print(f"cenário {cenario} · {algoritmo} · política {politica}")
    print(telas.texto_resolucao(fase, resultado, tempo_ms=tempo, arvore=arvore))
    if cenario == "custodia":
        print(telas.texto_analise(analisar_espaco(fase)))
    return {**resultado["metricas"], "tempo_ms": tempo}


def _fase_do_resolver(cenario):
    """O problema de um cenário do resolver; em S3, a cadeia vem do lote "Verídia-Centro"."""
    if cenario == "custodia":
        return dominio_fase2.carregar_custodia()
    return dominio_fase5.cenario_s3() if cenario == "s3" else carregar_cenario(cenario)


def _benchmark(argumentos):
    """Mede, mostra a tabela e grava o JSON: 0 certo, 1 interrompido ou sem gravar, 2 uso."""
    tamanhos, repeticoes, saida = benchmark.TAMANHOS, benchmark.REPETICOES, benchmark.SAIDA
    itens = iter(argumentos)
    for opcao in itens:
        valor = next(itens, None)
        if opcao not in OPCOES_DO_BENCHMARK or valor is None:
            return _erro(USO_BENCHMARK)
        if opcao == "--saida":
            saida = valor
            continue
        numeros = [_positivo(texto) for texto in valor.split(",")]
        if None in numeros or (opcao == "--repeticoes" and len(numeros) != 1):
            return _erro(f"valor inválido para {opcao}: {valor}")
        if opcao == "--tamanhos":
            tamanhos = numeros
        else:
            repeticoes = numeros[0]
    try:
        resultado = benchmark.executar(tamanhos, repeticoes)
        print(benchmark.tabela_markdown(resultado))  # se a gravação falhar, os números ficam
        try:
            benchmark.gravar(saida, resultado)
        except OSError as erro:
            print(f"não foi possível gravar {saida}: {erro}", file=sys.stderr)
            return 1
    except KeyboardInterrupt:
        print("benchmark interrompido: nada gravado", file=sys.stderr)
        return 1
    print(f"\ngravado em {saida}")
    return 0


def _positivo(texto):
    """O inteiro maior que zero escrito em `texto`, ou None."""
    numero = _inteiro(texto)
    return numero if isinstance(numero, int) and numero > 0 else None


class _Jogo:
    """O que o modo texto guarda enquanto roda: progresso, partidas e o que Resultados mostra."""

    def __init__(self, fase1, progresso):
        self.progresso = Progresso() if progresso is None else progresso
        self.fase1 = dominio_fase1.Fase1() if fase1 is None else fase1
        self.partidas = {}  # uma por fase (na 3, uma por cenário), retomadas na volta
        self.execucoes = ListaDupla()  # as buscas do Resolver neste processo
        self.relatorio = None  # o último relatório de encerramento da Fase 5


def modo_texto(fase1=None, progresso=None):
    """Menus e fases pela entrada padrão; o fim da entrada (ou Ctrl+C) encerra o jogo.

    `fase1` e `progresso` trocam o arquivo da Fase 1 e os selos do começo.
    """
    jogo = _Jogo(fase1, progresso)
    acoes = {"1": _menu_jogar, "2": _menu_resolver, "3": _menu_instrucoes, "4": _menu_resultados}
    try:
        while True:
            opcao = _escolher(telas.tela_inicial(MENU_INICIAL), [n for n, _ in MENU_INICIAL])
            if opcao == "0":
                return 0
            if opcao is not None:
                acoes[opcao](jogo)
    except (EOFError, KeyboardInterrupt):
        print()
        return 0


def _escolher(tela, opcoes, submenu=False):
    """Mostra o menu e devolve a opção digitada; None, com o aviso, se ela não existe."""
    print(tela)
    opcao = _ler("Escolha: ").lower()
    if submenu and opcao == "voltar":
        opcao = "0"
    if opcao in opcoes:
        return opcao
    print(f"opção inválida: escolha {', '.join(opcoes[:-1])} ou {opcoes[-1]}")
    return None


def _ler(convite):
    return input(convite).strip()


def _nova_partida(numero, fase, progresso):
    """Partida da fase `numero`, com cada jogada anotada no log do progresso."""
    return SessaoManual(fase, progresso, ao_registrar=functools.partial(progresso.registrar,
                                                                         numero))


def _normalizar(texto):
    """Minúsculas, sem acento e com um espaço entre as palavras: "Critério  Zona" vira
    "criterio zona". O jogador escreve como a tela mostra; os comandos não têm acento."""
    decomposto = unicodedata.normalize("NFD", " ".join(texto.split()).lower())
    return "".join(letra for letra in decomposto if not unicodedata.combining(letra))


def _comando_desconhecido(linha):
    print(f"comando desconhecido: {linha} (use ajuda)")


# 1 Jogar

def _menu_jogar(jogo):
    fases = {
        "1": lambda: _fase_do_arquivo(jogo.fase1, jogo.partidas, jogo.progresso),
        "2": lambda: _fase_da_custodia(jogo.partidas, jogo.progresso),
        "3": lambda: _fase_do_mapa(jogo.partidas, jogo.progresso),
        "4": lambda: _fase_do_cofre(jogo.partidas, jogo.progresso),
        "5": lambda: _fase_da_auditoria(jogo),
        "6": lambda: print(jogo.progresso.texto_do_cofre()),
        "s": lambda: _salvar(jogo.progresso),
        "c": lambda: _carregar(jogo),
    }
    while True:
        itens = _itens_de_jogar(jogo.progresso)
        opcao = _escolher(telas.tela_menu(itens, jogo.progresso.selos), [n for n, _ in itens],
                          submenu=True)
        if opcao == "0":
            return
        if opcao is not None:
            fases[opcao]()


def _itens_de_jogar(progresso):
    """As fases na ordem da narrativa (a ordem não é imposta), o Cofre e o progresso."""
    trava = progresso.motivo_da_trava()
    situacao = "aberta" if trava is None else f"travada · {trava}"
    return (("1", "Fase 1 — O Arquivo Embaralhado"), ("2", dominio_fase2.MENSAGENS["titulo"]),
            ("3", "Fase 3 — O Mapa das Seções"), ("4", dominio_fase4.MENSAGENS["titulo"]),
            ("5", f"{dominio_fase5.MENSAGENS['titulo']} ({situacao})"),
            ("6", "Cofre de Verificação"), ("s", "salvar progresso"),
            ("c", "carregar progresso"), ("0", "voltar"))


def _salvar(progresso):
    print(progresso.salvar_como(_ler("Nome do progresso: "))[1])


def _carregar(jogo):
    print(texto_dos_salvos())
    carregado, mensagem = jogo.progresso.carregar_como(_ler("Nome do progresso: "))
    print(mensagem)
    if carregado and not jogo.progresso.fase5_liberada():
        jogo.partidas.pop("5", None)  # a auditoria só existe com os selos 1 a 4


# 2 Resolver

def _menu_resolver(jogo):
    while True:
        cenario = _perguntar("Cenário", _cenarios_do_resolver())
        if cenario is None:
            return
        algoritmo = _perguntar("Algoritmo", list(ALGORITMOS))
        if algoritmo is None:
            return
        politica = _perguntar("Política", list(POLITICAS))
        while politica is not None:
            recusa = _recusa_da_politica(cenario, algoritmo, politica)
            if recusa is None:
                break
            print(recusa)
            politica = _perguntar("Política", list(POLITICAS))
        arvore = None if politica is None else _perguntar("Mostrar a árvore de busca", ["s", "n"])
        if arvore is None:
            return
        try:
            metricas = _executar_busca(cenario, algoritmo, politica, arvore == "s")
        except (ErroCarga, ErroCenario, dominio_fase2.ErroCustodia) as erro:
            print(erro)
            continue
        jogo.execucoes.inserir_fim({"cenario": cenario, "algoritmo": algoritmo,
                                    "politica": politica, **metricas})


def _perguntar(pergunta, opcoes):
    """A opção digitada, repetindo a pergunta até valer; None para voltar."""
    while True:
        texto = _ler(f"{pergunta} ({', '.join(opcoes)}) ou voltar: ").lower()
        texto = SINONIMOS.get(texto, texto)
        if texto == "voltar":
            return None
        if texto in opcoes:
            return texto
        print(f"opção inválida: escolha {', '.join(opcoes)} ou voltar")


# 3 Instruções e 4 Resultados

def _menu_instrucoes(jogo):
    while True:
        fase = _perguntar("Fase", ["1", "2", "3", "4", "5"])
        if fase is None:
            return
        _mostrar_instrucoes(int(fase))


def _mostrar_instrucoes(numero):
    """O texto de `3 Instruções` e de `ajuda` na fase."""
    try:
        print(telas.texto_instrucoes_da_fase(numero))
    except (ErroCarga, ErroCenario, dominio_fase2.ErroCustodia) as erro:
        print(erro)


def _menu_resultados(jogo):
    paginas = {
        "1": lambda: relatorio_final.texto_execucoes(jogo.execucoes.iterar()),
        "2": relatorio_final.texto_benchmark,
        "3": lambda: relatorio_final.texto_tabela(relatorio_final.tabela_bfs_dfs()),
        "4": lambda: relatorio_final.texto_do_ultimo_relatorio(jogo.relatorio),
        "5": relatorio_final.texto_uso_iag,
    }
    while True:
        opcao = _escolher(telas.tela_resultados(MENU_RESULTADOS),
                          [n for n, _ in MENU_RESULTADOS], submenu=True)
        if opcao == "0":
            return
        if opcao is not None:
            print(paginas[opcao]())


# Fases

def _fase_do_mapa(partidas, progresso):
    aceitos = ", ".join(CENARIOS_DO_MAPA)
    while True:
        escolha = _ler(f"Cenário ({aceitos}) ou voltar: ").lower()
        if escolha == "voltar":
            return
        if escolha in CENARIOS_DO_MAPA:
            break
        print(f"cenário desconhecido: {escolha} (aceitos: {aceitos})")
    if ("3", escolha) not in partidas:
        partidas["3", escolha] = _nova_partida(3, carregar_cenario(escolha), progresso)
    partida = partidas["3", escolha]
    print(dominio_mapa.MENSAGENS["abertura"])
    resposta = None
    print(telas.tela_mapa(partida, progresso.selos))
    while True:
        palavras = _ler("> ").split()
        if not palavras:
            continue
        comando = _normalizar(" ".join(palavras))
        if comando == "voltar":
            return
        if comando == "ajuda":
            _mostrar_instrucoes(3)
            continue
        if comando == "desfazer":
            resposta = partida.desfazer()
        elif comando == "reiniciar":
            resposta = partida.reiniciar()
        elif comando != "estado":
            destino = _destino(palavras, partida.fase)
            if destino is None:
                _comando_desconhecido(" ".join(palavras))
                continue
            resposta = partida.jogar({"tipo": "MOVER", "destino": destino})
        print(telas.tela_mapa(partida, progresso.selos, resposta))


def _destino(palavras, mapa):
    """O vértice pedido em "B" ou "mover B", em qualquer caixa; None se não for uma jogada."""
    if len(palavras) == 2 and _normalizar(palavras[0]) == "mover":
        return palavras[1].upper()  # um vértice errado é recusado pelas regras
    if len(palavras) == 1 and palavras[0].upper() in mapa.vertices:
        return palavras[0].upper()
    return None


def _fase_da_custodia(partidas, progresso):
    """Fase 2 no terminal: lê os comandos e mostra o que as regras respondem."""
    if "2" not in partidas:
        try:
            fase = dominio_fase2.carregar_custodia()
        except dominio_fase2.ErroCustodia as erro:
            print(erro)
            return
        partidas["2"] = _nova_partida(2, fase, progresso)
    partida = partidas["2"]
    print(dominio_fase2.MENSAGENS["abertura"])
    print(telas.tela_custodia(partida, progresso.selos))
    print("Digite ajuda para ver os comandos.")
    while True:
        linha = _ler("> ")
        if not linha:
            continue
        comando = _normalizar(linha)
        if comando == "voltar":
            return
        if comando == "ajuda":
            _mostrar_instrucoes(2)
            continue
        if comando == "consultar":
            print(telas.tela_consulta(partida.estado))
            continue
        if comando == "dica":
            _, texto = partida.fase.dica(partida.estado)
            print(f"Dica: {texto}")
            continue
        resposta = None
        if comando == "desfazer":
            resposta = partida.desfazer()
        elif comando == "reiniciar":
            resposta = partida.reiniciar()
        elif comando in TRANSFERENCIAS_NO_TEXTO:
            resposta = partida.jogar({"tipo": comando.upper()})
        elif comando != "estado":
            _comando_desconhecido(linha)
            continue
        print(telas.tela_custodia(partida, progresso.selos, resposta))


def _fase_do_cofre(partidas, progresso):
    """Fase 4 no terminal: o quiz dos estados e as rotações da AVL."""
    if "4" not in partidas:
        try:
            fase = dominio_fase4.Fase4()
        except ErroCenario as erro:
            print(erro)
            return
        partidas["4"] = _nova_partida(4, fase, progresso)
    partida = partidas["4"]
    print(dominio_fase4.MENSAGENS["abertura"])
    print(telas.tela_cofre(partida, progresso.selos))
    print("Digite ajuda para ver os comandos.")
    while True:
        linha = _ler("> ")
        if not linha:
            continue
        comando = _normalizar(linha)
        if comando == "voltar":
            return
        if comando == "ajuda":
            _mostrar_instrucoes(4)
            continue
        if comando == "relatorio":
            print(telas.texto_relatorio_do_cofre(partida.fase.relatorio()))
            continue
        resposta, eventos = None, []
        if comando == "desfazer":
            resposta = partida.desfazer()
        elif comando == "reiniciar":
            resposta = partida.reiniciar()
        elif comando in ACOES_DO_COFRE:
            resposta = partida.jogar(ACOES_DO_COFRE[comando], ao_evento=eventos.append)
        elif comando != "estado":
            _comando_desconhecido(linha)
            continue
        print(telas.tela_cofre(partida, progresso.selos, resposta, eventos))


def _fase_da_auditoria(jogo):
    """Fase 5 no terminal: lote, ordenação, custódia, rota e o relatório."""
    trava = jogo.progresso.motivo_da_trava()
    if trava is not None:
        print(dominio_fase5.MENSAGENS["travada"].format(faltantes=trava))
        return
    try:
        if "5" not in jogo.partidas:
            registrar = functools.partial(jogo.progresso.registrar, 5)
            jogo.partidas["5"] = dominio_fase5.SessaoFase5(jogo.progresso, ao_registrar=registrar)
        mapa = carregar_cenario("s3")  # só para reconhecer o vértice digitado
    except (ErroCarga, ErroCenario) as erro:
        print(erro)
        return
    partida = jogo.partidas["5"]
    print(dominio_fase5.MENSAGENS["abertura"])
    print(telas.tela_auditoria(partida, jogo.progresso.selos, relatorio=jogo.relatorio))
    print("Digite ajuda para ver os comandos.")
    while True:
        linha = _ler("> ")
        if not linha:
            continue
        comando = _normalizar(linha)
        if comando == "voltar":
            return
        if comando == "ajuda":
            _mostrar_instrucoes(5)
            continue
        resposta = None
        if comando == "desfazer":
            resposta = partida.desfazer()
        elif comando == "reiniciar":
            resposta = partida.reiniciar()
        elif comando != "estado":
            acao = _acao_da_auditoria(linha, list(partida.lotes), mapa)
            if acao is None:
                _comando_desconhecido(linha)
                continue
            resposta = partida.jogar(acao)
            if resposta.resultado == "OBJETIVO":
                jogo.relatorio = relatorio_final.montar_relatorio(partida)
        print(telas.tela_auditoria(partida, jogo.progresso.selos, resposta, jogo.relatorio))


def _acao_da_auditoria(linha, lotes, mapa):
    """A ação da Fase 5 pedida pela linha digitada, ou None se não for uma jogada."""
    palavras = linha.split()
    comando = _normalizar(palavras[0])
    if comando == "lote" and len(palavras) > 1:
        return {"tipo": "SELECIONAR", "lote": _lote_digitado(" ".join(palavras[1:]), lotes)}
    if comando == "ordenar":
        algoritmo = _normalizar(palavras[1]) if len(palavras) > 1 else ""
        campos = _normalizar(" ".join(palavras[2:]))
        criterio = [campo.strip() for campo in campos.split(",")] if campos else []
        return {"tipo": "ORDENAR", "algoritmo": algoritmo, "criterio": criterio}
    if comando in TRANSFERENCIAS_NO_TEXTO and len(palavras) == 1:
        return {"tipo": comando.upper()}
    destino = _destino(palavras, mapa)
    return None if destino is None else {"tipo": "MOVER", "destino": destino}


def _lote_digitado(texto, lotes):
    """O lote pelo número na lista ou pelo nome, em qualquer caixa e com ou sem acento; senão o
    próprio texto."""
    por_numero = {str(numero): nome for numero, nome in enumerate(lotes, start=1)}
    if texto in por_numero:
        return por_numero[texto]
    return next((nome for nome in lotes if _normalizar(nome) == _normalizar(texto)), texto)


def _fase_do_arquivo(fase, partidas, progresso):
    """Fase 1 no terminal: lê os comandos e mostra o que as regras respondem."""
    if "1" not in partidas:
        try:
            partidas["1"] = _nova_partida(1, fase, progresso)  # o começo lê o arquivo
        except ErroCarga as erro:
            print(erro)
            return
    partida = partidas["1"]
    print(dominio_fase1.MENSAGENS["abertura"])
    print("Digite ajuda para ver os comandos.")
    print(telas.tela_arquivo(partida, progresso.selos))
    while True:
        linha = _ler("> ")
        if not linha:
            continue
        comando = _normalizar(linha)
        if comando == "voltar":
            return
        if comando == "ajuda":
            _mostrar_instrucoes(1)
            continue
        resposta, marcadas = None, ()
        if comando == "desfazer":
            resposta = partida.desfazer()
        elif comando == "reiniciar":
            resposta = partida.reiniciar()
        elif comando != "estado":
            acao = _acao_do_arquivo(linha)
            if acao is None:
                _comando_desconhecido(linha)
                continue
            resposta = partida.jogar(acao)
            if acao["tipo"] == "VALIDAR":
                marcadas = _par_recusado(partida, resposta)
        print(telas.tela_arquivo(partida, progresso.selos, resposta, marcadas))


def _acao_do_arquivo(linha):
    """A ação do domínio pedida pela linha digitada, ou None se não for uma jogada da Fase 1."""
    comando, *resto = _normalizar(linha).split(maxsplit=1)
    argumento = resto[0] if resto else ""
    if comando == "criterio":
        campos = [campo.strip() for campo in argumento.split(",")] if argumento else []
        return {"tipo": "ESCOLHER_CRITERIO", "campos": campos}
    if comando == "algoritmo":
        return {"tipo": "ESCOLHER_ALGORITMO", "algoritmo": argumento}
    if comando == "reembaralhar":
        return {"tipo": "REEMBARALHAR", "seed": _inteiro(argumento)}
    if comando in ACOES_SEM_ARGUMENTO and not argumento:
        return {"tipo": ACOES_SEM_ARGUMENTO[comando]}
    return None


def _inteiro(texto):
    """O número digitado; se não for um inteiro, o próprio texto, que as regras recusam."""
    try:
        return int(texto)
    except ValueError:
        return texto


def _par_recusado(partida, resposta):
    """Posições do par que o VALIDAR recusou por estar fora de ordem, para a tela marcar."""
    erro = dominio_fase1.diagnosticar(partida.estado.vetor)
    if erro is None or resposta.motivo != erro["mensagem"]:
        return ()
    return erro["posicao"], erro["posicao"] + 1
