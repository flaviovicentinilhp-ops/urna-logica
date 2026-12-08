"""As Instruções de cada fase (porta P54): objetivo, comandos, selo, regras e um exemplo jogável.

As regras não copiam os textos: cada uma aponta a frase no catálogo `MENSAGENS` da própria fase, a
mesma que a recusa usa, e a preenche com um exemplo. Assim as Instruções não divergem do jogo.
"""

from urna_logica.dominio import fase1, fase2, fase4, fase5, mapa, registro, sessao
from urna_logica.dominio.progresso import NOMES_SELOS

COMUNS = (("desfazer", "volta a última jogada"), ("reiniciar", "volta ao começo da fase"),
          ("estado", "mostra a tela de novo"), ("ajuda", "mostra este texto"),
          ("voltar", "sai da fase; a partida fica guardada"))
FICHAS = {
    1: {
        "titulo": "O Arquivo Embaralhado",
        "objetivo": "Ordene os registros na ordem de auditoria sem perder nenhum.",
        "selo": fase1.MENSAGENS["condicao_do_selo"],
        "comandos": (
            ("criterio <campos>", "campos separados por vírgula, do mais importante ao menos: "
                                  "id_registro, zona, secao, opcao, timestamp, status"),
            ("algoritmo <nome>", "bubble, merge ou quick"),
            ("ordenar", "ordena a lista atual com o critério e o algoritmo escolhidos"),
            ("validar", "pede à auditoria que confira o lote"),
            ("comparar", "roda os três algoritmos em cópias da lista e mostra o trabalho de cada um"),
            ("reembaralhar <semente>", "embaralha de novo (semente: inteiro a partir de 0)"),
            ("desfazer", "volta o último ordenar ou reembaralhar"),
            *COMUNS[1:],
        ),
        "cenario": "arquivo da Fase 1",
        "acoes": ({"tipo": "ORDENAR"}, {"tipo": "ESCOLHER_CRITERIO", "campos": ["zona"]},
                  {"tipo": "ESCOLHER_ALGORITMO", "algoritmo": "merge"}, {"tipo": "ORDENAR"},
                  {"tipo": "VALIDAR"}),
    },
    2: {
        "titulo": "A Central de Triagem",
        "objetivo": ("Leve as evidências da cadeia à custódia na ordem certa, usando a fila, a "
                     "pilha e a lista."),
        "selo": "lista de custódia igual ao alvo, com a fila e a pilha vazias",
        "comandos": (
            ("consultar", "mostra a frente da fila, o topo da pilha, a custódia e a esperada"),
            ("aceitar", "leva a frente da fila para a custódia, se for a esperada"),
            ("guardar", "põe a frente da fila na pilha temporária"),
            ("retirar", "leva o topo da pilha para a custódia, se for a esperada"),
            ("arquivar", "manda para o arquivo a frente da fila que não pertence à cadeia"),
            ("dica", "diz se ainda há solução a partir daqui"),
            ("desfazer", "volta a última transferência"),
            *COMUNS[1:],
        ),
        "cenario": "custódia",
        "acoes": ({"tipo": "ACEITAR"}, {"tipo": "RETIRAR"}, {"tipo": "GUARDAR"}),
    },
    3: {
        "titulo": "O Mapa das Seções",
        "objetivo": "Leve a ficha de A até F sem esgotar a energia; F só abre com a pista AUT.",
        "selo": "chegue a F no mapa S2 jogando à mão",
        "comandos": (("<vértice> ou mover <vértice>", "anda até o vértice (ex.: B ou mover B)"),
                     *COMUNS),
        "cenario": "s0",
        "acoes": tuple({"tipo": "MOVER", "destino": destino} for destino in "BFDBF"),
    },
    4: {
        "titulo": "O Cofre dos Estados",
        "objetivo": "Descubra quando dois estados são o mesmo e reorganize a AVL dos visitados.",
        "selo": ("acerte todos os pares da Parte A e identifique um caso de cada rotação (LL, RR, "
                 "LR e RL)"),
        "comandos": (
            ("parte a, parte b", "troca de parte; cada uma guarda o próprio progresso"),
            ("mesma, diferente", "Parte A: as duas configurações têm a mesma chave?"),
            ("qual 1, qual 2", "Parte A: qual dos dois estados permite entrar em F?"),
            ("proximo", "Parte A: o próximo par"),
            ("inserir", "Parte B: insere a próxima chave na AVL"),
            ("ll, rr, lr, rl", "Parte B: identifica a rotação pendente"),
            ("relatorio", "h e fb antes e depois das rotações, buscas e estados repetidos"),
            *COMUNS,
        ),
        "cenario": "quiz da Fase 4",
        "acoes": ({"tipo": "INSERIR_PROXIMA"}, {"tipo": "ESCOLHER_PARTE", "parte": "B"},
                  {"tipo": "INSERIR_PROXIMA"}),
    },
    5: {
        "titulo": "A Auditoria Final",
        "objetivo": ("Refaça a trilha completa pelas etapas lote → ordenação → custódia → rota → "
                     "relatório."),
        "selo": "emita o relatório de encerramento consistente",
        "comandos": (
            ("lote <número ou nome>", "escolhe o lote a auditar"),
            ("ordenar <algoritmo> <campos>", "ordena o lote (bubble, merge ou quick)"),
            ("aceitar", "custódia: leva a frente da fila para a custódia"),
            ("guardar", "custódia: põe a frente da fila na pilha temporária"),
            ("retirar", "custódia: leva o topo da pilha para a custódia"),
            ("arquivar", "custódia: manda a frente da fila para o arquivo"),
            ("<vértice> ou mover <vértice>", "rota: anda em S3 (ex.: C ou mover C)"),
            ("desfazer", "volta a última jogada da etapa"),
            ("reiniciar", "volta à escolha do lote"),
            *COMUNS[2:],
        ),
        "cenario": "lotes da Fase 5",
        "acoes": ({"tipo": "SELECIONAR", "lote": "Verídia-Norte"},
                  {"tipo": "SELECIONAR", "lote": fase5.LOTE_PADRAO},
                  {"tipo": "MOVER", "destino": "C"}),
    },
}

