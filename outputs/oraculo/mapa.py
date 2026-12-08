"""Oraculo independente (rascunho de verificacao) para o mapa da Fase 3/5.

Nao e o codigo do EP: serve para conferir, por enumeracao, as rotas,
os estados e as ordens de visita previstas na especificacao.
Regras modeladas (decisoes da analise independente):
- grafo nao dirigido, vizinhos em ordem crescente de id;
- pista coletada automaticamente ao chegar no vertice (inclusive o inicial);
- porta = aresta com requisito (pista ou mecanismo); liberada quando o requisito
  e satisfeito (pista coletada / mecanismo acionado ao chegar no vertice do mecanismo);
- requisito de entrada em vertice = porta em todas as arestas incidentes;
- cada movimento custa 1 de energia (ou o peso da aresta);
- progresso k da cadeia de custodia (opcional): ao chegar no local de cadeia[k], k += 1;
- objetivo: pos == destino e requisitos_objetivo contidos em P e k == len(cadeia).
"""
from collections import deque
import itertools


class Cenario:
    def __init__(self, nome, vertices, arestas, inicio, destino, pistas=None,
                 req_entrada=None, portas_aresta=None, mecanismos=None,
                 energia=10, req_objetivo=(), cadeia=(), locais_cadeia=None, pesos=None):
        self.nome = nome
        self.vertices = sorted(vertices)
        self.idx = {v: i for i, v in enumerate(self.vertices)}
        self.adj = {v: [] for v in self.vertices}
        self.peso = {}
        vistos = set()
        for (u, v) in arestas:
            assert u != v, "laco"
            k = frozenset((u, v))
            assert k not in vistos, f"aresta duplicada {u}-{v}"
            vistos.add(k)
            self.adj[u].append(v)
            self.adj[v].append(u)
            self.peso[k] = (pesos or {}).get(k, 1)
        for v in self.adj:
            self.adj[v].sort()
        self.n_arestas = len(vistos)
        self.inicio, self.destino = inicio, destino
        self.pistas = pistas or {}            # vertice -> pista
        self.mecanismos = mecanismos or {}    # vertice -> nome do mecanismo
        # portas: id -> (frozenset aresta, requisito)
        self.portas = {}
        for v, req in (req_entrada or {}).items():
            for u in self.adj[v]:
                self.portas[f"{req}@{min(u, v)}{max(u, v)}"] = (frozenset((u, v)), req)
        for (u, v), req in (portas_aresta or {}).items():
            self.portas[f"{req}@{min(u, v)}{max(u, v)}"] = (frozenset((u, v)), req)
        self.porta_ids = sorted(self.portas)
        self.porta_da_aresta = {}
        for pid, (ar, req) in self.portas.items():
            assert ar in self.peso, f"porta em aresta inexistente {pid}"
            self.porta_da_aresta.setdefault(ar, []).append(pid)
        self.ids_pistas = sorted(set(self.pistas.values()))
        self.energia = energia
        self.req_objetivo = frozenset(req_objetivo)
        self.cadeia = tuple(cadeia)
        self.locais_cadeia = locais_cadeia or {}

    # ---------- estado = (pos, P, L, k, e) com P e L como frozenset ----------
    def chegar(self, v, P, L, k):
        P = set(P)
        if v in self.pistas:
            P.add(self.pistas[v])
        L = set(L)
        mec = self.mecanismos.get(v)
        for pid, (ar, req) in self.portas.items():
            if req in P or req == mec:   # pista coletada ou mecanismo acionado ao chegar
                L.add(pid)
        if k < len(self.cadeia) and self.locais_cadeia.get(self.cadeia[k]) == v:
            k += 1
        return frozenset(P), frozenset(L), k

    def inicial(self):
        P, L, k = self.chegar(self.inicio, frozenset(), frozenset(), 0)
        return (self.inicio, P, L, k, self.energia)

    def validar_mov(self, s, v):
        u, P, L, k, e = s
        ar = frozenset((u, v))
        if v not in self.adj.get(u, []):
            return False, f"{u}-{v} nao e conexao"
        for pid in self.porta_da_aresta.get(ar, []):
            if pid not in L:
                return False, f"porta {pid} fechada (requer {self.portas[pid][1]})"
        if e < self.peso[ar]:
            return False, "energia insuficiente"
        return True, "ok"

    def mover(self, s, v):
        u, P, L, k, e = s
        P2, L2, k2 = self.chegar(v, P, L, k)
        return (v, P2, L2, k2, e - self.peso[frozenset((u, v))])

    def sucessores(self, s):
        out = []
        for v in self.adj[s[0]]:
            ok, _ = self.validar_mov(s, v)
            if ok:
                out.append((v, self.mover(s, v)))
        return out

    def objetivo(self, s):
        pos, P, L, k, e = s
        return pos == self.destino and self.req_objetivo <= P and k == len(self.cadeia)

    def config(self, s):
        return s[:4]

    def chave(self, s):
        pos, P, L, k, e = s
        mp = sum(1 << i for i, p in enumerate(self.ids_pistas) if p in P)
        ml = sum(1 << i for i, p in enumerate(self.porta_ids) if p in L)
        return (self.idx[pos], mp, ml, k, e)

    def fmt(self, s):
        pos, P, L, k, e = s
        return f"({pos},{{{','.join(sorted(P))}}},L{len(L)},k{k},e{e})"


