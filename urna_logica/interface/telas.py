"""Telas de texto: só mostram o que o domínio e os algoritmos devolvem; nenhuma regra mora aqui."""

from urna_logica.algoritmos.busca import linhas_da_arvore, nos_por_nivel
from urna_logica.dominio import fase1 as dominio_fase1
from urna_logica.dominio import fase2 as dominio_fase2
from urna_logica.dominio import fase4 as dominio_fase4
from urna_logica.dominio import fase5 as dominio_fase5
from urna_logica.dominio import instrucoes as dominio_instrucoes
from urna_logica.dominio.progresso import SELOS
from urna_logica.estruturas.avl import AVL
from urna_logica.relatorios import relatorio_final

METRICAS_NO_TEXTO = ("descobertos", "visitados", "expandidos", "duplicados", "max_fronteira",
                     "prof_max", "comprimento", "energia_gasta")
CASOS_DE_ROTACAO = ("LL", "RR", "LR", "RL")
LIMITE_DA_ARVORE = 40  # linhas da árvore de busca que o resolver escreve (design §7.7)
ARVORE_GRANDE = 100  # mais nós que isso (S3): só a contagem por nível, sem o texto indentado
VISITA_LONGA = 100  # mais visitados que isso: a tela mostra o total e só o começo da ordem
VISITADOS_NA_TELA = 20
ANALISE_NO_TEXTO = (("alcancaveis", "estados alcançáveis"),
                    ("minimo_de_acoes", "ações na solução mínima"),
                    ("solucoes_minimas", "soluções mínimas"),
                    ("sem_acao_valida", "estados sem ação válida"),
                    ("sem_saida", "estados sem saída"))

# Desenho fixo de cada cenário; [AUT] marca a porta que exige AUT.
DESENHOS = {
    "s0": r"""
   A ----- B --[AUT]-- F
           |
           D (AUT)
""".strip("\n"),
    "s1": r"""
   A ----- B ----- D (AUT) --[AUT]-- F
   |               |                 |
   |               |               [AUT]
   |               |                 |
   C --------------+                 |
   |                                 |
   +----------- E (SEQ) -------------+
""".strip("\n"),
    "s2": r"""
   H (PAINEL) -------------------[AUT]---------+
   |                                           |
   A ----- B --[PAINEL]-- D (AUT) ----[AUT]--- F
   |                      |
   |                    [SEQ]
   |                      |
   C --------[SEQ]------- G
   |                      |
   E (SEQ) ----[SEQ]------+
""".strip("\n"),
}

def tela_inicial(itens):
    """O menu do RF01; `itens` são pares (opção, título)."""
    return "\n".join(["", "URNA LÓGICA", *_linhas_das_opcoes(itens)])


def tela_resultados(itens):
    return "\n".join(["", "RESULTADOS", *_linhas_das_opcoes(itens)])


def tela_menu(itens, selos):
    """O menu Jogar, com os selos; `itens` são pares (opção, título)."""
    return "\n".join(["", f"URNA LÓGICA — modo texto   {barra_de_selos(selos)}",
                      *_linhas_das_opcoes(itens)])


def _linhas_das_opcoes(itens):
    return [f"  {opcao}  {titulo}" for opcao, titulo in itens]


def barra_de_selos(selos):
    return "".join(f"[{numero}{'✓' if numero in selos else ' '}]" for numero in SELOS)


def desenho(mapa):
    """Desenho do cenário; sem um desenho próprio, a lista de conexões e portas."""
    if mapa.id in DESENHOS:
        return DESENHOS[mapa.id]
    conexoes = ", ".join(f"{u}-{v}" for u, v in mapa.arestas)
    return f"Conexões: {conexoes}\nPortas: {', '.join(mapa.portas) or 'nenhuma'}"


def tela_mapa(partida, selos, resposta=None):
    """Tela da Fase 3 para a sessão `partida`; `resposta` é a da última jogada."""
    mapa = partida.fase
    linhas = [
        "",
        f"FASE 3 · O MAPA DAS SEÇÕES   {barra_de_selos(selos)}",
        mapa.titulo,
        "",
        desenho(mapa),
        "",
        *_linhas_da_ficha(partida),
    ]
    if resposta is not None:
        linhas.append(f"Resultado: {texto_resposta(resposta)}")
    if partida.concluida:
        linhas += [mapa.texto_da_conclusao(), "Use reiniciar para jogar de novo ou voltar."]
    return "\n".join(linhas)


