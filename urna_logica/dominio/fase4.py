"""Fase 4, O Cofre dos Estados: os estados que parecem iguais e as rotações da AVL (design §8).

Parte A: para cada par de rotas de `fase4_quiz.json`, o jogo refaz as duas pelas regras do mapa,
calcula as chaves e os movimentos de cada estado, e o jogador diz se a chave é a mesma e, nos pares
do enunciado, qual dos dois entra no destino. O arquivo não guarda resposta nenhuma.

Parte B: o jogo insere, uma a uma, as chaves de cada sequência numa AVL; quando a árvore
desbalanceia, o jogador diz qual é a rotação (LL, RR, LR ou RL) antes de ela acontecer.

O estado é imutável, e o desfazer volta ao anterior. A árvore não é guardada no estado: é refeita
inserindo as chaves já inseridas (no máximo 11), o que mantém o estado simples de comparar.
"""

import json
from pathlib import Path
from typing import NamedTuple

from urna_logica.algoritmos.busca import bfs, sucessores
from urna_logica.dominio.mapa import (DADOS, ErroCenario, carregar_cenario, formatar_chave,
                                      validar_rota)
from urna_logica.estruturas.avl import AVL, com_sinal

ARQUIVO_QUIZ = DADOS / "fase4_quiz.json"
CASOS = ("LL", "RR", "LR", "RL")
PARTES = ("A", "B")
RESPOSTAS_DE_CHAVE = ("mesma", "diferente")
ACOES_DA_PARTE_A = ("RESPONDER_CHAVE", "RESPONDER_F", "PROXIMO_PAR")
ACOES_DA_PARTE_B = ("INSERIR_PROXIMA", "IDENTIFICAR_ROTACAO")
BUSCAS = {"bfs": bfs}  # as buscas cujas tentativas de inserção podem virar sequência
EXEMPLO = (10, 20, 30, 40, 50, 25)  # o exemplo do relatório (T-F4-10)
PROCURADAS = (25, 35)  # uma chave que está no exemplo e uma que não está

