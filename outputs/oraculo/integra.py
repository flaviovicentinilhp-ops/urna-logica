import sys
sys.path.insert(0, __file__.rsplit("/",1)[0])
from mapa import *
from avl import AVL, h
from run_mapa import S1
from run_s2 import S2
from run_s3 import S3

def avl_da_busca(c, alg="bfs", dom=False):
    r, met, ordem = (bfs(c, dom) if alg=="bfs" else dfs_rec(c, dom))
    t = AVL()
    for s in ordem: t.inserir(c.chave(s))
    t.valida()
    return r, len(ordem), h(t.raiz), dict(t.rot)

for nome, c in (("S1 E0=6", S1), ("S2 E0=8", S2(8)), ("S3 E0=14", S3(14))):
    for alg in ("bfs","dfs"):
        r, n, H, rot = avl_da_busca(c, alg)
        print(f"{nome} {alg}: rota={'-'.join(r)} chaves={n} altura_AVL={H} rotacoes={rot}")
c=S1
print("S1 chaves BFS:", [c.chave(s) for s in bfs(c)[2]])
c2=S2(8)
print("S2 BFS ordem (primeiros 12):", " ".join(c2.fmt(s) for s in bfs(c2)[2][:12]))
print("S2 DFS ordem (primeiros 12):", " ".join(c2.fmt(s) for s in dfs_rec(c2)[2][:12]))
print("S2 portas:", c2.porta_ids, "pistas:", c2.ids_pistas)
s0=c2.inicial(); print("S2 inicial:", c2.fmt(s0), c2.chave(s0))
# par 8.2 em S2: (H, {AUT}) vs (H, {}) mesma energia?
from collections import deque
def alcancaveis(c):
    s0=c.inicial(); vis={c.chave(s0):s0}; F=deque([s0])
    while F:
        s=F.popleft()
        for v,s2 in c.sucessores(s):
            k=c.chave(s2)
            if k not in vis: vis[k]=s2; F.append(s2)
    return list(vis.values())
est=alcancaveis(c2)
H=[s for s in est if s[0]=="H"]
for s in sorted(H, key=lambda s:(-s[4], sorted(s[1]))): print("  H:", c2.fmt(s), "movimentos validos:", [v for v,_ in c2.sucessores(s)])
E1=[s for s in alcancaveis(S1) if s[0]=="E"]
for s in sorted(E1, key=lambda s:(-s[4], sorted(s[1]))): print("  S1 E:", S1.fmt(s), "->", [v for v,_ in S1.sucessores(s)])
