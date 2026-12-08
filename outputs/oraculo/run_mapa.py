import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from mapa import *

S1 = Cenario(
    "S1 prototipo PDF", "ABCDEF",
    [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "F"), ("E", "F")],
    "A", "F", pistas={"D": "AUT", "E": "SEQ"}, req_entrada={"F": "AUT"}, energia=6)

if __name__ == "__main__":
    if __name__=="__main__": relatorio(S1, Lmax=6, mostrar_ordem=True)
    for rota in ["ABDF", "ACDF", "ACEF", "ACEFDF", "ABDBDF", "AB", "ACEF"]:
        print("validar", rota, validar_rota(S1, list(rota))[:2])
    S1b = Cenario("S1 energia 2", "ABCDEF",
                  [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "F"), ("E", "F")],
                  "A", "F", pistas={"D": "AUT", "E": "SEQ"}, req_entrada={"F": "AUT"}, energia=2)
    print("S1 E0=2 BFS:", bfs(S1b)[0], "DFS:", dfs_rec(S1b)[0], "validar ABDF:", validar_rota(S1b, list("ABDF"))[:2])
    S1c = Cenario("S1 E0=3", "ABCDEF",
                  [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "F"), ("E", "F")],
                  "A", "F", pistas={"D": "AUT", "E": "SEQ"}, req_entrada={"F": "AUT"}, energia=3)
    print("S1 E0=3 BFS:", bfs(S1c)[0], bfs(S1c)[1], "DFS:", dfs_rec(S1c)[0], dfs_rec(S1c)[1])
