"""AVL de referencia (insercao + busca + teto) com registro de rotacoes. h(nulo)=0, h(folha)=1, fb=h(esq)-h(dir)."""
class No:
    __slots__ = ("k","v","e","d","h")
    def __init__(s, k, v=None): s.k, s.v, s.e, s.d, s.h = k, v, None, None, 1
def h(n): return n.h if n else 0
def fb(n): return h(n.e) - h(n.d) if n else 0
def atual(n): n.h = 1 + max(h(n.e), h(n.d))
def rot_dir(y):
    x = y.e; y.e = x.d; x.d = y; atual(y); atual(x); return x
def rot_esq(x):
    y = x.d; x.d = y.e; y.e = x; atual(x); atual(y); return y
class AVL:
    def __init__(s): s.raiz=None; s.n=0; s.rot={"LL(dir)":0,"RR(esq)":0,"LR(dupla)":0,"RL(dupla)":0}; s.log=[]
    def inserir(s, k, v=None):
        ins=[False]
        def rec(n):
            if n is None: ins[0]=True; return No(k, v)
            if k < n.k: n.e = rec(n.e)
            elif k > n.k: n.d = rec(n.d)
            else: return n
            atual(n); b = fb(n)
            if b > 1 and k < n.e.k: s.rot["LL(dir)"]+=1; s.log.append(("LL", n.k)); return rot_dir(n)
            if b < -1 and k > n.d.k: s.rot["RR(esq)"]+=1; s.log.append(("RR", n.k)); return rot_esq(n)
            if b > 1 and k > n.e.k: s.rot["LR(dupla)"]+=1; s.log.append(("LR", n.k)); n.e = rot_esq(n.e); return rot_dir(n)
            if b < -1 and k < n.d.k: s.rot["RL(dupla)"]+=1; s.log.append(("RL", n.k)); n.d = rot_dir(n.d); return rot_esq(n)
            return n
        s.raiz = rec(s.raiz)
        if ins[0]: s.n += 1
        return ins[0]
    def buscar(s, k):
        n=s.raiz; passos=0
        while n:
            passos+=1
            if k==n.k: return True, passos
            n = n.e if k < n.k else n.d
        return False, passos
    def teto(s, k):
        n=s.raiz; r=None
        while n:
            if n.k == k: return n.k
            if k < n.k: r=n.k; n=n.e
            else: n=n.d
        return r
    def em_ordem(s):
        out=[]
        def rec(n):
            if n: rec(n.e); out.append(n.k); rec(n.d)
        rec(s.raiz); return out
    def valida(s):
        def rec(n, lo, hi):
            if n is None: return 0
            assert (lo is None or n.k > lo) and (hi is None or n.k < hi), "ordem BST"
            he = rec(n.e, lo, n.k); hd = rec(n.d, n.k, hi)
            assert n.h == 1+max(he,hd), "altura"
            assert abs(he-hd) <= 1, "balanceamento"
            return n.h
        return rec(s.raiz, None, None)
    def desenho(s):
        linhas=[]
        def rec(n, pref):
            if n: rec(n.d, pref+"    "); linhas.append(f"{pref}{n.k} (h={n.h}, fb={fb(n):+d})"); rec(n.e, pref+"    ")
        rec(s.raiz, ""); return "\n".join(linhas)

if __name__ == "__main__":
    for nome, seq in [("LL",[30,20,10]),("RR",[10,20,30]),("LR",[30,10,20]),("RL",[10,30,20]),
                      ("classica",[10,20,30,40,50,25])]:
        t=AVL()
        for x in seq: t.inserir(x)
        t.valida()
        print(nome, seq, "->", t.log, "raiz", t.raiz.k, "em ordem", t.em_ordem(), "altura", h(t.raiz))
    t=AVL()
    for x in [10,20,30,40,50,25]: t.inserir(x)
    print(t.desenho())
    print("buscar 25:", t.buscar(25), "buscar 35:", t.buscar(35), "teto(35):", t.teto(35), "teto(51):", t.teto(51))
    print("duplicada 25 inserida?", t.inserir(25), "n =", t.n)
    # sequencia unica com os 4 tipos
    t=AVL(); seq=[50,40,30,10,20,60,80,70]
    for x in seq: t.inserir(x)
    t.valida(); print("4 tipos", seq, t.log, t.rot, "em ordem", t.em_ordem())
    print(t.desenho())
    # propriedade: insercoes aleatorias com semente
    import random, math
    rnd = random.Random(42)
    for n in (10, 100, 1000, 10000):
        t=AVL(); ks=list(range(n)); rnd.shuffle(ks)
        for x in ks: t.inserir(x)
        H=t.valida(); assert t.em_ordem()==sorted(ks)
        t2=AVL()
        for x in range(n): t2.inserir(x)
        H2=t2.valida()
        print(f"n={n}: altura aleat={H}, altura crescente={H2}, limite 1.44*log2(n+2)-0.328={1.4405*math.log2(n+2)-0.3277:.2f}, rot={sum(t.rot.values())}/{sum(t2.rot.values())}")
    # chaves de estado (tuplas): mesma posicao, pistas diferentes
    t=AVL()
    a=(3,0b01,0,0,4); b=(3,0b00,0,0,4)
    print("chaves distintas:", t.inserir(a), t.inserir(b), "| repetida:", t.inserir((3,0b01,0,0,4)))
    # dominancia por teto: existe (mesma config, e'>=e)?
    t.inserir((3,0b01,0,0,6))
    q=(3,0b01,0,0,5); c=t.teto(q)
    print("teto de", q, "=", c, "-> dominado?", c is not None and c[:4]==q[:4])
