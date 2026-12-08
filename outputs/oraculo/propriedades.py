"""Teste de propriedades das politicas de visitados em cenarios aleatorios (seed fixa)."""
import sys, random, io, contextlib
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from mapa import *
rnd = random.Random(12345)
def cenario_aleatorio(i):
    n = rnd.randint(5, 9); V = [chr(65+j) for j in range(n)]
    arestas = set()
    for j in range(1, n):                       # arvore geradora (conexo)
        u = V[rnd.randrange(j)]; arestas.add(frozenset((u, V[j])))
    for _ in range(rnd.randint(1, n)):          # arestas extras (ciclos)
        u, v = rnd.sample(V, 2); arestas.add(frozenset((u, v)))
    arestas = [tuple(sorted(a)) for a in arestas]
    inicio, destino = V[0], V[-1]
    meio = V[1:-1]
    pistas = {}
    for p in ("AUT","SEQ"):
        if rnd.random() < 0.8 and meio: pistas[rnd.choice(meio)] = p
    req = {}
    if "AUT" in pistas.values(): req[destino] = "AUT"
    outros = [v for v in meio if v not in pistas]
    if "SEQ" in pistas.values() and outros and rnd.random() < 0.7: req[rnd.choice(outros)] = "SEQ"
    mec = {}; portas = {}
    if outros and rnd.random() < 0.5:
        a = rnd.choice(arestas); mv = rnd.choice(V)
        mec[mv] = "PAINEL"; portas[a] = "PAINEL"
    E0 = rnd.randint(2, 10)
    return Cenario(f"R{i}", V, arestas, inicio, destino, pistas=pistas, req_entrada=req,
                   portas_aresta=portas, mecanismos=mec, energia=E0, req_objetivo=())
def dfs_sem_energia(c):
    s0=c.inicial(); vis={c.config(s0)}
    def rec(s):
        if c.objetivo(s): return s
        for v,s2 in c.sucessores(s):
            if c.config(s2) in vis: continue
            vis.add(c.config(s2)); r=rec(s2)
            if r: return r
        return None
    return rec(s0)
stats = dict(cenarios=0, com_solucao=0, dfs_sem_energia_falhou=0, bf_conferidos=0)
for i in range(400):
    c = cenario_aleatorio(i)
    rb, _, _ = bfs(c); rbd, _, _ = bfs(c, True)
    rd, _, _ = dfs_rec(c); rdd, _, _ = dfs_rec(c, True); ri, _, _ = dfs_iter(c)
    stats["cenarios"] += 1
    tem = rb is not None
    assert (rbd is not None) == tem and (rd is not None) == tem and (rdd is not None) == tem and (ri is not None) == tem, c.nome
    if tem:
        stats["com_solucao"] += 1
        assert len(rb) == len(rbd), (c.nome, rb, rbd)           # dominancia preserva otimalidade da BFS
        for r in (rb, rbd, rd, rdd, ri): assert validar_rota(c, r)[0], (c.nome, r)
        assert ri == rd, c.nome                                   # DFS iterativa (marca ao desempilhar) == recursiva
        if c.energia <= 8:
            sols, _ = enumerar_rotas_validas(c, c.energia)
            assert min(len(s) for s in sols) == len(rb), (c.nome,)  # BFS = minimo da forca bruta
            stats["bf_conferidos"] += 1
        if dfs_sem_energia(c) is None: stats["dfs_sem_energia_falhou"] += 1
    else:
        sols, _ = enumerar_rotas_validas(c, c.energia) if c.energia <= 8 else ([], 0)
        assert not sols, c.nome
print(stats)
