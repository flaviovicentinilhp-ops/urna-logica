import sys
sys.path.insert(0, __file__.rsplit("/",1)[0])
from integra import *
def altura_bst(chaves):
    raiz=None; filhos={}
    H=0
    for k in chaves:
        if raiz is None: raiz=k; filhos[k]=[None,None]; H=1; continue
        n=raiz; d=1
        while True:
            d+=1
            i=0 if k<n else 1
            if filhos[n][i] is None: filhos[n][i]=k; filhos[k]=[None,None]; break
            n=filhos[n][i]
        H=max(H,d)
    return H
for nome,c in (("S1",S1),("S2",S2(8)),("S3",S3(14))):
    for alg in ("bfs","dfs"):
        ordem=(bfs(c) if alg=="bfs" else dfs_rec(c))[2]
        ks=[c.chave(s) for s in ordem]
        t=AVL(); [t.inserir(k) for k in ks]
        print(nome, alg, "n=",len(ks),"altura BST sem balanceamento=",altura_bst(ks),"altura AVL=",h(t.raiz))