def validar_rota(c, rota):
    """rota = lista de vertices comecando no inicio. Retorna (ok, motivo, estado_final)."""
    if not rota or rota[0] != c.inicio:
        return False, "rota deve comecar no inicio", None
    s = c.inicial()
    for i, v in enumerate(rota[1:], 1):
        ok, msg = c.validar_mov(s, v)
        if not ok:
            return False, f"mov {i} ({s[0]}->{v}): {msg}", s
        s = c.mover(s, v)
    if not c.objetivo(s):
        return False, "rota termina fora do objetivo", s
    return True, "aceita", s


def bfs(c, dominancia=False):
    s0 = c.inicial()
    vis = {}
    best = {}
    met = dict(descobertos=1, expandidos=0, duplicados=0, max_fronteira=1)
    vis[c.chave(s0)] = (None, None)
    best[c.config(s0)] = s0[4]
    ordem = [s0]
    if c.objetivo(s0):
        return [s0[0]], met, ordem
    F = deque([s0])
    while F:
        s = F.popleft()
        met["expandidos"] += 1
        for v, s2 in c.sucessores(s):
            k2 = c.chave(s2)
            if k2 in vis or (dominancia and best.get(c.config(s2), -1) >= s2[4]):
                met["duplicados"] += 1
                continue
            vis[k2] = (s, v)
            best[c.config(s2)] = max(best.get(c.config(s2), -1), s2[4])
            met["descobertos"] += 1
            ordem.append(s2)
            if c.objetivo(s2):
                return reconstruir(c, vis, s2), met, ordem
            F.append(s2)
            met["max_fronteira"] = max(met["max_fronteira"], len(F))
    return None, met, ordem


def reconstruir(c, vis, s):
    rota = []
    while s is not None:
        rota.insert(0, s[0])
        pai, _ = vis[c.chave(s)]
        s = pai
    return rota


def dfs_rec(c, dominancia=False):
    s0 = c.inicial()
    vis = {c.chave(s0): (None, None)}
    best = {c.config(s0): s0[4]}
    met = dict(descobertos=1, expandidos=0, duplicados=0, prof_max=0)
    ordem = [s0]

    def rec(s, prof):
        met["prof_max"] = max(met["prof_max"], prof)
        if c.objetivo(s):            # caso-base: sucesso
            return s
        met["expandidos"] += 1
        for v, s2 in c.sucessores(s):
            k2 = c.chave(s2)
            if k2 in vis or (dominancia and best.get(c.config(s2), -1) >= s2[4]):
                met["duplicados"] += 1
                continue
            vis[k2] = (s, v)
            best[c.config(s2)] = max(best.get(c.config(s2), -1), s2[4])
            met["descobertos"] += 1
            ordem.append(s2)
            r = rec(s2, prof + 1)
            if r is not None:
                return r
        return None                  # caso-base: falha (sem sucessor novo)

    g = rec(s0, 0)
    return (reconstruir(c, vis, g) if g else None), met, ordem


