import sys
sys.path.insert(0, __file__.rsplit("/",1)[0])
from mapa import dfs_iter, dfs_rec
from mapa_final import bfs, dfs, S0
from avl import AVL, h
from bst import altura_bst
from run_mapa import S1
from run_s2 import S2
from run_s3 import S3
def stats(c, ordem):
    t = AVL()
    for s in ordem: t.inserir(c.chave(s))
    t.valida(); r = t.rot
    prim = r["LL(dir)"] + r["RR(esq)"] + 2*(r["LR(dupla)"] + r["RL(dupla)"])
    return len(ordem), h(t.raiz), r["LL(dir)"], r["RR(esq)"], r["LR(dupla)"], r["RL(dupla)"], prim, altura_bst([c.chave(s) for s in ordem])
for nome, c in (("S0", S0()), ("S1", S1), ("S2", S2(8)), ("S3", S3(14))):
    rb, mb, db, vb = bfs(c); rd, md, dd, vd = dfs(c)
    print(nome, "BFS", "-".join(rb), stats(c, db), "| DFS", "-".join(rd), stats(c, dd))
    # DFS iterativa (marca ao desempilhar, empilha ao contrario) x recursiva
    ri = dfs_iter(c)
    print("   dfs_iter rota:", "-".join(ri[0]) if ri[0] else None, "| mesma rota que a recursiva:", ri[0] == rd,
          "| ordem igual:", [c.chave(s) for s in ri[1]] == [c.chave(s) for s in vd])   # dfs_iter -> (rota, ordem, prof_max)