MENSAGENS = {
    "titulo": "Fase 4 — O Cofre dos Estados",
    "sobretitulo": "FASE 4 · O COFRE DOS ESTADOS",
    "abertura": ("O sistema está explorando caminhos repetidos. Para não investigar a mesma "
                 "configuração indefinidamente, precisamos reconhecer estados já visitados. "
                 "O cofre só abre quando a memória do sistema estiver organizada."),
    "sucesso": "Memória organizada: o cofre reconhece cada estado. Selo 4 recuperado.",
    "parte_a": "Parte A · O estado que parece igual",
    "parte_b": "Parte B · O cofre se reorganiza",
    # Perguntas e recusas
    "pergunta_chave": "mesma chave?",
    "pergunta_f": "qual permite entrar em {destino}?",
    "diferentes": "diferentes: {chave_a} × {chave_b}; saídas {saidas_a} × {saidas_b}",
    "iguais": "iguais: {chave_a} × {chave_b}; saídas {saidas_a} × {saidas_b}",
    "so_um_entra": "só o estado {estado} entra em {destino}: saídas {saidas_a} × {saidas_b}",
    "pergunta_atual": "responda a pergunta atual: {pergunta}",
    "par_respondido": "par já respondido: peça o próximo par",
    "par_atual": "responda o par atual primeiro",
    "sem_mais_pares": "não há mais pares",
    "abra_a": "abra a Parte A",
    "abra_b": "abra a Parte B",
    "identifique": "identifique a rotação: LL, RR, LR ou RL",
    "sem_pendencia": "nenhuma rotação pendente",
    "sem_mais_sequencias": "todas as sequências já foram inseridas",
    "caso_errado": "fb({no}) = {fb} e fb({filho}) = {fb_filho} → caso {caso}",
    "repetida": "estado já registrado — não será expandido",
    "acao_desconhecida": "ação desconhecida: {tipo}",
    "resposta_invalida": "resposta inválida: {valor}",
    # Carga
    "rota_invalida": "par {par}: {campo} inválida no movimento {movimento}: {motivo}",
    "quiz_invalido": "quiz da Fase 4 inválido: {erro}",
    # Tela
    "tela_par": "Par {numero} de {total} · cenário {cenario}",
    "tela_estado": "  Estado {numero}: {rotulo}, pela rota {rota}",
    "tela_chave": "  chave {numero}: {chave} · movimentos válidos: {movimentos}",
    "tela_difere": "  componentes diferentes: {componentes}",
    "tela_nada_difere": "nenhum: é o mesmo estado",
    "componente_0": "posição",
    "componente_1": "pistas",
    "componente_2": "portas",
    "componente_3": "cadeia",
    "componente_4": "energia",
    "tela_pergunta": "Pergunta: {pergunta} ({comandos})",
    "comandos_chave": "mesma ou diferente",
    "comandos_f": "qual 1 ou qual 2",
    "tela_proximo": "Par respondido: use proximo para o próximo par.",
    "tela_pares_completos": "Todos os pares respondidos.",
    "tela_acertos": "Pares certos: {acertos} de {total}",
    "tela_sequencia": "Sequência {numero} de {total}: {chaves}",
    "tela_inseridas": "Inseridas: {inseridas} de {total}",
    "tela_arvore": "Árvore (h e fb de cada nó):",
    "tela_arvore_vazia": "(vazia)",
    "tela_rotacao": "Rotação {caso} no nó {no}.",
    "tela_pendente": "Rotação pendente no nó {no}: diga ll, rr, lr ou rl.",
    "tela_use_inserir": "Use inserir para a próxima chave.",
    "tela_sequencias_completas": "Todas as sequências foram inseridas.",
    "tela_identificadas": "Casos identificados: {casos}",
    "nenhum": "nenhum",
    "tela_concluida": "Use reiniciar para jogar de novo ou voltar.",
    "tela_falta_a": "Para o selo, faltam pares da Parte A: use parte a.",
    "tela_falta_b": "Para o selo, faltam rotações da Parte B: use parte b.",
    # Explicação da resposta na tela web
    "regra_da_chave": ("Na chave, pos é o índice do local ({primeiro} = 0 … {ultimo} = {indice}); "
                       "P soma {pistas}; L soma {portas}. O caminho não entra nela."),
    "peso": "{item} = {peso}",
    "chaves_iguais": ("As chaves são iguais: caminhos diferentes chegaram à mesma configuração, "
                      "que não é explorada de novo."),
    "chaves_diferem": "As chaves diferem em {componentes}: {causas}.",
    "causa_pista": "a pista {item}, coletada em {local}, liberou {portas}",
    "causa_mecanismo": "o mecanismo {item}, acionado em {local}, liberou {portas}",
    "causa_energia": "um caminho gastou mais energia que o outro ({a} × {b})",
    "uma_porta": "a porta {porta}",
    "e_o_ultimo": "{anteriores} e {ultimo}",
    "varias_portas": "as portas {portas}",
    "letra_0": "pos",
    "letra_1": "P",
    "letra_2": "L",
    "letra_3": "k",
    "letra_4": "e",
    # Relatório
    "relatorio_titulo": "Relatório da Fase 4 · AVL com as chaves {sequencia}",
    "relatorio_rotacao": ("Rotação {numero}: {caso} no nó {no}, o desbalanceado mais baixo, ao "
                          "inserir {chave}"),
    "relatorio_antes": "  antes:",
    "relatorio_depois": "  depois:",
    "relatorio_final": "Árvore final: {notacao}, altura {altura}",
    "relatorio_achado": "buscar({chave}): achado em {passos} passos",
    "relatorio_nao_achado": "buscar({chave}): não achado depois de {passos} passos",
    "relatorio_duplicados": ("BFS exata de S1: {total} duplicados reconhecidos pela AVL e não "
                             "expandidos de novo"),
    "relatorio_duplicado": "  {estado}, gerado de novo a partir de {origem}",
}


class Par(NamedTuple):
    """Um par do quiz já calculado pelas regras do mapa."""

    id: str
    cenario: str
    rotas: tuple  # as duas rotas do arquivo, como "A-B-D"
    pergunta_f: bool
    mapa: object
    estados: tuple  # o estado final de cada rota
    chaves: tuple
    difere: tuple  # índices dos componentes da chave que não são iguais
    movimentos: tuple  # destinos de `sucessores` de cada estado