def _linhas_da_ficha(partida):
    """Estado, posição, pistas, portas, energia, trilha e saídas de uma partida no mapa."""
    mapa, estado = partida.fase, partida.estado
    cheia = "█" * estado.energia + "░" * (mapa.energia_inicial - estado.energia)
    linhas = [
        f"Estado: {mapa.rotulo(estado)}",
        f"Posição: {estado.pos} — {mapa.nome(estado.pos)}",
        f"Pistas: {', '.join(estado.pistas) or 'nenhuma'}",
        f"Portas liberadas: {', '.join(estado.portas) or 'nenhuma'}",
        f"Energia: {cheia} {estado.energia} de {mapa.energia_inicial}",
        "Trilha: " + " → ".join([mapa.inicio, *partida.trilha.iterar()]),
        "Saídas:",
    ]
    return linhas + [f"  {acao['destino']}: {'livre' if ok else motivo}"
                     for acao, ok, motivo in partida.saidas()]


def tela_arquivo(partida, selos, resposta=None, marcadas=()):
    """Tela da Fase 1; `marcadas` são as posições (a partir de 0) do par fora de ordem."""
    estado = partida.estado
    linhas = [
        "",
        f"FASE 1 · O ARQUIVO EMBARALHADO   {barra_de_selos(selos)}",
        f"Regra: {dominio_fase1.MENSAGENS['regra']}",
        "",
        *_tabela_de_registros(estado.vetor, marcadas),
    ]
    linhas += [
        f"semente: {estado.seed}",
        f"critério: {', '.join(estado.criterio) if estado.criterio else 'nenhum'}",
        f"algoritmo: {estado.algoritmo or 'nenhum'}",
        _linha_da_ordenacao(estado.ultima_ordenacao),
    ]
    if estado.ultima_comparacao:
        linhas.append("comparação dos três na lista atual (em cópias; a lista não muda):")
        linhas.append("  algoritmo  comparações  movimentações  tempo (ms)")
        linhas += [f"  {medida['algoritmo'].capitalize():<9}  {medida['comparacoes']:>11}  "
                   f"{medida['movimentacoes']:>13}  {medida['tempo_ms']:>10.3f}"
                   for medida in estado.ultima_comparacao]
    if resposta is not None:
        linhas.append(f"Resultado: {texto_resposta(resposta)}")
    if partida.concluida:
        linhas.append(dominio_fase1.MENSAGENS["sucesso"])
        linhas.append("Use reiniciar para jogar de novo ou voltar.")
    return "\n".join(linhas)


def _tabela_de_registros(vetor, marcadas=()):
    """O vetor numerado; `marcadas` são as posições (a partir de 0) do par fora de ordem."""
    linhas = [" nº  id_registro  zona  secao  opcao  timestamp  status"]
    for posicao, registro in enumerate(vetor):
        marca = "  <-- fora de ordem" if posicao in marcadas else ""
        linha = (f"{posicao + 1:>3}  {registro.id_registro:<11}  {registro.zona:<4}  "
                 f"{registro.secao:<5}  {registro.opcao:<5}  {registro.timestamp:<9}  "
                 f"{registro.status:<10}{marca}")
        linhas.append(linha.rstrip())
    return linhas


def _linha_da_ordenacao(placar):
    if placar is None:
        return "última ordenação: nenhuma"
    return (f"última ordenação · comparações: {placar['comparacoes']} · "
            f"movimentações: {placar['movimentacoes']} · tempo: {placar['tempo_ms']:.3f} ms")


ULTIMAS_ACOES = 5  # quantas ações do histórico a tela da Fase 2 mostra (design §6.3)

