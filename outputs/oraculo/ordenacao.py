import random, itertools, time

class Cont:
    def __init__(s): s.comp=0; s.mov=0

def bubble(a, cmp, c):
    n=len(a)
    for p in range(n-1):
        trocou=False
        for j in range(n-1-p):
            c.comp+=1
            if cmp(a[j], a[j+1]) > 0:          # estritamente maior -> estavel
                a[j], a[j+1] = a[j+1], a[j]; c.mov+=3; trocou=True
        if not trocou: break
    return a

def merge_sort(a, cmp, c):
    aux=[None]*len(a)
    def ms(lo, hi):
        if hi-lo < 1: return
        m=(lo+hi)//2; ms(lo,m); ms(m+1,hi)
        for k in range(lo,hi+1): aux[k]=a[k]; c.mov+=1
        i,j=lo,m+1
        for k in range(lo,hi+1):
            if i>m: a[k]=aux[j]; j+=1
            elif j>hi: a[k]=aux[i]; i+=1
            else:
                c.comp+=1
                if cmp(aux[i],aux[j]) <= 0: a[k]=aux[i]; i+=1   # <= -> estavel
                else: a[k]=aux[j]; j+=1
            c.mov+=1
    ms(0,len(a)-1); return a

def quick3(a, cmp, c):
    def troca(i,j):
        a[i],a[j]=a[j],a[i]; c.mov+=3
    def med3(lo,hi):
        m=(lo+hi)//2; x,y,z=a[lo],a[m],a[hi]
        c.comp+=1
        if cmp(x,y)>0: x,y=y,x
        c.comp+=1
        if cmp(y,z)>0:
            y,z=z,y
            c.comp+=1
            if cmp(x,y)>0: x,y=y,x
        return y
    def qs(lo,hi):
        while lo<hi:
            p=med3(lo,hi)
            lt,i,gt=lo,lo,hi
            while i<=gt:
                c.comp+=1; r=cmp(a[i],p)
                if r<0: troca(lt,i); lt+=1; i+=1
                elif r>0: troca(i,gt); gt-=1
                else: i+=1
            if lt-lo < hi-gt: qs(lo,lt-1); lo=gt+1
            else: qs(gt+1,hi); hi=lt-1
    qs(0,len(a)-1); return a

ALGS={"bubble":bubble,"merge":merge_sort,"quick":quick3}
CAMPOS=("zona","secao","timestamp","id")
def cmp_por(*campos):
    def f(x,y):
        kx=tuple(x[k] for k in campos); ky=tuple(y[k] for k in campos)
        return (kx>ky)-(kx<ky)
    return f

def embaralhar(v, seed):
    rng=random.Random(seed)
    for i in range(len(v)-1,0,-1):
        j=int(rng.random()*(i+1))   # so usa random(): sequencia garantida estavel pelo Python
        v[i],v[j]=v[j],v[i]
    return v

def gerar(n, seed, zonas=3, secoes=4):
    rng=random.Random(seed)
    regs=[]
    for i in range(n):
        z=1+int(rng.random()*zonas); s=1+int(rng.random()*secoes)
        hh=17+int(rng.random()*2); mm=int(rng.random()*60); ss=int(rng.random()*6)*10
        regs.append(dict(id=f"VR-{i+1:04d}", zona=f"{z:02d}", secao=f"{(z*10+s):03d}",
                         opcao=rng.choice(["11","24","37","42","58"]),
                         timestamp=f"{hh:02d}:{mm:02d}:{ss:02d}",
                         status=rng.choice(["PENDENTE","CONFERIDO","DIVERGENTE"])))
    return regs

def primeiro_erro(v, campos=("zona","secao","timestamp")):
    for i in range(len(v)-1):
        if tuple(v[i][k] for k in campos) > tuple(v[i+1][k] for k in campos):
            return i
    return None

if __name__=="__main__":
    # 1) as tres ordenacoes concordam com sorted() na chave total
    for seed in range(1,201):
        n=seed%40
        base=embaralhar(gerar(n, seed), seed)
        ref=sorted(base, key=lambda r: tuple(r[k] for k in CAMPOS))
        for nome,f in ALGS.items():
            v=list(base); f(v, cmp_por(*CAMPOS), Cont())
            assert v==ref, (nome, seed)
    print("OK: 3 algoritmos == referencia (chave total) em 200 sementes")
    # 2) LSD em passadas: estavel funciona; quick pode falhar
    falhas={k:0 for k in ALGS}; primeiro=None
    for seed in range(1,201):
        base=embaralhar(gerar(16, seed), seed)
        for nome,f in ALGS.items():
            v=list(base)
            for campo in ("timestamp","secao","zona"):
                f(v, cmp_por(campo), Cont())
            e=primeiro_erro(v)
            if e is not None:
                falhas[nome]+=1
                if nome=="quick" and primeiro is None: primeiro=(seed,e)
    print("LSD (timestamp->secao->zona) falhas em 200 sementes:", falhas, "primeira falha quick (seed, pos):", primeiro)
    # 3) so por zona falha? por (zona,secao)?
    base=embaralhar(gerar(12, 7), 7)
    for crit in [("zona",),("zona","secao"),("zona","secao","timestamp"),("timestamp",),("timestamp","secao","zona")]:
        v=list(base); merge_sort(v, cmp_por(*crit), Cont())
        print("criterio",crit,"primeiro erro:",primeiro_erro(v))
    # mesmos horarios em zonas diferentes?
    from collections import defaultdict
    d=defaultdict(set)
    for r in base: d[r["timestamp"]].add(r["zona"])
    print("horarios repetidos com zonas diferentes:", {t:z for t,z in d.items() if len(z)>1})
    # 4) contagens em tamanhos diferentes (casos: aleatorio, ordenado, inverso, muitos repetidos)
    for n in (100, 1000, 2000):
        base=embaralhar(gerar(n, 42), 42)
        casos={"aleatorio":base,
               "ordenado":sorted(base,key=lambda r: tuple(r[k] for k in CAMPOS)),
               "inverso":sorted(base,key=lambda r: tuple(r[k] for k in CAMPOS), reverse=True)}
        for caso,dados in casos.items():
            linha=[]
            for nome,f in ALGS.items():
                c=Cont(); v=list(dados); t=time.perf_counter(); f(v, cmp_por(*CAMPOS), c); dt=(time.perf_counter()-t)*1000
                linha.append(f"{nome}: C={c.comp} M={c.mov} {dt:.1f}ms")
            print(n, caso, " | ".join(linha))
    # 5) so por zona (3 valores distintos): quick 3-vias nao degenera
    base=embaralhar(gerar(5000, 3), 3)
    for nome in ("merge","quick"):
        c=Cont(); v=list(base); ALGS[nome](v, cmp_por("zona"), c); print("n=5000 chave=zona", nome, c.comp, c.mov)
