"""Fase 2 da sintese: estruturas mutaveis (fila, pilha temporaria, lista de custodia, arquivo),
historico = pilha de registros de transferencia, desfazer = operacao inversa.
Confere por enumeracao: para todo estado alcancavel e toda acao valida, aplicar+desfazer
restaura exatamente o estado (comparado com uma copia tirada antes)."""
from collections import deque
Q = ["E1","E2","E3","E4","E5","E6"]; T = ["E2","E4","E1","E6"]; C = 3
class Triagem:
    def __init__(s):
        s.fila = list(Q); s.pilha = []; s.custodia = []; s.arquivo = []; s.hist = []
        s.cont = dict(insercoes_lista=0, remocoes_lista=0, reinsercoes_frente=0)
    def esperada(s): return T[len(s.custodia)] if len(s.custodia) < len(T) else None
    def foto(s): return (tuple(s.fila), tuple(s.pilha), tuple(s.custodia), tuple(s.arquivo))
    def validar(s, acao):
        esp = s.esperada()
        if acao == "ACEITAR":
            if not s.fila: return False, "fila vazia"
            return (s.fila[0] == esp), f"{s.fila[0]} nao e a proxima da cadeia (esperada: {esp})"
        if acao == "GUARDAR":
            if not s.fila: return False, "fila vazia"
            return (len(s.pilha) < C), f"pilha temporaria cheia (capacidade {C})"
        if acao == "RETIRAR":
            if not s.pilha: return False, "pilha vazia"
            return (s.pilha[-1] == esp), f"topo {s.pilha[-1]} nao e a esperada ({esp})"
        if acao == "ARQUIVAR":
            if not s.fila: return False, "fila vazia"
            return (s.fila[0] not in T), f"{s.fila[0]} pertence a cadeia; nao pode ser arquivada"
        return False, "acao desconhecida"
    def aplicar(s, acao):
        ok, msg = s.validar(acao)
        if not ok: return False, msg                      # recusa: nada muda (nem o historico)
        if acao == "RETIRAR": x = s.pilha.pop(); origem = "pilha"
        else: x = s.fila.pop(0); origem = "fila"
        destino = {"ACEITAR": "custodia", "GUARDAR": "pilha", "RETIRAR": "custodia", "ARQUIVAR": "arquivo"}[acao]
        getattr(s, destino).append(x)
        if destino in ("custodia", "arquivo"): s.cont["insercoes_lista"] += 1
        s.hist.append((acao, x, origem, destino)); return True, f"{acao} {x}"
    def desfazer(s):
        if not s.hist: return False, "nada a desfazer"
        acao, x, origem, destino = s.hist.pop()
        y = getattr(s, destino).pop()                    # remove pela extremidade onde entrou
        assert y == x
        if destino in ("custodia", "arquivo"): s.cont["remocoes_lista"] += 1
        if origem == "fila": s.fila.insert(0, x); s.cont["reinsercoes_frente"] += 1   # volta a FRENTE
        else: s.pilha.append(x)
        return True, f"desfeito {acao} {x}"
    def vitoria(s): return s.custodia == T and not s.fila and not s.pilha
import copy
def enumerar():
    ini = Triagem(); vistos = {ini.foto(): ini}; F = deque([ini]); testes = 0
    while F:
        s = F.popleft()
        for a in ("ACEITAR", "GUARDAR", "RETIRAR", "ARQUIVAR"):
            antes = s.foto(); hist_antes = list(s.hist)
            ok, _ = s.aplicar(a)
            if not ok:
                assert s.foto() == antes and s.hist == hist_antes; continue   # recusa nao corrompe
            depois = copy.deepcopy(s)
            s.desfazer(); testes += 1
            assert s.foto() == antes and s.hist == hist_antes, (a, antes, s.foto())
            if depois.foto() not in vistos: vistos[depois.foto()] = depois; F.append(depois)
    return vistos, testes
if __name__ == "__main__":
    vistos, testes = enumerar()
    print("estados alcancaveis:", len(vistos), "| pares (estado, acao valida) com aplicar+desfazer conferidos:", testes)
    print("estados de vitoria:", sum(1 for s in vistos.values() if s.vitoria()))
    # traco da analise anterior + desfazer
    s = Triagem()
    print("aceitar E1 no inicio:", s.validar("ACEITAR"))
    s.aplicar("GUARDAR"); s.desfazer(); print("guardar E1 + desfazer -> fila", s.fila)
    for a in ("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR", "ARQUIVAR"): assert s.aplicar(a)[0], a
    print("apos 6 acoes: fila", s.fila, "pilha", s.pilha, "custodia", s.custodia, "arquivo", s.arquivo)
    s.desfazer(); print("desfazer ARQUIVAR(E5): fila", s.fila, "arquivo", s.arquivo)
    s.desfazer(); print("desfazer RETIRAR(E1): pilha", s.pilha, "custodia", s.custodia)
    for a in ("RETIRAR", "ARQUIVAR", "ACEITAR"): assert s.aplicar(a)[0], a
    print("vitoria:", s.vitoria(), "custodia", s.custodia, "arquivo", s.arquivo, "contadores", s.cont)
    # armadilha: E3 sobre E1
    s = Triagem(); s.aplicar("GUARDAR"); s.aplicar("ACEITAR"); s.aplicar("GUARDAR")
    print("E3 guardada sobre E1: pilha", s.pilha, "| RETIRAR:", s.validar("RETIRAR"), "| ARQUIVAR(E4)?", s.validar("ARQUIVAR"))