def tela_custodia(partida, selos, resposta=None):
    """Tela da Fase 2 (design §6.3): as quatro estruturas, a esperada e as últimas ações."""
    estado = partida.estado
    linhas = [
        "",
        f"FASE 2 · A CENTRAL DE TRIAGEM   {barra_de_selos(selos)}",
        partida.fase.titulo,
        "",
        f"Fila: frente → [{' '.join(estado.fila.iterar())}] ← fim",
        f"Pilha temporária (capacidade {estado.capacidade}), do topo para a base:",
        *_linhas_da_pilha(estado.pilha),
        f"Custódia: {_texto_da_custodia(estado.lista)}",
        f"Arquivo: {_texto_do_arquivo(estado.arquivo)}",
        _linha_da_esperada(estado),
        f"Últimas ações: {_ultimas_acoes(partida.historico)}",
    ]
    if resposta is not None:
        linhas.append(f"Resultado: {texto_resposta(resposta)}")
    if partida.concluida:
        linhas.append(dominio_fase2.MENSAGENS["sucesso"])
        linhas.append("Use reiniciar para jogar de novo ou voltar.")
    return "\n".join(linhas)


def tela_consulta(estado):
    """O que o `consultar` mostra: só lê, não entra no histórico (design §6.1)."""
    mensagens = dominio_fase2.MENSAGENS
    frente = mensagens["fila_vazia"] if estado.fila.vazia() else estado.fila.frente()
    topo = mensagens["pilha_vazia"] if estado.pilha.vazia() else estado.pilha.topo()
    return "\n".join([
        "Consulta (nada muda):",
        f"  frente da fila: {frente}",
        f"  topo da pilha: {topo}",
        f"  custódia: {_texto_da_custodia(estado.lista)}",
        f"  arquivo: {_texto_do_arquivo(estado.arquivo)}",
        f"  {_linha_da_esperada(estado)}",
    ])


def _linhas_da_pilha(pilha):
    linhas = [f"  {item}" for item in pilha.iterar()]  # do topo para a base
    if not linhas:
        return ["  vazia"]
    linhas[0] += "  ← topo"
    return linhas


def _texto_da_custodia(lista):
    if not lista.tamanho():
        return "vazia"
    itens = " ⇄ ".join(lista.iterar())
    return f"{itens}   (início: {lista.primeiro()} · fim: {lista.ultimo()})"


def _texto_do_arquivo(arquivo):
    return ", ".join(arquivo.iterar()) or "vazio"


def _linha_da_esperada(estado):
    esperada = estado.esperada()
    if esperada is None:
        return dominio_fase2.MENSAGENS["esperada_nenhuma"]
    return f"esperada: {esperada}"


def _ultimas_acoes(historico):
    """As ações mais recentes do histórico da sessão, da mais antiga para a mais recente."""
    recentes = []
    for tipo, item, _, _ in historico.iterar():  # do topo: a mais recente vem primeiro
        recentes.append(f"{tipo}({item})")
        if len(recentes) == ULTIMAS_ACOES:
            break
    return ", ".join(reversed(recentes)) or "nenhuma"


COMANDOS_DO_COFRE = dominio_instrucoes.bloco_de_comandos(4)


def tela_cofre(partida, selos, resposta=None, eventos=()):
    """Tela da Fase 4: a parte aberta, com o que o domínio deixa ver (design §8.4)."""
    fase, estado = partida.fase, partida.estado
    textos = dominio_fase4.MENSAGENS
    linhas = ["", f"{textos['sobretitulo']}   {barra_de_selos(selos)}"]
    if estado.parte == "A":
        linhas.append(textos["parte_a"])
        linhas += _cofre_parte_a(fase.visao(estado)["parte_a"], estado.pergunta)
    else:
        linhas.append(textos["parte_b"])
        linhas += _cofre_parte_b(fase.visao(estado)["parte_b"], fase.acabaram(estado))
    linhas += [textos["tela_rotacao"].format(caso=e["caso"], no=dominio_fase4.texto_da_chave(
        e["no"])) for e in eventos if e["t"] == "rotacao"]
    falta = fase.parte_que_falta(estado)
    if falta is not None and falta != estado.parte:  # a parte aberta já está completa
        linhas.append(textos[f"tela_falta_{falta.lower()}"])
    if resposta is not None:
        linhas.append(linha_do_resultado(resposta))
    if partida.concluida:
        linhas += [textos["sucesso"], textos["tela_concluida"]]
    return "\n".join(linhas)


