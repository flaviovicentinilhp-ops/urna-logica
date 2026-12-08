import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from mapa import *

def S2(E0):
    return Cenario(
        f"S2 final E0={E0}", "ABCDEFGH",
        [("A","B"),("A","C"),("A","H"),("B","D"),("C","E"),("C","G"),("E","G"),("D","G"),("D","F"),("F","H")],
        "A", "F", pistas={"D":"AUT","E":"SEQ"}, mecanismos={"H":"PAINEL"},
        req_entrada={"F":"AUT","G":"SEQ"}, portas_aresta={("B","D"):"PAINEL"}, energia=E0)

if __name__ == "__main__":
    for E0 in (5, 6, 8, 10):
        relatorio(S2(E0), Lmax=(6 if E0<=6 else None))
    c = S2(8)
    for rota in ["AHF","ACGDF","ABDF","ACEGDF","AHABDF","ACEGDF"]:
        print("validar", rota, validar_rota(c, list(rota))[:2])
    print("caminhos simples A->F:", sorted(["".join(p) for p in todos_caminhos_simples(c,"A","F")], key=lambda x:(len(x),x)))