class EstadoFase4(NamedTuple):
    """A partida das duas partes; cada parte guarda o próprio progresso (AD-015)."""

    parte: str  # "A" ou "B"
    par: int  # índice do par atual, a partir de 0
    pergunta: str  # "chave", "f" ou None quando o par terminou
    acertos: tuple  # ids dos pares terminados
    sequencia: int  # índice da sequência atual, a partir de 0
    inseridas: int  # chaves já inseridas da sequência atual
    pendente: dict  # {"no", "fb", "nos"} antes da rotação, ou None
    identificadas: tuple  # casos de rotação já acertados, na ordem de CASOS
    repetida: bool  # a última jogada inseriu uma chave que já estava na árvore


class Fase4:
    """A Fase 4 no contrato `Fase`; `caminho` é o JSON do quiz (por padrão, o do pacote)."""

    dominancia_manual = False  # não há posição nem energia: nada para dominar
    respostas_ocultas = True  # `validar` diria qual é a resposta certa

    def __init__(self, caminho=None):
        dados = _ler(ARQUIVO_QUIZ if caminho is None else Path(caminho))
        try:
            self.pares = tuple(_montar_par(par) for par in dados["pares"])
            self.sequencias = tuple(_chaves(sequencia) for sequencia in dados["sequencias"])
        except (KeyError, TypeError, ValueError) as erro:
            raise ErroCenario(MENSAGENS["quiz_invalido"].format(erro=repr(erro))) from erro

    # Contrato Fase

    def estado_inicial(self):
        return EstadoFase4("A", 0, "chave", (), 0, 0, None, (), False)

    def acoes_candidatas(self, estado):
        """As respostas possíveis da pergunta atual; sem pergunta, nenhuma."""
        if estado.pendente is not None:
            return [{"tipo": "IDENTIFICAR_ROTACAO", "caso": caso} for caso in CASOS]
        if estado.parte == "A" and estado.pergunta == "chave":
            return [{"tipo": "RESPONDER_CHAVE", "resposta": r} for r in RESPOSTAS_DE_CHAVE]
        if estado.parte == "A" and estado.pergunta == "f":
            return [{"tipo": "RESPONDER_F", "estado": numero} for numero in (1, 2)]
        return []

    def validar(self, estado, acao):
        """(ok, motivo): uma resposta errada é recusada com a explicação."""
        motivo = self._motivo_da_recusa(estado, acao)
        return motivo is None, motivo

    def aplicar(self, estado, acao, ao_evento=None):
        """(estado novo, estado anterior para desfazer). Pré-condição: `validar` aceitou.

        Trocar de parte não entra no histórico: é só a aba que o jogador está olhando.
        """
        tipo = acao["tipo"]
        if tipo == "ESCOLHER_PARTE":
            return estado._replace(parte=acao["parte"], repetida=False), None
        novo = estado._replace(repetida=False)
        if tipo == "RESPONDER_CHAVE" and self.pares[estado.par].pergunta_f:
            return novo._replace(pergunta="f"), estado
        if tipo in ("RESPONDER_CHAVE", "RESPONDER_F"):  # o par terminou
            acertos = (*estado.acertos, self.pares[estado.par].id)
            return novo._replace(pergunta=None, acertos=acertos), estado
        if tipo == "PROXIMO_PAR":
            return novo._replace(par=estado.par + 1, pergunta="chave"), estado
        if tipo == "INSERIR_PROXIMA":
            return self._inserir(novo, ao_evento), estado
        return self._identificar(novo, acao["caso"], ao_evento), estado

    def desfazer(self, estado, registro, ao_evento=None):
        """Volta ao estado anterior, que é o próprio registro (DEC-05). O(1)."""
        return registro

    def objetivo(self, estado):
        """Todos os pares certos e um acerto de cada caso de rotação (AD-015)."""
        return len(estado.acertos) == len(self.pares) and estado.identificadas == CASOS

    def selo(self, sessao):
        return 4

    def parte_que_falta(self, estado):
        """A parte ("A" ou "B") que ainda separa a partida do selo, com a outra completa; senão
        None."""
        pares = len(estado.acertos) == len(self.pares)
        casos = estado.identificadas == CASOS
        if pares != casos:
            return "B" if pares else "A"
        return None

    def chave(self, estado):
        """O que distingue duas situações da partida."""
        return (estado.parte, estado.par, estado.pergunta or "", estado.sequencia,
                estado.inseridas, estado.pendente is not None, estado.identificadas)

    def aviso(self, estado):
        """O aviso da sessão depois de uma jogada aceita: a chave já estava na árvore."""
        return MENSAGENS["repetida"] if estado.repetida else None

    # O que a tela mostra

    def jogada_entre(self, antes, depois):
        """O que a jogada que levou de `antes` a `depois` fez, para o histórico da tela. Só as
        jogadas que entram no histórico: trocar de parte não conta."""
        if antes.pendente is not None and depois.pendente is None:
            rotacao = next(evento for evento in _montar_arvore(self._ja_inseridas(antes))[1]
                           if evento["t"] == "rotacao")
            return {"tipo": "IDENTIFICAR_ROTACAO", "caso": rotacao["caso"], "no": rotacao["no"]}
        if (depois.sequencia, depois.inseridas) != (antes.sequencia, antes.inseridas):
            return {"tipo": "INSERIR_PROXIMA",
                    "chave": self.sequencias[depois.sequencia][depois.inseridas - 1]}
        if depois.par != antes.par:
            return {"tipo": "PROXIMO_PAR", "par": depois.par + 1}
        par = self.pares[antes.par]
        if antes.pergunta == "chave":  # só as respostas certas entram no histórico
            resposta = "mesma" if par.chaves[0] == par.chaves[1] else "diferente"
            return {"tipo": "RESPONDER_CHAVE", "resposta": resposta, "par": antes.par + 1}
        return {"tipo": "RESPONDER_F", "estado": _quem_entra(par), "destino": par.mapa.destino,
                "par": antes.par + 1}

    def pergunta(self, estado):
        """O texto da pergunta aberta na Parte A, ou None com o par terminado."""
        if estado.pergunta == "chave":
            return MENSAGENS["pergunta_chave"]
        if estado.pergunta == "f":
            return MENSAGENS["pergunta_f"].format(destino=self.pares[estado.par].mapa.destino)
        return None

    def acabaram(self, estado):
        """A última sequência já foi toda inserida?"""
        return (estado.sequencia == len(self.sequencias) - 1
                and estado.inseridas == len(self.sequencias[-1]))

    def arvore(self, estado):
        """O retrato da árvore na tela: o de antes da rotação enquanto ela está pendente."""
        if estado.pendente is not None:
            return estado.pendente["nos"]
        return _montar_arvore(self._ja_inseridas(estado))[0].retrato()

    def visao(self, estado):
        """O estado como a tela o desenha; o que ainda não foi respondido não vai junto."""
        return {"parte": estado.parte, "parte_a": self._visao_da_parte_a(estado),
                "parte_b": {"sequencia": estado.sequencia + 1, "total": len(self.sequencias),
                            "chaves": list(self.sequencias[estado.sequencia]),
                            "inseridas": estado.inseridas, "arvore": self.arvore(estado),
                            "pendente": estado.pendente,
                            "identificadas": list(estado.identificadas)}}

    def relatorio(self):
        """A evidência da fase (T-F4-10): o exemplo com h e fb antes e depois de cada rotação,
        a árvore final, uma busca que acha e outra que não acha, e os duplicados do solver."""
        eventos = []
        arvore = AVL(eventos.append)
        rotacoes = []
        for chave in EXEMPLO:
            eventos.clear()
            arvore.inserir(chave, chave)
            por_tipo = {evento["t"]: evento for evento in eventos}
            if "rotacao" in por_tipo:
                rotacoes.append({"caso": por_tipo["rotacao"]["caso"],
                                 "no": por_tipo["rotacao"]["no"], "inserida": chave,
                                 "antes": por_tipo["desbalanceado"]["nos"],
                                 "depois": por_tipo["arvore"]["nos"]})
        buscas = []
        for chave in PROCURADAS:
            valor, passos = arvore.buscar(chave)
            buscas.append({"chave": chave, "achou": valor is not None, "passos": passos})
        return {"sequencia": EXEMPLO, "rotacoes": rotacoes, "arvore": arvore.retrato(),
                "altura": arvore.altura(), "buscas": buscas,
                "duplicados": _duplicados_da_bfs("s1")}

    # Regras

    def _motivo_da_recusa(self, estado, acao):
        tipo = acao.get("tipo")
        if estado.pendente is not None and tipo != "IDENTIFICAR_ROTACAO":
            return MENSAGENS["identifique"]
        if tipo == "ESCOLHER_PARTE":
            return _se_invalida(acao.get("parte"), PARTES)
        if tipo in ACOES_DA_PARTE_A:
            if estado.parte != "A":
                return MENSAGENS["abra_a"]
            return self._motivo_na_parte_a(estado, tipo, acao)
        if tipo in ACOES_DA_PARTE_B:
            if estado.parte != "B":
                return MENSAGENS["abra_b"]
            return self._motivo_na_parte_b(estado, tipo, acao)
        return MENSAGENS["acao_desconhecida"].format(tipo=tipo)

    def _motivo_na_parte_a(self, estado, tipo, acao):
        if tipo == "PROXIMO_PAR":
            if estado.pergunta is not None:
                return MENSAGENS["par_atual"]
            return MENSAGENS["sem_mais_pares"] if estado.par == len(self.pares) - 1 else None
        if estado.pergunta is None:
            return MENSAGENS["par_respondido"]
        if (tipo == "RESPONDER_CHAVE") != (estado.pergunta == "chave"):
            return MENSAGENS["pergunta_atual"].format(pergunta=self.pergunta(estado))
        par = self.pares[estado.par]
        saidas_a, saidas_b = (texto_dos_destinos(destinos) for destinos in par.movimentos)
        if tipo == "RESPONDER_CHAVE":
            igual = par.chaves[0] == par.chaves[1]  # a resposta certa sai das chaves
            resposta = acao.get("resposta")
            if resposta not in RESPOSTAS_DE_CHAVE:
                return _se_invalida(resposta, RESPOSTAS_DE_CHAVE)
            if (resposta == "mesma") == igual:
                return None
            return MENSAGENS["iguais" if igual else "diferentes"].format(
                chave_a=formatar_chave(par.chaves[0]), chave_b=formatar_chave(par.chaves[1]),
                saidas_a=saidas_a, saidas_b=saidas_b)
        certo = _quem_entra(par)  # e a de F, dos sucessores
        escolhido = acao.get("estado")
        if escolhido not in (1, 2):
            return _se_invalida(escolhido, (1, 2))
        if escolhido == certo:
            return None
        return MENSAGENS["so_um_entra"].format(estado=certo, destino=par.mapa.destino,
                                               saidas_a=saidas_a, saidas_b=saidas_b)

    def _motivo_na_parte_b(self, estado, tipo, acao):
        if tipo == "INSERIR_PROXIMA":
            return MENSAGENS["sem_mais_sequencias"] if self.acabaram(estado) else None
        if estado.pendente is None:
            return MENSAGENS["sem_pendencia"]
        caso = acao.get("caso")
        if caso not in CASOS:
            return _se_invalida(caso, CASOS)
        eventos = _montar_arvore(self._ja_inseridas(estado))[1]
        certo = next(evento["caso"] for evento in eventos if evento["t"] == "rotacao")
        return None if caso == certo else _explicar_rotacao(estado.pendente, certo)

    def _inserir(self, estado, ao_evento):
        """Insere a próxima chave; se a árvore desbalancear, a rotação fica esperando."""
        sequencia, inseridas = estado.sequencia, estado.inseridas
        if inseridas == len(self.sequencias[sequencia]):  # a seguinte começa com a árvore vazia
            sequencia, inseridas = sequencia + 1, 0
        novo = estado._replace(sequencia=sequencia, inseridas=inseridas + 1)
        eventos = _montar_arvore(self._ja_inseridas(novo))[1]
        for evento in eventos:
            if evento["t"] == "rotacao":
                break  # a rotação e a árvore balanceada só saem depois da resposta
            if ao_evento is not None:
                ao_evento(evento)
            if evento["t"] == "desbalanceado":
                novo = novo._replace(pendente={nome: evento[nome] for nome in ("no", "fb", "nos")})
        return novo._replace(repetida=eventos[-1]["t"] == "repetida")

    def _identificar(self, estado, caso, ao_evento):
        """A resposta certa libera a rotação e a árvore balanceada."""
        if ao_evento is not None:
            for evento in _montar_arvore(self._ja_inseridas(estado))[1]:
                if evento["t"] in ("rotacao", "arvore"):
                    ao_evento(evento)
        identificadas = tuple(c for c in CASOS if c == caso or c in estado.identificadas)
        return estado._replace(pendente=None, identificadas=identificadas)

    def _ja_inseridas(self, estado):
        return self.sequencias[estado.sequencia][:estado.inseridas]

    def _visao_da_parte_a(self, estado):
        par = self.pares[estado.par]
        revelado = estado.pergunta != "chave"
        estados = [{"pos": e.pos, "pistas": list(e.pistas), "portas": list(e.portas),
                    "energia": e.energia, "rotulo": par.mapa.rotulo(e)} for e in par.estados]
        return {"indice": estado.par + 1, "total": len(self.pares), "cenario": par.cenario,
                "rotas": list(par.rotas), "estados": estados, "pergunta": self.pergunta(estado),
                "revelado": revelado, "chaves": list(par.chaves) if revelado else None,
                "difere": list(par.difere) if revelado else None,
                "movimentos": [list(m) for m in par.movimentos] if revelado else None,
                "recusas": [_recusas(par.mapa, e) for e in par.estados] if revelado else None,
                "explicacao": _explicar_par(par) if revelado else None,
                "regra_da_chave": _regra_da_chave(par.mapa) if revelado else None,
                "acertos": list(estado.acertos)}


