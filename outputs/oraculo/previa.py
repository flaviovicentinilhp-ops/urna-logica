"""Oraculo independente para conferir as afirmacoes da analise anterior (grafo DIRIGIDO,
ordem de vizinhos declarada, portas derivadas das pistas, BFS com teste ao retirar,
DFS recursiva com teste ao entrar, marcacao na descoberta)."""
from collections import deque
class Mapa:
    def __init__(s, nome, saidas, inicio, destino, pistas, requisitos, energia):
        s.nome, s.saidas, s.inicio, s.destino = nome, saidas, inicio, destino
        s.pistas, s.req, s.energia = pistas, requisitos, energia   # req: vertice -> frozenset de pistas
    def inicial(s):
        P = frozenset([s.pistas[s.inicio]]) if s.inicio in s.pistas else frozenset()
        return (s.inicio, P, s.energia)
    def validar(s, st, v):
        pos, P, e = st
        if v not in s.saidas.get(pos, []): return False, f"{pos}->{v} nao e arco"
        falta = s.req.get(v, frozenset()) - P
        if falta: return False, f"entrada em {v} requer {sorted(falta)}"
        if e < 1: return False, "energia insuficiente"
        return True, ""
    def aplicar(s, st, v):
        pos, P, e = st
        P2 = P | {s.pistas[v]} if v in s.pistas else P
        return (v, frozenset(P2), e - 1)
    def sucessores(s, st):
        for v in s.saidas.get(st[0], []):
            if s.validar(st, v)[0]: yield v, s.aplicar(st, v)
    def objetivo(s, st): return st[0] == s.destino
def rota(pai, st):
    r = []
    while st is not None: r.append(st[0]); st = pai[st]
    return "".join(reversed(r))
def bfs(m, chave=lambda st: st):
    s0 = m.inicial(); pai = {s0: None}; vis = {chave(s0)}; f = deque([s0]); ordem = []; desc = 1; dup = 0
    while f:
        st = f.popleft(); ordem.append(st[0])
        if m.objetivo(st): return rota(pai, st), dict(descobertos=desc, visitados=len(ordem), duplicados=dup), ordem
        for v, s2 in m.sucessores(st):
            if chave(s2) in vis: dup += 1; continue
            vis.add(chave(s2)); pai[s2] = st; f.append(s2); desc += 1
    return None, dict(descobertos=desc, visitados=len(ordem), duplicados=dup), ordem
def dfs(m, chave=lambda st: st):
    s0 = m.inicial(); vis = {chave(s0)}; ordem = []; cont = dict(descobertos=1, duplicados=0)
    def rec(st, cam):
        ordem.append(st[0])
        if m.objetivo(st): return cam
        for v, s2 in m.sucessores(st):
            if chave(s2) in vis: cont["duplicados"] += 1; continue
            vis.add(chave(s2)); cont["descobertos"] += 1
            r = rec(s2, cam + v)
            if r: return r
        return None
    r = rec(s0, s0[0]); cont["visitados"] = len(ordem); return r, cont, ordem
def todas_rotas(m):
    out = []
    def rec(st, cam):
        if m.objetivo(st): out.append(cam); return
        for v, s2 in m.sucessores(st): rec(s2, cam + v)
    rec(m.inicial(), m.inicial()[0]); return out
AUT, SEQ, CONF = "AUT", "SEQ", "CONF"
F_ = frozenset
def base(E=8):
    return Mapa("base", {"A": ["B","C"], "B": ["D","O"], "C": ["B","E"], "D": ["B"], "E": ["B"],
                         "O": ["P","F"], "P": ["F"]}, "A", "F", {"D": AUT, "E": SEQ},
                {"O": F_([SEQ]), "F": F_([AUT])}, E)
def ampliado(E=12):
    return Mapa("ampliado", {"A": ["B","C"], "B": ["D","O"], "C": ["B","E"], "D": ["B"], "E": ["B"],
                             "O": ["P","F","Q"], "P": ["F"], "Q": ["R"], "R": ["P","O"]}, "A", "F",
                {"D": AUT, "E": SEQ, "Q": CONF}, {"O": F_([SEQ]), "F": F_([AUT, CONF])}, E)
