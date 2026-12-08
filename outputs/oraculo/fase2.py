"""Oraculo da Fase 2 (regras P2-A): fila de entrada -> pilha temporaria / lista de custodia / arquivo.
Estado canonico: (i = quantos ja sairam da fila, pilha (tupla base->topo), j = tamanho da lista)
A lista e sempre um prefixo do alvo T; o arquivo e determinado por (i, pilha, j).
Acoes: ACEITAR (frente==esperada -> lista), GUARDAR (frente -> pilha, se |pilha|<C),
       RETIRAR (topo==esperada -> lista), ARQUIVAR (frente nao pertence a T -> arquivo).
Vitoria: j == |T| e fila vazia e pilha vazia."""
from collections import deque
import sys

def acoes(Q, T, C, s):
    i, P, j = s
    esp = T[j] if j < len(T) else None
    out = []
    if i < len(Q):
        f = Q[i]
        if f == esp: out.append(("ACEITAR", (i+1, P, j+1)))
        if len(P) < C: out.append(("GUARDAR", (i+1, P+(f,), j)))
        if f not in T: out.append(("ARQUIVAR", (i+1, P, j)))
    if P and P[-1] == esp:
        out.append(("RETIRAR", (i, P[:-1], j+1)))
    return out

def vitoria(Q, T, s):
    i, P, j = s
    return j == len(T) and i == len(Q) and not P

def analisar(Q, T, C):
    s0 = (0, (), 0)
    pai = {s0: None}
    F = deque([s0]); ordem = [s0]
    sol = None
    while F:
        s = F.popleft()
        if vitoria(Q, T, s) and sol is None: sol = s
        for a, s2 in acoes(Q, T, C, s):
            if s2 not in pai:
                pai[s2] = (s, a); F.append(s2); ordem.append(s2)
    # caminho minimo
    cam = []
    x = sol
    while x is not None and pai[x] is not None:
        p, a = pai[x]; cam.insert(0, a); x = p
    # estados sem saida: de onde a vitoria e inalcancavel
    alcanca = {s for s in pai if vitoria(Q, T, s)}
    mudou = True
    while mudou:
        mudou = False
        for s in pai:
            if s not in alcanca and any(s2 in alcanca for _, s2 in acoes(Q, T, C, s)):
                alcanca.add(s); mudou = True
    becos = [s for s in pai if not acoes(Q, T, C, s) and not vitoria(Q, T, s)]
    sem_saida = [s for s in pai if s not in alcanca]
    # numero de solucoes minimas (contagem de caminhos minimos)
    return dict(estados=len(pai), min_acoes=len(cam), solucao=cam, becos=len(becos),
                sem_saida=len(sem_saida), exemplos_beco=[fmt(Q, s) for s in becos[:4]])

def fmt(Q, s):
    i, P, j = s
    return f"fila={list(Q[i:])} pilha={list(P)} lista_len={j}"

def contar_solucoes_minimas(Q, T, C):
    # BFS por niveis contando caminhos
    s0 = (0, (), 0)
    dist = {s0: 0}; cnt = {s0: 1}; F = deque([s0])
    while F:
        s = F.popleft()
        for a, s2 in acoes(Q, T, C, s):
            if s2 not in dist:
                dist[s2] = dist[s] + 1; cnt[s2] = cnt[s]; F.append(s2)
            elif dist[s2] == dist[s] + 1:
                cnt[s2] += cnt[s]
    alvo = [s for s in dist if vitoria(Q, T, s)]
    m = min(dist[s] for s in alvo)
    return m, sum(cnt[s] for s in alvo if dist[s] == m)

Q = ("E1","E2","E3","E4","E5","E6")
T = ("E2","E4","E1","E6")
for C in (1, 2, 3, 6):
    r = analisar(Q, T, C)
    print(f"C={C}:", {k: v for k, v in r.items()}, "| solucoes minimas:", contar_solucoes_minimas(Q, T, C))

# Regras de validacao isoladas (feedback)
def validar(Q, T, C, s, acao):
    i, P, j = s
    esp = T[j] if j < len(T) else None
    if acao in ("ACEITAR","GUARDAR","ARQUIVAR") and i >= len(Q):
        return False, "fila vazia"
    f = Q[i] if i < len(Q) else None
    if acao == "ACEITAR":
        return (f == esp, "ok" if f == esp else f"{f} nao e a proxima da cadeia (esperada {esp})")
    if acao == "GUARDAR":
        return (len(P) < C, "ok" if len(P) < C else "pilha cheia")
    if acao == "ARQUIVAR":
        return (f not in T, "ok" if f not in T else f"{f} pertence a cadeia; nao pode ser arquivada")
    if acao == "RETIRAR":
        if not P: return False, "pilha vazia"
        return (P[-1] == esp, "ok" if P[-1] == esp else f"topo {P[-1]} nao e a esperada ({esp})")
s0 = (0, (), 0)
for a in ("ACEITAR","ARQUIVAR","RETIRAR","GUARDAR"):
    print("inicio:", a, validar(Q, T, 3, s0, a))
# armadilha: guardar E1, aceitar E2, guardar E3 (cobre E1)
s = (3, ("E1","E3"), 1)
print("armadilha E3 sobre E1:", fmt(Q, s), "acoes:", [a for a,_ in acoes(Q,T,3,s)])