def _quem_entra(par):
    """Qual dos dois estados (1 ou 2) entra no destino."""
    return 1 if par.mapa.destino in par.movimentos[0] else 2


def _recusas(mapa, estado):
    """Os vizinhos que o estado não pode alcançar, com o motivo do mapa."""
    vereditos = ((acao["destino"], mapa.validar(estado, acao))
                 for acao in mapa.acoes_candidatas(estado))
    return [{"destino": destino, "motivo": motivo}
            for destino, (ok, motivo) in vereditos if not ok]


def _regra_da_chave(mapa):
    """Como a chave do mapa vira número: o índice do local e o peso de cada pista e porta."""
    def pesos(universo):
        return _em_lista([MENSAGENS["peso"].format(item=item, peso=1 << i)
                          for i, item in enumerate(universo)])

    return MENSAGENS["regra_da_chave"].format(
        primeiro=mapa.vertices[0], ultimo=mapa.vertices[-1], indice=len(mapa.vertices) - 1,
        pistas=pesos(mapa.pistas), portas=pesos(mapa.portas))


def _explicar_par(par):
    """Em palavras, por que as chaves do par são iguais ou diferentes."""
    if not par.difere:
        return MENSAGENS["chaves_iguais"]
    mapa, (um, outro) = par.mapa, par.estados
    abertas = mapa.portas_com_aresta()
    causas = []
    for local in mapa.vertices:  # o que um estado tem e o outro não: pista ou mecanismo
        for nome, item in (("causa_pista", mapa.pista(local)),
                           ("causa_mecanismo", mapa.mecanismo(local))):
            if item is None:
                continue
            liberadas = [porta for porta, _, requisito in abertas
                         if requisito == item and (porta in um.portas) != (porta in outro.portas)]
            if liberadas:
                portas = (MENSAGENS["uma_porta"].format(porta=liberadas[0]) if len(liberadas) == 1
                          else MENSAGENS["varias_portas"].format(portas=_em_lista(liberadas)))
                causas.append(MENSAGENS[nome].format(item=item, local=local, portas=portas))
    if um.energia != outro.energia:
        causas.append(MENSAGENS["causa_energia"].format(a=um.energia, b=outro.energia))
    componentes = _em_lista([MENSAGENS[f"letra_{i}"] for i in par.difere])
    return MENSAGENS["chaves_diferem"].format(componentes=componentes, causas="; ".join(causas))