_FORA_DE_ORDEM = {"antes": "VR-0061", "valores_antes": "02/014", "depois": "VR-0033",
                  "valores_depois": "02/009", "rotulo": "seção"}
_NAO_E_A_PROXIMA = {"item": "E1", "esperada": "E2"}
_OCULTO = {"chave_a": "…", "chave_b": "…", "saidas_a": "…", "saidas_b": "…"}  # sem dar a resposta
# O que não é recusa: com que resultado o jogo mostra a frase (o resto é BLOQUEADO).
NAO_RECUSAM = {"ja_explorado": "ACEITO", "sem_jogadas": "ACEITO", "diferentes": "ACEITO",
               "iguais": "ACEITO", "so_um_entra": "ACEITO", "repetida": "ACEITO",
               "cadeia_incompleta": "ACEITO", "sucesso": "OBJETIVO", "treino": "OBJETIVO"}
_NADA = (sessao, "nada_a_desfazer", {})
_CONCLUIDA = (sessao, "fase_concluida", {})
# (regra em palavras, catálogo, chave, valores do exemplo)
REGRAS = {
    1: (
        ("A auditoria só aceita o lote ordenado por zona, seção e horário.", fase1,
         "fora_de_ordem", _FORA_DE_ORDEM),
        ("Nenhum registro pode ser perdido nem duplicado.", fase1, "conservacao",
         {"ids": "VR-0081"}),
        ("O critério precisa de ao menos um campo.", fase1, "criterio_vazio", {}),
        ("O critério tem no máximo 4 campos.", fase1, "criterio_longo", {}),
        ("Só valem os campos do registro.", fase1, "campo_desconhecido", {"campo": "hora"}),
        ("Cada campo entra no critério uma vez.", fase1, "campo_repetido", {"campo": "zona"}),
        ("Os algoritmos são Bubble, Merge e Quick.", fase1, "algoritmo_desconhecido",
         {"nome": "heap"}),
        ("Ordenar pede um critério.", fase1, "sem_criterio", {}),
        ("Ordenar pede um algoritmo.", fase1, "sem_algoritmo", {}),
        ("Comparar os três pede um critério.", fase1, "sem_criterio_para_comparar", {}),
        ("A semente é um inteiro a partir de 0.", fase1, "semente_invalida", {}),
        ("Desfazer volta o último ordenar ou reembaralhar.", *_NADA),
        ("Aceito o lote, a fase termina; reiniciar começa de novo.", *_CONCLUIDA),
    ),
    2: (
        ("Só a próxima evidência da cadeia entra na custódia.", fase2, "nao_e_a_proxima",
         _NAO_E_A_PROXIMA),
        ("A pilha temporária guarda no máximo 3 evidências.", fase2, "pilha_cheia",
         {"capacidade": 3}),
        ("Retirar só leva o topo da pilha se ele for a esperada.", fase2, "topo_errado",
         {"topo": "E3", "esperada": "E4"}),
        ("Com a pilha vazia não há o que retirar.", fase2, "pilha_vazia", {}),
        ("Com a fila vazia não há o que aceitar, guardar ou arquivar.", fase2, "fila_vazia", {}),
        ("Quem pertence à cadeia não pode ser arquivado.", fase2, "pertence_a_cadeia",
         {"item": "E2"}),
        ("Com a cadeia completa, nada mais entra na custódia.", fase2, "cadeia_completa",
         {"item": "E3"}),
        ("Uma evidência não entra duas vezes na custódia.", fase2, "ja_na_custodia",
         {"item": "E2"}),
        ("Sem transferência válida, o jogo avisa.", fase2, "sem_jogadas", {}),
        ("Desfazer volta a última transferência.", *_NADA),
        ("Vencida a custódia, a fase termina; reiniciar começa de novo.", *_CONCLUIDA),
    ),
    3: (
        ("Só se anda por uma conexão do mapa.", mapa, "sem_conexao", {}),
        ("Uma porta só abre com a pista que ela pede.", mapa, "porta_fechada",
         {"porta": "AUT@BF", "requisito": "AUT"}),
        ("Cada movimento gasta 1 de energia.", mapa, "energia_insuficiente", {}),
        ("Desfazer volta a última jogada aceita, se houver uma.", *_NADA),
        ("Ao chegar a F, a fase termina; reiniciar começa de novo.", *_CONCLUIDA),
        ("Voltar a um local com as mesmas pistas e portas de antes é aceito, com aviso.", sessao,
         "ja_explorado", {}),
        ("Chegar a F em S2 dá o selo da fase.", mapa, "sucesso", {"selo": 3}),
        ("S0 e S1 são treino: chegar a F neles não dá selo.", mapa, "treino",
         {"selo": 3, "cenario": "S2"}),
    ),
    4: (
        ("A chave junta posição, pistas, portas, cadeia e energia.", fase4, "diferentes",
         _OCULTO),
        ("Caminhos diferentes podem chegar ao mesmo estado.", fase4, "iguais", _OCULTO),
        ("No enigma, só um dos dois estados entra em F.", fase4, "so_um_entra",
         {"estado": "…", "destino": "F", "saidas_a": "…", "saidas_b": "…"}),
        ("Responda primeiro a pergunta atual.", fase4, "pergunta_atual",
         {"pergunta": fase4.MENSAGENS["pergunta_chave"]}),
        ("Um par respondido não se responde de novo.", fase4, "par_respondido", {}),
        ("O próximo par só vem depois de responder o atual.", fase4, "par_atual", {}),
        ("Depois do último par não há outro.", fase4, "sem_mais_pares", {}),
        ("Os comandos dos pares são da Parte A.", fase4, "abra_a", {}),
        ("Os comandos da árvore são da Parte B.", fase4, "abra_b", {}),
        ("Com um nó desbalanceado, diga o caso antes de seguir.", fase4, "identifique", {}),
        ("Só se identifica uma rotação pendente.", fase4, "sem_pendencia", {}),
        ("O caso sai dos fatores de balanceamento do nó e do filho.", fase4, "caso_errado",
         {"no": "…", "fb": "…", "filho": "…", "fb_filho": "…", "caso": "…"}),
        ("As sequências acabam.", fase4, "sem_mais_sequencias", {}),
        ("Uma chave repetida não entra de novo.", fase4, "repetida", {}),
        ("Desfazer volta a última jogada.", *_NADA),
        ("Com o selo ganho, a fase termina; reiniciar começa de novo.", *_CONCLUIDA),
    ),
    5: (
        ("O lote não pode repetir um id.", registro, "id_repetido", {"id": "VR-0107"}),
        ("Só valem os lotes do arquivo.", fase5, "lote_desconhecido", {"nome": "Verídia-Sul"}),
        ("O lote precisa de registros DIVERGENTE.", fase5, "sem_evidencias", {}),
        ("A ordenação segue a regra de auditoria da Fase 1.", fase1, "fora_de_ordem",
         _FORA_DE_ORDEM),
        ("Cada etapa só aceita as ações dela.", fase5, "fora_da_etapa",
         {"tipo": "MOVER", "etapa": "lote"}),
        ("Na custódia valem as regras da Fase 2.", fase2, "nao_e_a_proxima", _NAO_E_A_PROXIMA),
        ("A pilha temporária guarda no máximo 3 evidências.", fase2, "pilha_cheia",
         {"capacidade": fase5.CAPACIDADE}),
        ("Na rota valem as regras do mapa.", mapa, "porta_fechada",
         {"porta": "AUT@FH", "requisito": "AUT"}),
        ("Cada movimento gasta 1 de energia.", mapa, "energia_insuficiente", {}),
        ("F só encerra com os locais da cadeia visitados na ordem.", mapa, "cadeia_incompleta",
         {"faltam": "E1, E6"}),
        ("Desfazer vale só dentro da etapa.", *_NADA),
        ("Emitido o relatório, a fase termina; reiniciar começa de novo.", *_CONCLUIDA),
    ),
}


