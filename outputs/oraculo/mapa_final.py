"""Buscas da sintese final sobre o mesmo Cenario de mapa.py:
BFS com teste de objetivo ao RETIRAR da fila (marcacao na descoberta);
DFS recursiva com teste ao ENTRAR (marcacao na descoberta, imediatamente antes da chamada).
Metricas: descobertos (inclui o inicial), visitados (testados como objetivo), expandidos
(visitados que nao eram objetivo), duplicados (sucessores descartados pelo controle de visitados),
max_fronteira (BFS: maior tamanho da fila), prof_max (DFS: maior profundidade da recursao)."""
from collections import deque
from mapa import Cenario, reconstruir, validar_rota, enumerar_rotas_validas, espaco_alcancavel
def _novo(c, s2, vis, best, dominancia):
    k2 = c.chave(s2)
    return not (k2 in vis or (dominancia and best.get(c.config(s2), -1) >= s2[4]))
def bfs(c, dominancia=False):
    s0 = c.inicial(); vis = {c.chave(s0): (None, None)}; best = {c.config(s0): s0[4]}
    met = dict(descobertos=1, visitados=0, expandidos=0, duplicados=0, max_fronteira=1)
    desc = [s0]; visit = []; F = deque([s0])
    while F:
        s = F.popleft(); met["visitados"] += 1; visit.append(s)
        if c.objetivo(s): return reconstruir(c, vis, s), met, desc, visit
        met["expandidos"] += 1
        for v, s2 in c.sucessores(s):
            if not _novo(c, s2, vis, best, dominancia): met["duplicados"] += 1; continue
            vis[c.chave(s2)] = (s, v); best[c.config(s2)] = max(best.get(c.config(s2), -1), s2[4])
            met["descobertos"] += 1; desc.append(s2); F.append(s2)
            met["max_fronteira"] = max(met["max_fronteira"], len(F))
    return None, met, desc, visit
def dfs(c, dominancia=False):
    s0 = c.inicial(); vis = {c.chave(s0): (None, None)}; best = {c.config(s0): s0[4]}
    met = dict(descobertos=1, visitados=0, expandidos=0, duplicados=0, prof_max=0)
    desc = [s0]
    def rec(s, prof):
        met["visitados"] += 1; met["prof_max"] = max(met["prof_max"], prof)
        if c.objetivo(s): return s                       # caso-base: sucesso
        met["expandidos"] += 1
        for v, s2 in c.sucessores(s):
            if not _novo(c, s2, vis, best, dominancia): met["duplicados"] += 1; continue
            vis[c.chave(s2)] = (s, v); best[c.config(s2)] = max(best.get(c.config(s2), -1), s2[4])
            met["descobertos"] += 1; desc.append(s2)
            r = rec(s2, prof + 1)
            if r is not None: return r
        return None                                      # caso-base: falha
    g = rec(s0, 0)
    return (reconstruir(c, vis, g) if g else None), met, desc, desc
def S0(E0=4):
    return Cenario("S0 micro", "ABDF", [("A","B"),("B","D"),("B","F")], "A", "F",
                   pistas={"D": "AUT"}, req_entrada={"F": "AUT"}, energia=E0)