def _em_lista(itens):
    """Os itens como "A", "A e B" ou "A, B e C"."""
    if len(itens) < 2:
        return "".join(itens)
    return MENSAGENS["e_o_ultimo"].format(anteriores=", ".join(itens[:-1]), ultimo=itens[-1])


def texto_dos_destinos(destinos):
    """Os destinos como "[C, F]"."""
    return "[" + ", ".join(destinos) + "]"


def texto_da_chave(chave):
    """A chave de um estado sem espaços, como "(2,1,1,0,2)"; um número, como ele é."""
    return formatar_chave(chave) if isinstance(chave, tuple) else str(chave)


def _se_invalida(valor, aceitos):
    return None if valor in aceitos else MENSAGENS["resposta_invalida"].format(valor=valor)


def _montar_arvore(chaves):
    """A AVL com as chaves, na ordem, e os eventos da última inserção. O(n²) com n ≤ 11."""
    eventos = []
    arvore = AVL(eventos.append)
    for chave in chaves:
        eventos.clear()
        arvore.inserir(chave)
    return arvore, eventos


def _explicar_rotacao(pendente, caso):
    """O caso lido nos fatores: o do nó desbalanceado e o do filho do lado mais alto."""
    nos = {no["chave"]: no for no in pendente["nos"]}
    no = nos[pendente["no"]]
    filho = nos[no["esq"] if no["fb"] > 0 else no["dir"]]
    return MENSAGENS["caso_errado"].format(
        no=texto_da_chave(no["chave"]), fb=com_sinal(no["fb"]),
        filho=texto_da_chave(filho["chave"]), fb_filho=com_sinal(filho["fb"]), caso=caso)


