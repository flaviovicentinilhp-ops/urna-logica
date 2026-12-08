"""Do domínio para o JSON das telas (design §11.4 e §11.5): muda o formato, nunca decide regra."""

from urna_logica.dominio import fase1 as dominio_fase1
from urna_logica.dominio import fase4 as dominio_fase4
from urna_logica.dominio import fase5 as dominio_fase5
from urna_logica.dominio import sessao as dominio_sessao


def para_json(valor):
    """Tuplas viram listas, em qualquer profundidade; o resto fica como está."""
    if isinstance(valor, dict):
        return {chave: para_json(item) for chave, item in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [para_json(item) for item in valor]
    return valor


class Coletor:
    """O observador `ao_evento` (AD-005) que guarda os eventos já em JSON, na ordem."""

    def __init__(self):
        self.eventos = []

    def __call__(self, evento):
        self.eventos.append(para_json(evento))


# Fase 1: o arquivo de registros

def registros(vetor):
    """Cada registro como um objeto com os seis campos."""
    return [registro._asdict() for registro in vetor]


def estado_da_fase1(partida):
    """O estado da partida, com o histórico (do topo para a base) e a frase do fecho."""
    estado = partida.estado
    historico = [{campo: valor for campo, valor in desfazer.acao.items()
                  if campo in ("tipo", "seed")} for desfazer in partida.historico.iterar()]
    return {
        "seed": estado.seed,
        "vetor": registros(estado.vetor),
        "criterio": None if estado.criterio is None else list(estado.criterio),
        "algoritmo": estado.algoritmo,
        "ultima_ordenacao": para_json(estado.ultima_ordenacao),
        "ultima_comparacao": para_json(estado.ultima_comparacao),
        "historico": historico,
        "concluida": partida.concluida,
        "conclusao": dominio_fase1.MENSAGENS["sucesso"] if partida.concluida else "",
    }


# Fase 2: a central de triagem

def estado_da_fase2(partida):
    """As quatro estruturas, o alvo e o histórico (do topo para a base)."""
    estado = partida.estado
    return {
        **_custodia(estado),
        "capacidade": estado.capacidade,
        "alvo": list(estado.alvo),
        "esperada": estado.esperada(),
        "itens": {},  # a evidência da Fase 2 é só o id
        "historico": [{"tipo": tipo, "item": item, "de": de, "para": para}
                      for tipo, item, de, para in partida.historico.iterar()],
        "concluida": partida.concluida,
    }


# Fase 4: o cofre dos estados

def estado_da_fase4(partida):
    """As duas partes como `Fase4.visao`, com o histórico (do topo para a base)."""
    fase, historico, depois = partida.fase, [], partida.estado
    for antes in partida.historico.iterar():  # a pilha de desfazer guarda o estado anterior
        historico.append(fase.jogada_entre(antes, depois))
        depois = antes
    return para_json({
        **fase.visao(partida.estado),
        "historico": historico,
        "concluida": partida.concluida,
        "conclusao": dominio_fase4.MENSAGENS["sucesso"] if partida.concluida else "",
    })


# Fase 5: a auditoria final

def estado_da_fase5(partida):
    """O estado da porta P49 mais o que a tela escreve com palavras do domínio."""
    estado = partida.estado
    if estado["lote"] is not None:
        estado["lote"]["registros"] = registros(estado["lote"]["registros"])
    if estado["ordenacao"] is not None:
        estado["ordenacao"]["vetor"] = registros(estado["ordenacao"]["vetor"])
    if estado["custodia"] is not None:
        estado["custodia"]["pilha"] = estado["custodia"]["pilha"][::-1]  # da base para o topo
    if estado["rota"] is not None:
        mapa, ficha = partida.sessao_rota.fase, partida.sessao_rota.estado
        estado["rota"]["chave"] = mapa.chave(ficha)
        estado["rota"]["rotulo"] = mapa.rotulo(ficha)
    relatorio = estado["relatorio"]
    if relatorio is not None:
        veredito = "consistente" if relatorio["consistente"] else "inconsistente"
        relatorio["veredito"] = dominio_fase5.MENSAGENS[veredito]
        for item, detalhe in zip(relatorio["itens"], partida.detalhes()):
            item["detalhe"] = detalhe if item["ok"] else item["motivo"]
    conclusao = ""
    if partida.concluida:
        conclusao = dominio_fase5.MENSAGENS[
            "sucesso" if relatorio["consistente"] else "pendente"]
    return para_json({
        **estado,
        "abertura": dominio_fase5.MENSAGENS["abertura"],
        "manchetes_dos_lotes": partida.manchetes_dos_lotes(),
        "conclusao": conclusao,
        "situacao": dominio_sessao.MENSAGENS["fase_concluida"] if partida.concluida else "",
    })


# Fase 3: o mapa jogado à mão

def cenario(mapa):
    """O que a tela precisa para desenhar o mapa; nenhuma regra."""
    return {
        "id": mapa.id,
        "nome": mapa.titulo,
        "vertices": [mapa.vertice(v) for v in mapa.vertices],
        "arestas": para_json(mapa.arestas),
        "portas": [{"id": porta, "aresta": list(aresta), "requisito": requisito}
                   for porta, aresta, requisito in mapa.portas_com_aresta()],
        "inicio": mapa.inicio,
        "destino": mapa.destino,
        "energia_inicial": mapa.energia_inicial,
        "requisitos_objetivo": list(mapa.requisitos_objetivo),
        "cadeia": list(mapa.cadeia),
        "locais_cadeia": dict(mapa.locais_cadeia),
    }


def estado_do_mapa(partida):
    """O estado da partida, com a chave, o rótulo, a trilha e o histórico (do topo para a base)."""
    mapa, estado = partida.fase, partida.estado
    historico = []
    seguinte = estado.pos
    for anterior in partida.historico.iterar():  # a pilha de desfazer guarda o estado anterior
        historico.append({"tipo": "MOVER", "de": anterior.pos, "destino": seguinte})
        seguinte = anterior.pos
    return {
        "cenario": mapa.id,
        **_posicao(estado),
        "chave": para_json(mapa.chave(estado)),
        "rotulo": mapa.rotulo(estado),
        "trilha": list(partida.trilha.iterar()),
        "historico": historico,
        "concluida": partida.concluida,
        "conclusao": mapa.texto_da_conclusao() if partida.concluida else "",
    }


def saidas(partida):
    """Cada ação candidata com o veredito de `validar`, como a sessão o dá."""
    return [{"acao": dict(acao), "ok": ok, "motivo": None if ok is None else motivo or ""}
            for acao, ok, motivo in partida.saidas()]


def _posicao(estado):
    return {"pos": estado.pos, "pistas": list(estado.pistas), "portas": list(estado.portas),
            "k": estado.k, "energia": estado.energia}


# Resolver: o resultado de uma busca

def resultado_da_busca(fase, resultado, custodia=False):
    """A resposta da busca; na custódia a rota é a lista de tipos de ação."""
    if custodia:
        rota = [acao["tipo"] for acao in resultado["acoes"]]
    else:
        rota = [estado.pos for estado in resultado["rota"].iterar()]
    estado = _custodia if custodia else _posicao
    return {
        "sucesso": resultado["sucesso"],
        "rota": rota,
        "acoes": para_json(resultado["acoes"]),
        "metricas": para_json(resultado["metricas"]),
        "ordem_visita": para_json(resultado["ordem_visita"]),
        "fronteira_final": para_json(resultado["fronteira_final"]),
        "arvore": [{"id": no.id, "pai": no.pai, "acao": para_json(no.acao),
                    "chave": para_json(no.chave), "profundidade": no.profundidade,
                    "rotulo": fase.rotulo(no.estado), "estado": estado(no.estado)}
                   for no in resultado["arvore"]],
    }


def _custodia(estado):
    return {"fila": list(estado.fila.iterar()),
            "pilha": list(estado.pilha.iterar())[::-1],  # da base para o topo
            "lista": list(estado.lista.iterar()),
            "arquivo": list(estado.arquivo.iterar())}