def _cofre_parte_a(parte, pergunta):
    textos = dominio_fase4.MENSAGENS
    linhas = [textos["tela_par"].format(numero=parte["indice"], total=parte["total"],
                                        cenario=parte["cenario"])]
    for numero, (estado, rota) in enumerate(zip(parte["estados"], parte["rotas"]), start=1):
        linhas.append(textos["tela_estado"].format(numero=numero, rotulo=estado["rotulo"],
                                                   rota=rota))
    if parte["revelado"]:
        revelados = zip(parte["chaves"], parte["movimentos"])
        linhas += [textos["tela_chave"].format(
            numero=numero, chave=dominio_fase4.texto_da_chave(chave),
            movimentos=dominio_fase4.texto_dos_destinos(movimentos))
            for numero, (chave, movimentos) in enumerate(revelados, start=1)]
        componentes = ", ".join(textos[f"componente_{indice}"] for indice in parte["difere"])
        linhas.append(textos["tela_difere"].format(
            componentes=componentes or textos["tela_nada_difere"]))
    if pergunta is not None:
        linhas.append(textos["tela_pergunta"].format(
            pergunta=parte["pergunta"], comandos=textos[f"comandos_{pergunta}"]))
    elif parte["indice"] < parte["total"]:
        linhas.append(textos["tela_proximo"])
    else:
        linhas.append(textos["tela_pares_completos"])
    linhas.append(textos["tela_acertos"].format(acertos=len(parte["acertos"]),
                                                total=parte["total"]))
    return linhas


def _cofre_parte_b(parte, acabaram):
    textos = dominio_fase4.MENSAGENS
    chaves = ", ".join(dominio_fase4.texto_da_chave(chave) for chave in parte["chaves"])
    linhas = [
        textos["tela_sequencia"].format(numero=parte["sequencia"], total=parte["total"],
                                        chaves=chaves),
        textos["tela_inseridas"].format(inseridas=parte["inseridas"], total=len(parte["chaves"])),
        textos["tela_arvore"],
        _cofre_arvore(parte["arvore"], "  "),
    ]
    if parte["pendente"] is not None:
        no = dominio_fase4.texto_da_chave(parte["pendente"]["no"])
        linhas.append(textos["tela_pendente"].format(no=no))
    else:
        linhas.append(textos["tela_sequencias_completas" if acabaram else "tela_use_inserir"])
    casos = ", ".join(parte["identificadas"]) or textos["nenhum"]
    linhas.append(textos["tela_identificadas"].format(casos=casos))
    return linhas


def _cofre_arvore(nos, margem):
    """O desenho da AVL, um nó por linha com h e fb, recuado por `margem`."""
    if not nos:
        return margem + dominio_fase4.MENSAGENS["tela_arvore_vazia"]
    em_texto = [{**no, "chave": dominio_fase4.texto_da_chave(no["chave"])} for no in nos]
    return "\n".join(margem + linha for linha in AVL().desenhar(em_texto).splitlines())


def _cofre_notacao(nos):
    """A árvore numa linha, como 30(20(10,25),40(—,50)); — marca a vaga que tem irmão."""
    por_chave = {no["chave"]: no for no in nos}

    def escrever(chave):
        if chave is None:
            return "—"
        no, texto = por_chave[chave], dominio_fase4.texto_da_chave(chave)
        if no["esq"] is None and no["dir"] is None:
            return texto
        return f"{texto}({escrever(no['esq'])},{escrever(no['dir'])})"

    return escrever(nos[0]["chave"]) if nos else "—"