def instrucoes(n):
    """Tudo o que se mostra da fase n (1 a 5), com as recusas lidas dos catálogos agora."""
    ficha = FICHAS[n]
    return {
        "titulo": ficha["titulo"],
        "objetivo": ficha["objetivo"],
        "comandos": [{"comando": comando, "descricao": descricao}
                     for comando, descricao in ficha["comandos"]],
        "selo": ficha["selo"],
        "regras": [{"regra": regra, "modelo": modulo.MENSAGENS[chave],
                    "exemplo": modulo.MENSAGENS[chave].format(**valores),
                    "resultado": NAO_RECUSAM.get(chave, "BLOQUEADO")}
                   for regra, modulo, chave, valores in REGRAS[n]],
        "exemplo": {"cenario": ficha["cenario"], "acoes": [dict(acao) for acao in ficha["acoes"]]},
    }


def bloco_de_comandos(n):
    """"Comandos da fase:" e um comando por linha, com as descrições alinhadas."""
    comandos = FICHAS[n]["comandos"]
    largura = max(len(comando) for comando, _ in comandos) + 3
    return "\n".join(["Comandos da fase:",
                      *[f"  {comando:<{largura}}{descricao}" for comando, descricao in comandos]])


def texto_instrucoes(n):
    """As Instruções da fase em texto; só os comandos são recuados."""
    ficha = instrucoes(n)
    linhas = [f"Instruções · Fase {n} — {ficha['titulo']}",
              f"Objetivo: {ficha['objetivo']}",
              f"Selo {n} ({NOMES_SELOS[n - 1]}): {ficha['selo']}.",
              bloco_de_comandos(n),
              "Regras (com a resposta que o jogo mostra):"]
    linhas += [f"- {regra['regra']} → {regra['exemplo']}" for regra in ficha["regras"]]
    if n == 3:  # o resto do catálogo do mapa: replay de rotas e o aviso da cadeia (Fase 5)
        usados = [regra["modelo"] for regra in ficha["regras"]]
        linhas.append("Outras mensagens do mapa:")
        linhas += [f"- {texto.replace('{', '<').replace('}', '>')}"
                   for chave, texto in mapa.MENSAGENS.items()
                   if chave != "abertura" and texto not in usados]
    return "\n".join(linhas)


def sessao_de_exemplo(n):
    """Uma partida nova no cenário do exemplo, sem progresso nem log: nada do jogador muda."""
    if n == 5:
        return fase5.SessaoFase5()
    cenarios = {1: fase1.Fase1, 2: fase2.carregar_custodia,
                3: lambda: mapa.carregar_cenario(FICHAS[3]["cenario"]), 4: fase4.Fase4}
    return sessao.SessaoManual(cenarios[n]())