def micro(E=4):
    return Mapa("micro", {"A": ["B"], "B": ["D","F"], "D": ["B"]}, "A", "F", {"D": AUT}, {"F": F_([AUT])}, E)
def diamante():
    return Mapa("diamante", {"A": ["B","C"], "B": ["D"], "C": ["D"], "D": []}, "A", "Z", {}, {}, 2)
if __name__ == "__main__":
    narcos = lambda m: sum(len(v) for v in m.saidas.values())
    for m in (base(8), ampliado(12)):
        print(m.nome, "vertices", len(set(m.saidas) | {w for l in m.saidas.values() for w in l}), "arcos", narcos(m))
        print("  BFS", bfs(m)[:2]); print("  DFS", dfs(m)[:2])
        rs = todas_rotas(m); print("  rotas validas:", len(rs), "min", min(map(len, rs)) - 1 if rs else None,
                                   "minimas:", sorted(r for r in rs if len(r) == min(map(len, rs))))
        print("  so por posicao: BFS", bfs(m, chave=lambda st: st[0])[0], " DFS", dfs(m, chave=lambda st: st[0])[0])
    for m, E in ((base, 6), (base, 7), (ampliado, 9), (ampliado, 10)):
        print(m.__name__, "E0 =", E, "BFS", bfs(m(E))[0], "DFS", dfs(m(E))[0])
    # beco sem saida: depois de A->B, F e alcancavel com qualquer energia?
    for E in (8, 20, 50):
        m = base(E); st = m.aplicar(m.inicial(), "B")
        alc = set(); pilha = [st]
        while pilha:
            x = pilha.pop()
            if x in alc: continue
            alc.add(x); pilha.extend(s2 for _, s2 in m.sucessores(x))
        print(f"base E0={E}: depois de A->B, algum estado com F alcancavel?", any(x[0] == "F" for x in alc))
    for E in (4, 3):
        m = micro(E); print("micro E0 =", E, "BFS", bfs(m)[:2], "DFS", dfs(m)[0], "so posicao", bfs(m, chave=lambda st: st[0])[0])
    m = diamante(); rb = bfs(m); rd = dfs(m)
    print("diamante BFS ordem", rb[2], rb[1], "| DFS ordem", rd[2], rd[1])
    # controles negativos
    m = base(8); s = m.aplicar(m.inicial(), "B"); print("sem SEQ: B->O", m.validar(s, "O"))
    s = m.inicial()
    for v in "CEBO": s = m.aplicar(s, v)
    print("sem AUT: apos A-C-E-B-O, O->F", m.validar(s, "F"))
    m = ampliado(12); s = m.inicial()
    for v in "CEBDBO": s = m.aplicar(s, v)
    print("sem CONF (ampliado): O->F", m.validar(s, "F"))
    m = base(1); s = m.aplicar(m.inicial(), "B"); print("sem energia: B->D com saldo", s[2], m.validar(s, "D"))
    # pista atras da porta que a exige: X tem SEQ e exige SEQ
    m = Mapa("porta-pista", {"A": ["X"], "X": []}, "A", "X", {"X": SEQ}, {"X": F_([SEQ])}, 3)
    print("pista atras da porta: A->X", m.validar(m.inicial(), "X"))
    # feedback 'ja explorado' com chave exata: algum estado completo se repete numa partida sem desfazer?
    m = base(8); vistos = set(); s = m.inicial(); rep_exata = 0; rep_dom = []
    vistos_cfg = {}
    for v in "CEBDBDB":
        s = m.aplicar(s, v)
        if s in vistos: rep_exata += 1
        cfg = (s[0], s[1])
        if cfg in vistos_cfg and vistos_cfg[cfg] >= s[2]: rep_dom.append((s[0], sorted(s[1]), s[2], vistos_cfg[cfg]))
        vistos.add(s); vistos_cfg[cfg] = max(vistos_cfg.get(cfg, -1), s[2])
    print("partida A-C-E-B-D-B-D-B: repeticoes exatas", rep_exata, "| dominancia (mesma config, energia >=):", rep_dom)