def texto_relatorio_do_cofre(relatorio):
    """O relatório da Fase 4 (T-F4-10), com os textos do domínio."""
    textos = dominio_fase4.MENSAGENS
    sequencia = ", ".join(str(chave) for chave in relatorio["sequencia"])
    linhas = ["", textos["relatorio_titulo"].format(sequencia=sequencia)]
    for numero, rotacao in enumerate(relatorio["rotacoes"], start=1):
        linhas += [
            textos["relatorio_rotacao"].format(numero=numero, caso=rotacao["caso"],
                                               no=rotacao["no"], chave=rotacao["inserida"]),
            textos["relatorio_antes"], _cofre_arvore(rotacao["antes"], "    "),
            textos["relatorio_depois"], _cofre_arvore(rotacao["depois"], "    "),
        ]
    linhas.append(textos["relatorio_final"].format(
        notacao=_cofre_notacao(relatorio["arvore"]), altura=relatorio["altura"]))
    linhas += [textos["relatorio_achado" if busca["achou"] else "relatorio_nao_achado"].format(
        chave=busca["chave"], passos=busca["passos"]) for busca in relatorio["buscas"]]
    linhas.append(textos["relatorio_duplicados"].format(total=len(relatorio["duplicados"])))
    linhas += [textos["relatorio_duplicado"].format(estado=repetido["estado"],
                                                    origem=repetido["origem"])
               for repetido in relatorio["duplicados"]]
    return "\n".join(linhas)


def tela_auditoria(partida, selos, resposta=None, relatorio=None):
    """Tela da Fase 5: as etapas, com a atual marcada, e o que a etapa precisa (design §11.2).

    `relatorio` é o que `relatorio_final.montar_relatorio` devolveu no encerramento.
    """
    etapas = " → ".join(f"[{nome}]" if etapa == partida.etapa else nome
                        for etapa, nome in dominio_fase5.NOMES_DAS_ETAPAS.items())
    linhas = ["", f"FASE 5 · A AUDITORIA FINAL   {barra_de_selos(selos)}", f"Etapas: {etapas}", ""]
    if partida.etapa == "LOTE":
        linhas.append("Escolha o lote a auditar (lote <número ou nome>):")
        linhas += [f"  {numero}  {nome}" for numero, nome in enumerate(partida.lotes, start=1)]
    elif partida.etapa == "ORDENACAO":
        linhas += _auditoria_ordenacao(partida)
    elif partida.etapa == "CUSTODIA":
        linhas += _auditoria_custodia(partida)
    elif partida.etapa == "ROTA":
        linhas += _auditoria_rota(partida)
    else:
        linhas.append(relatorio_final.texto_relatorio(relatorio))
    if resposta is not None:
        linhas.append(linha_do_resultado(resposta))
    if partida.concluida:
        if partida.relatorio.consistente:
            linhas.append(dominio_fase5.MENSAGENS["sucesso"])
        else:
            linhas.append(dominio_fase5.MENSAGENS["pendente"])
        linhas.append("Use reiniciar para auditar de novo ou voltar.")
    return "\n".join(linhas)


def _auditoria_ordenacao(partida):
    tentativa = partida.ordenacao
    linhas = [f"Lote {partida.lote.nome}: {len(partida.registros)} registros.",
              f"Regra: {dominio_fase1.MENSAGENS['regra']}"]
    if tentativa is None:
        linhas += _tabela_de_registros(partida.registros)
    else:
        posicao = tentativa["primeiro_erro"]
        marcadas = () if posicao is None else (posicao, posicao + 1)
        linhas.append(f"Última tentativa: {tentativa['algoritmo']} por "
                      f"{', '.join(tentativa['criterio'])}")
        linhas += _tabela_de_registros(tentativa["vetor"], marcadas)
    return linhas + ["Use ordenar <algoritmo> <campos separados por vírgula>."]


def _auditoria_custodia(partida):
    mapa = dominio_fase5.montar_s3(partida.cadeia, partida.locais)
    custodia = partida.sessao_custodia.estado
    linhas = ["Evidências (registros DIVERGENTE do lote, na ordem de auditoria):"]
    for rotulo, registro, local in partida.evidencias:
        destino = (f"local {local} ({mapa.nome(local)})" if local
                   else "seção fora do mapa: não entra na cadeia")
        linhas.append(f"  {rotulo}  {registro.id_registro}  zona {registro.zona}  "
                      f"seção {registro.secao}  {registro.timestamp}  {destino}")
    return linhas + [
        f"Cadeia (por horário): {' → '.join(partida.cadeia)} · "
        f"locais {' → '.join(partida.locais)}",
        f"Fila: frente → [{' '.join(custodia.fila.iterar())}] ← fim",
        f"Pilha temporária (capacidade {custodia.capacidade}), do topo para a base:",
        *_linhas_da_pilha(custodia.pilha),
        f"Custódia: {_texto_da_custodia(custodia.lista)}",
        f"Arquivo: {_texto_do_arquivo(custodia.arquivo)}",
        _linha_da_esperada(custodia),
    ]