def dfs_iter(c):
    """DFS iterativa com pilha propria, marca ao desempilhar, empilha sucessores em ordem reversa."""
    s0 = c.inicial()
    pilha = [(s0, None, None)]
    vis = {}
    ordem = []
    max_p = 1
    while pilha:
        s, pai, v = pilha.pop()
        k = c.chave(s)
        if k in vis:
            continue
        vis[k] = (pai, v)
        ordem.append(s)
        if c.objetivo(s):
            return reconstruir(c, vis, s), ordem, max_p
        for v2, s2 in reversed(c.sucessores(s)):
            if c.chave(s2) not in vis:
                pilha.append((s2, s, v2))
        max_p = max(max_p, len(pilha))
    return None, ordem, max_p


def bfs_simples(c):
    """BFS no grafo puro (ignora portas/pistas/energia)."""
    pai = {c.inicio: None}
    F = deque([c.inicio])
    ordem = [c.inicio]
    while F:
        u = F.popleft()
        for v in c.adj[u]:
            if v not in pai:
                pai[v] = u
                ordem.append(v)
                F.append(v)
    if c.destino not in pai:
        return None, ordem
    r, x = [], c.destino
    while x is not None:
        r.insert(0, x)
        x = pai[x]
    return r, ordem


def todos_caminhos_simples(c, origem, destino):
    out = []

    def rec(u, cam):
        if u == destino:
            out.append(list(cam))
            return
        for v in c.adj[u]:
            if v not in cam:
                cam.append(v)
                rec(v, cam)
                cam.pop()
    rec(origem, [origem])
    return out


def enumerar_rotas_validas(c, Lmax):
    """Forca bruta SEM controle de visitados: todas as sequencias validas ate Lmax movimentos
    que terminam no objetivo (parando no primeiro alcance do objetivo)."""
    sols = []
    nos = [0]

    def rec(s, rota):
        nos[0] += 1
        if c.objetivo(s):
            sols.append(list(rota))
            return
        if len(rota) - 1 >= Lmax:
            return
        for v, s2 in c.sucessores(s):
            rota.append(v)
            rec(s2, rota)
            rota.pop()
    rec(c.inicial(), [c.inicio])
    return sols, nos[0]


def espaco_alcancavel(c, dominancia=False):
    s0 = c.inicial()
    vis = {c.chave(s0)}
    F = deque([s0])
    configs = {c.config(s0)}
    while F:
        s = F.popleft()
        for v, s2 in c.sucessores(s):
            k = c.chave(s2)
            if k not in vis:
                vis.add(k)
                configs.add(c.config(s2))
                F.append(s2)
    return len(vis), len(configs)


def relatorio(c, Lmax=None, mostrar_ordem=False):
    print(f"=== {c.nome}: |V|={len(c.vertices)} |E|={c.n_arestas} E0={c.energia} portas={c.porta_ids}")
    r, ordem = bfs_simples(c)
    print("BFS grafo puro:", "-".join(r) if r else None, "| ordem:", "".join(ordem))
    if r:
        print("  rota do grafo puro e valida?", validar_rota(c, r)[:2])
    for dom in (False, True):
        rb, mb, ob = bfs(c, dom)
        rd, md, od = dfs_rec(c, dom)
        tag = "DOM" if dom else "EXATA"
        print(f"[{tag}] BFS rota={'-'.join(rb) if rb else None} len={len(rb)-1 if rb else None} met={mb}")
        print(f"[{tag}] DFS rota={'-'.join(rd) if rd else None} len={len(rd)-1 if rd else None} met={md}")
        if mostrar_ordem and not dom:
            print("   ordem BFS:", " ".join(c.fmt(s) for s in ob))
            print("   ordem DFS:", " ".join(c.fmt(s) for s in od))
    ri, oi, mp = dfs_iter(c)
    rd, md, od = dfs_rec(c)
    print("DFS iterativa == recursiva (rota)?", ri == rd, "| mesma ordem?",
          [c.chave(s) for s in oi] == [c.chave(s) for s in od], "| max pilha:", mp)
    print("espaco alcancavel (chaves, configs):", espaco_alcancavel(c))
    if Lmax is not None:
        sols, nos = enumerar_rotas_validas(c, Lmax)
        sols.sort(key=lambda x: (len(x), x))
        print(f"forca bruta ate {Lmax} mov: {len(sols)} rotas validas, {nos} nos de arvore (sem visitados)")
        for s in sols[:8]:
            print("   ", "-".join(s), len(s) - 1)
        if sols:
            m = len(sols[0]) - 1
            print("   minimo por forca bruta:", m, "| rotas minimas:", ["-".join(x) for x in sols if len(x) - 1 == m])
