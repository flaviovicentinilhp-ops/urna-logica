"""T-F4-11 reproduzivel: gerador usa so rng.random() e listas ordenadas (sem iterar set/dict).
Propriedades conferidas com as buscas da sintese (mapa_final)."""
import sys, random
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from mapa import Cenario, validar_rota, enumerar_rotas_validas
import mapa_final as MF
def cenario(rng, i):
    u = rng.random; ri = lambda a, b: a + int(u() * (b - a + 1))     # inteiro em [a, b]
    n = ri(5, 9); V = [chr(65 + j) for j in range(n)]
    arestas = []
    for j in range(1, n):                                            # arvore geradora
        a = tuple(sorted((V[int(u() * j)], V[j])))
        if a not in arestas: arestas.append(a)
    for _ in range(ri(1, n)):                                        # arestas extras
        x = V[int(u() * n)]; y = V[int(u() * n)]
        a = tuple(sorted((x, y)))
        if x != y and a not in arestas: arestas.append(a)
    arestas.sort()
    meio = V[1:-1]; pistas = {}
    for p in ("AUT", "SEQ"):
        if u() < 0.8: pistas[meio[int(u() * len(meio))]] = p
    req = {}
    if "AUT" in pistas.values(): req[V[-1]] = "AUT"
    outros = [v for v in meio if v not in pistas]
    if "SEQ" in pistas.values() and outros and u() < 0.7: req[outros[int(u() * len(outros))]] = "SEQ"
    mec, portas = {}, {}
    if outros and u() < 0.5:
        portas[arestas[int(u() * len(arestas))]] = "PAINEL"; mec[V[int(u() * n)]] = "PAINEL"
    return Cenario(f"R{i}", V, arestas, V[0], V[-1], pistas=pistas, req_entrada=req,
                   portas_aresta=portas, mecanismos=mec, energia=ri(2, 10))
def dfs_sem_energia(c):
    s0 = c.inicial(); vis = {c.config(s0)}
    def rec(s):
        if c.objetivo(s): return s
        for v, s2 in c.sucessores(s):
            if c.config(s2) in vis: continue
            vis.add(c.config(s2)); r = rec(s2)
            if r: return r
        return None
    return rec(s0)
rng = random.Random(12345); st = dict(mapas=0, com_solucao=0, forca_bruta=0, dfs_sem_energia_falhou=0)
for i in range(400):
    c = cenario(rng, i); st["mapas"] += 1
    rb = MF.bfs(c)[0]; rbd = MF.bfs(c, True)[0]; rd = MF.dfs(c)[0]; rdd = MF.dfs(c, True)[0]
    tem = rb is not None
    assert all((r is not None) == tem for r in (rbd, rd, rdd)), c.nome
    if tem:
        st["com_solucao"] += 1; assert len(rbd) == len(rb)
        for r in (rb, rbd, rd, rdd): assert validar_rota(c, r)[0]
        if c.energia <= 8:
            sols, _ = enumerar_rotas_validas(c, c.energia); st["forca_bruta"] += 1
            assert min(len(s) for s in sols) == len(rb)
        if dfs_sem_energia(c) is None: st["dfs_sem_energia_falhou"] += 1
    elif c.energia <= 8:
        assert not enumerar_rotas_validas(c, c.energia)[0]
print(st)