def _auditoria_rota(partida):
    mapa, ficha = partida.sessao_rota.fase, partida.sessao_rota.estado
    guardam = [f"{v} ({mapa.pista(v) or mapa.mecanismo(v)})"
               for v in mapa.vertices if mapa.pista(v) or mapa.mecanismo(v)]
    locais = " · ".join(f"{rotulo} em {local} ({mapa.nome(local)})"
                        for rotulo, local in zip(partida.cadeia, partida.locais))
    alcancadas = ", ".join(partida.cadeia[:ficha.k]) or "nenhuma"
    faltam = ", ".join(partida.cadeia[ficha.k:]) or "nenhuma"
    return [
        f"Custódia confirmada para o lote {partida.confirmacao[0]}: "
        f"{' → '.join(partida.confirmacao[3])}.",
        mapa.titulo,
        desenho(mapa),
        f"Pistas e mecanismos: {', '.join(guardam)}",
        f"Locais da cadeia, na ordem: {locais}",
        "",
        *_linhas_da_ficha(partida.sessao_rota),
        f"Cadeia: alcançadas: {alcancadas} · faltam: {faltam}",
    ]


def linha_do_resultado(resposta):
    return f"Resultado: {texto_resposta(resposta)}"


def texto_resposta(resposta):
    if resposta.motivo:
        return f"{resposta.resultado}: {resposta.motivo}"
    if resposta.aviso:
        return f"{resposta.resultado} · {resposta.aviso}"
    return resposta.resultado


def texto_instrucoes_da_fase(numero):
    """O que `3 Instruções` e `ajuda` mostram: o texto do domínio e o exemplo jogado à parte."""
    exemplo = dominio_instrucoes.instrucoes(numero)["exemplo"]
    partida = dominio_instrucoes.sessao_de_exemplo(numero)
    linhas = [dominio_instrucoes.texto_instrucoes(numero),
              f"Exemplo ({exemplo['cenario']}), jogado numa partida à parte:"]
    linhas += [f"- {texto_do_comando(acao)} → {_resposta_do_exemplo(partida.jogar(acao))}"
               for acao in exemplo["acoes"]]
    return "\n".join(linhas)


# Ações que se digitam só com o nome do comando, sem argumento.
COMANDOS_SEM_ARGUMENTO = {"ORDENAR": "ordenar", "VALIDAR": "validar",
                          "COMPARAR_ALGORITMOS": "comparar", "PROXIMO_PAR": "proximo",
                          "INSERIR_PROXIMA": "inserir"}


def texto_do_comando(acao):
    """A ação escrita como o jogador a digita no terminal, como "criterio zona" ou "parte b"."""
    tipo = acao["tipo"]
    if tipo == "ESCOLHER_CRITERIO":
        return "criterio " + ",".join(acao["campos"])
    if tipo == "ESCOLHER_ALGORITMO":
        return f"algoritmo {acao['algoritmo']}"
    if tipo == "REEMBARALHAR":
        return f"reembaralhar {acao['seed']}"
    if tipo == "ORDENAR" and "algoritmo" in acao:  # Fase 5: algoritmo e campos na mesma linha
        return f"ordenar {acao['algoritmo']} {','.join(acao['criterio'])}"
    if tipo == "SELECIONAR":
        return f"lote {acao['lote']}"
    if tipo == "MOVER":
        return acao["destino"]
    if tipo == "ESCOLHER_PARTE":
        return f"parte {acao['parte'].lower()}"
    if tipo == "RESPONDER_CHAVE":
        return acao["resposta"]
    if tipo == "RESPONDER_F":
        return f"qual {acao['estado']}"
    if tipo == "IDENTIFICAR_ROTACAO":
        return acao["caso"].lower()
    return COMANDOS_SEM_ARGUMENTO.get(tipo, tipo.lower())  # aceitar, guardar, retirar, arquivar