def _duplicados_da_bfs(cenario):
    """Os sucessores que a BFS exata achou na AVL e não expandiu de novo: estado e origem."""
    mapa = carregar_cenario(cenario)
    eventos = []
    arvore = bfs(mapa, ao_evento=eventos.append)["arvore"]
    return [{"chave": evento["chave"],
             "estado": mapa.rotulo(mapa.estado_da_chave(evento["chave"])),
             "origem": mapa.rotulo(arvore[evento["de"]].estado)}
            for evento in eventos if evento["t"] == "duplicado"]


def _montar_par(dados):
    """Refaz as duas rotas pelas regras e calcula chaves, diferenças e movimentos."""
    mapa = carregar_cenario(dados["cenario"])
    estados = []
    for campo in ("rota_a", "rota_b"):
        ok, movimento, motivo, estado = validar_rota(mapa, dados[campo], exigir_objetivo=False)
        if not ok:
            raise ErroCenario(MENSAGENS["rota_invalida"].format(
                par=dados["id"], campo=campo, movimento=movimento, motivo=motivo))
        estados.append(estado)
    chaves = tuple(mapa.chave(estado) for estado in estados)
    difere = tuple(i for i, (a, b) in enumerate(zip(*chaves)) if a != b)
    movimentos = tuple(tuple(acao["destino"] for acao, _ in sucessores(mapa, estado))
                       for estado in estados)
    return Par(dados["id"], dados["cenario"], (dados["rota_a"], dados["rota_b"]),
               bool(dados["pergunta_f"]), mapa, tuple(estados), chaves, difere, movimentos)


def _chaves(sequencia):
    """As chaves da sequência: a lista do arquivo ou as tentativas de inserção de uma busca."""
    if isinstance(sequencia, list):
        return tuple(sequencia)
    eventos = []
    BUSCAS[sequencia["busca"]](carregar_cenario(sequencia["cenario"]), ao_evento=eventos.append)
    return tuple(evento["chave"] for evento in eventos
                 if evento["t"] in ("descobrir", "duplicado"))


def _ler(caminho):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError) as erro:
        raise ErroCenario(MENSAGENS["quiz_invalido"].format(erro=erro)) from erro
