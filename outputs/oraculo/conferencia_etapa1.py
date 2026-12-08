"""Confere os casos centrais prometidos em outputs/analise-independente/*.md contra o oraculo."""
import sys, io, contextlib
sys.path.insert(0, __file__.rsplit("/", 1)[0])
with contextlib.redirect_stdout(io.StringIO()):
    from integra import *
    import fase2, ordenacao as O, dados
from avl import AVL as AVLR, h as hR
ok = 0
def chk(nome, obtido, esperado):
    global ok
    assert obtido == esperado, f"{nome}: obtido {obtido!r} esperado {esperado!r}"
    ok += 1
def m(met, *k): return tuple(met[x] for x in k)
# S1
r, met, ordem = bfs(S1)
chk("T-S1-09 rota", "-".join(r), "A-B-D-F")
chk("T-S1-09 met", m(met, "descobertos","expandidos","duplicados","max_fronteira"), (11,5,2,5))
chk("T-S1-09 ordem", " ".join(S1.fmt(s) for s in ordem),
    "(A,{},L0,k0,e6) (B,{},L0,k0,e5) (C,{},L0,k0,e5) (A,{},L0,k0,e4) (D,{AUT},L2,k0,e4) (E,{SEQ},L0,k0,e4) (B,{},L0,k0,e3) (C,{},L0,k0,e3) (B,{AUT},L2,k0,e3) (C,{AUT},L2,k0,e3) (F,{AUT},L2,k0,e3)")
r, met, ordem = dfs_rec(S1)
chk("T-S1-10 rota", "-".join(r), "A-B-A-B-D-F")
chk("T-S1-10 met", m(met, "descobertos","expandidos","duplicados","prof_max"), (16,15,5,6))
sols, _ = enumerar_rotas_validas(S1, 6)
chk("T-S1-11 n rotas", len(sols), 13)
chk("T-S1-04", validar_rota(S1, list("ACEF"))[:2], (False, "mov 3 (E->F): porta AUT@EF fechada (requer AUT)"))
for E0 in range(3, 9):
    c = Cenario("x", "ABCDEF", [("A","B"),("A","C"),("B","D"),("C","D"),("C","E"),("D","F"),("E","F")],
                "A","F", pistas={"D":"AUT","E":"SEQ"}, req_entrada={"F":"AUT"}, energia=E0)
    for alg in (bfs, dfs_rec):
        rr = alg(c)[0]; chk(f"T-S1-12 E0={E0}", validar_rota(c, rr)[0], True)
# S2
c = S2(8)
for alg, dom, rota, tri in ((bfs, False, "A-C-E-G-D-F", (36,21,12)), (dfs_rec, False, "A-B-A-C-E-C-G-D-F", (37,36,12)),
                            (bfs, True, "A-C-E-G-D-F", (17,12,10)), (dfs_rec, True, "A-C-E-C-G-D-F", (17,16,9))):
    rr, met, _ = alg(c, dom)
    chk(f"T-S2-06/07 {alg.__name__} {dom}", ("-".join(rr), m(met,"descobertos","expandidos","duplicados")), (rota, tri))
chk("T-S2-08", [espaco_alcancavel(S2(e)) for e in (5,6,8,10)], [(41,22),(63,29),(130,39),(201,39)])
chk("T-S2-09", bfs(S2(4))[0], None)
for rota, mov in (("AHF",2),("ACGDF",2),("ABDF",2)):
    chk(f"T-S2 armadilha {rota}", validar_rota(c, list(rota))[1].startswith(f"mov {mov} "), True)
for rota in ("ACEGDF","AHABDF"): chk(f"T-S2-05 {rota}", validar_rota(c, list(rota))[0], True)
# S3
c = S3(14)
rr, met, _ = bfs(c); chk("T-F5-04 bfs", ("-".join(rr), met["descobertos"], met["expandidos"]), ("A-C-E-C-J-I-J-K-L-G-D-F",1146,867))
rr, met, _ = dfs_rec(c); chk("T-F5-04 dfs", ("-".join(rr), met["descobertos"]), ("A-B-A-B-I-J-I-A-C-E-K-L-G-D-F",985))
rr, met, _ = bfs(c, True); chk("S3 bfs dom", (met["descobertos"], met["expandidos"]), (242,206))
rr, met, _ = dfs_rec(c, True); chk("S3 dfs dom", ("-".join(rr), met["descobertos"], met["expandidos"]), ("A-B-I-J-C-A-I-A-C-E-K-L-G-D-F",331,330))
chk("S3 alcancaveis", espaco_alcancavel(c), (2074,304))
chk("T-F5-05", validar_rota(c, list("AIJIJKLHABDF"))[0], True)
chk("T-F5-06", validar_rota(c, list("AIJIJKLHF"))[1], "mov 8 (H->F): porta AUT@FH fechada (requer AUT)")
# Fase 2
r = fase2.analisar(fase2.Q, fase2.T, 3)
chk("T-F2-08", (r["estados"], r["min_acoes"], r["becos"], r["sem_saida"]), (32,7,9,18))
chk("T-F2-08 n sol", fase2.contar_solucoes_minimas(fase2.Q, fase2.T, 3), (7,2))
# Ordenacao
base = O.embaralhar([dict(x) for x in dados.regs], 2026)
chk("T-REGV-05", [x["id"] for x in base], "VR-0026 VR-0014 VR-0061 VR-0072 VR-0033 VR-0052 VR-0019 VR-0081 VR-0045 VR-0038 VR-0090 VR-0007".split())
for crit, e in ((("zona",),5),(("zona","secao"),4),(("zona","timestamp"),1),(("timestamp","secao","zona"),2)):
    v = list(base); O.merge_sort(v, O.cmp_por(*crit), O.Cont()); chk(f"T-ORD-04/05 {crit}", O.primeiro_erro(v), e)
for alg in ("bubble","merge","quick"):
    v = list(base); O.ALGS[alg](v, O.cmp_por("zona","secao","timestamp"), O.Cont()); chk(f"T-ORD-03 {alg}", O.primeiro_erro(v), None)
    v = list(base)
    for campo in ("timestamp","secao","zona"): O.ALGS[alg](v, O.cmp_por(campo), O.Cont())
    chk(f"T-ORD-06/07 {alg}", O.primeiro_erro(v), {"bubble":None,"merge":None,"quick":2}[alg])
v = sorted(base, key=lambda r: tuple(r[k] for k in O.CAMPOS)); c0 = O.Cont(); O.bubble(v, O.cmp_por(*O.CAMPOS), c0)
# AVL
t = AVLR(); [t.inserir(x) for x in [10,20,30,40,50,25]]
chk("T-AVL-05", (t.log, t.raiz.k, hR(t.raiz)), ([("RR",10),("RR",30),("RL",20)], 30, 3))
chk("T-AVL-06", (t.buscar(25), t.buscar(35), t.teto(35), t.teto(51)), ((True,3),(False,2),40,None))
# AVL alimentada pela BFS S1
t = AVLR(); [t.inserir(S1.chave(s)) for s in bfs(S1)[2]]
chk("T-S1-13", (t.n, hR(t.raiz), list(t.rot.values())), (11, 4, [1,3,1,0]))
print(f"OK: {ok} verificacoes")
