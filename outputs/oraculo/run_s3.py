import sys, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from mapa import *

ARESTAS_S2 = [("A","B"),("A","C"),("A","H"),("B","D"),("C","E"),("C","G"),("E","G"),("D","G"),("D","F"),("F","H")]
NOVAS = [("A","I"),("B","I"),("I","J"),("C","J"),("J","K"),("E","K"),("K","L"),("G","L"),("H","L")]
def S3(E0, cadeia=("E2","E4","E1","E6"), locais={"E2":"J","E4":"I","E1":"K","E6":"L"}):
    return Cenario(f"S3 auditoria final E0={E0}", "ABCDEFGHIJKL", ARESTAS_S2+NOVAS, "A", "F",
                   pistas={"D":"AUT","E":"SEQ"}, mecanismos={"H":"PAINEL"},
                   req_entrada={"F":"AUT","G":"SEQ"}, portas_aresta={("B","D"):"PAINEL"},
                   energia=E0, req_objetivo=("AUT",), cadeia=cadeia, locais_cadeia=locais)

if __name__ == "__main__":
    for E0 in (11, 12, 14, 18):
        c = S3(E0)
        t=time.perf_counter()
        relatorio(c)
        print(f"  ({(time.perf_counter()-t)*1000:.1f} ms)")
    c = S3(14)
    for rota in ["AIJIJKLHABDF", "AIJIJKLHF", "AIJKL", "AHF"]:
        print("validar", rota, validar_rota(c, list(rota))[:2])
    # arvore sem controle de visitados: nos por profundidade (crescimento)
    def nos_por_nivel(c, P):
        niv=[0]*(P+1)
        def rec(s,d):
            niv[d]+=1
            if d==P or c.objetivo(s): return
            for v,s2 in c.sucessores(s): rec(s2,d+1)
        rec(c.inicial(),0); return niv
    print("S3 arvore sem visitados, nos por nivel ate 9:", nos_por_nivel(S3(14), 9))
    print("S2 arvore sem visitados, nos por nivel ate 8:", nos_por_nivel(__import__('run_s2').S2(8) if False else S3(14), 0))