def _resposta_do_exemplo(resposta):
    if resposta.resultado == "BLOQUEADO":
        return f"recusado: {resposta.motivo}"
    if resposta.resultado == "OBJETIVO":
        return "OBJETIVO"
    return "aceito" if resposta.aviso is None else f"aceito · {resposta.aviso}"


def texto_ajuda():
    """A ajuda da Fase 3: as Instruções dela."""
    return texto_instrucoes_da_fase(3)


def texto_resolucao(fase, resultado, tempo_ms=None, arvore=False):
    """Saída do `resolver`: rota, ordem de visita, métricas, a AVL dos visitados e a árvore pedida.

    A árvore sai em pré-ordem e é cortada em `LIMITE_DA_ARVORE` linhas (as de mais de
    `ARVORE_GRANDE` nós não são desenhadas); os nós por nível contam a árvore inteira.

    `tempo_ms` é a mediana de várias execuções; sem ela, vale o tempo desta.
    """
    if not resultado["sucesso"]:
        rota = "sem solução"
    elif hasattr(fase, "rotulo_da_acao"):  # na custódia, a rota são as transferências
        rota = ", ".join(fase.rotulo_da_acao(estado, acao) for estado, acao
                         in zip(resultado["rota"].iterar(), resultado["acoes"]))
    else:
        rota = "-".join(estado.pos for estado in resultado["rota"].iterar())
    linhas = [f"rota: {rota}", _linha_da_visita(fase, resultado["ordem_visita"])]
    metricas = resultado["metricas"]
    linhas += [f"{nome} {metricas[nome]}" for nome in METRICAS_NO_TEXTO
               if metricas[nome] is not None]
    if metricas["altura_avl"]:  # altura 0: os visitados usados não eram uma árvore
        linhas.append(f"altura_avl {metricas['altura_avl']}")
        por_caso = ", ".join(f"{caso} {metricas['rotacoes'][caso]}" for caso in CASOS_DE_ROTACAO)
        # Cada estado descoberto é uma chave da árvore.
        linhas.append(f"AVL dos visitados: {metricas['descobertos']} chaves, "
                      f"altura {metricas['altura_avl']}, rotações {por_caso} "
                      f"({metricas['rotacoes_primitivas']} primitivas)")
    tempo = metricas["tempo_ms"] if tempo_ms is None else tempo_ms
    linhas.append(f"tempo_ms {tempo:.3f}")
    if arvore:
        linhas += _linhas_da_arvore_de_busca(fase, resultado["arvore"])
    return "\n".join(linhas)


def _linha_da_visita(fase, chaves):
    cabecalho = "ordem de visita"
    if len(chaves) > VISITA_LONGA:
        cabecalho += f" ({VISITADOS_NA_TELA} primeiros de {len(chaves)})"
        chaves = chaves[:VISITADOS_NA_TELA]
    return f"{cabecalho}: " + " ".join(fase.rotulo(fase.estado_da_chave(c)) for c in chaves)


def _linhas_da_arvore_de_busca(fase, arvore):
    linhas = []
    if len(arvore) <= ARVORE_GRANDE:
        desenhada = linhas_da_arvore(arvore, fase.rotulo)
        linhas += ["árvore de busca:", *desenhada[:LIMITE_DA_ARVORE]]
        if len(desenhada) > LIMITE_DA_ARVORE:
            linhas.append(f"árvore cortada: {LIMITE_DA_ARVORE} de {len(desenhada)} nós")
    else:
        linhas.append(f"árvore de busca com {len(arvore)} nós: só a contagem por profundidade")
    niveis = " ".join(str(total) for total in nos_por_nivel(arvore))
    return [*linhas, f"nós por nível: {niveis}"]


def texto_analise(analise):
    """A análise do espaço de estados, uma medida por linha."""
    return "\n".join(f"{rotulo} {analise[nome]}" for nome, rotulo in ANALISE_NO_TEXTO)
