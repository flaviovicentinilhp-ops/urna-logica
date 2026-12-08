"""Conferencia final da sintese (etapa 3).
Recalcula com os oraculos os numeros de referencia e confere que aparecem, iguais, nos documentos de
outputs/contexto-final; confere tambem os hashes dos arquivos congelados da etapa 1 e da analise anterior.
Os textos esperados sao montados a partir dos valores calculados: se o oraculo e o documento
divergirem, o texto nao e encontrado e a verificacao falha.
Uso: python3 conferencia_final.py"""
import sys, io, re, os, hashlib, contextlib, subprocess, time, unicodedata, ast
from collections import deque
V = os.path.dirname(os.path.abspath(__file__))                  # pasta do oraculo: outputs/oraculo
sys.path.insert(0, V)
RAIZ = os.path.dirname(os.path.dirname(V))                       # raiz do projeto
EXTERNA = "contexto-urna/"   # copia original da analise anterior
FINAL = RAIZ + "/outputs/contexto-final/"
with contextlib.redirect_stdout(io.StringIO()):
    from mapa import (Cenario, validar_rota, enumerar_rotas_validas, espaco_alcancavel, dfs_iter,
                      todos_caminhos_simples, bfs_simples, reconstruir)
    import mapa_final as MF
    from avl import AVL, h
    from bst import altura_bst
    from run_mapa import S1
    from run_s2 import S2
    from run_s3 import S3
    import ordenacao_final as OF
    import ordenacao as ORD
    import fase2_final as F2
    import dados as DD
    import propriedades_final as PF        # roda os 400 mapas uma vez (PF.st)

def norm(t):
    t = re.sub(r"(?<=\d)[   ](?=\d{3}(?!\d))", "", t)      # 1 444 -> 1444
    return re.sub(r"\s+", " ", t)
DOC = {n: norm(open(FINAL + n, encoding="utf-8").read())
       for n in ("requirements.md", "design.md", "tasks.md", "comparacao.md")}
RES = []
def ok(desc, cond): RES.append((desc, bool(cond)))
def tem(doc, s): ok(f"{doc}: «{s[:90]}»", norm(s) in DOC[doc])
def sem_acento(s): return "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
def rota(r): return "-".join(r) if r else None
def m4(m): return f"{m['descobertos']}/{m['visitados']}/{m['expandidos']}/{m['duplicados']}"
def fb(s):
    pos, P, L, k, e = s
    return f"({pos},{'∅' if not P else '{' + ','.join(sorted(P)) + '}'},e{e})"
def fd(s):
    pos, P, L, k, e = s
    return f"{pos}{e}" + (f"({','.join(sorted(P))})" if P else "")
def avl_stats(c, ordem):
    t = AVL()
    for s in ordem: t.inserir(c.chave(s))
    t.valida(); r = t.rot
    return dict(n=len(ordem), h=h(t.raiz), LL=r["LL(dir)"], RR=r["RR(esq)"], LR=r["LR(dupla)"], RL=r["RL(dupla)"],
                prim=r["LL(dir)"] + r["RR(esq)"] + 2 * (r["LR(dupla)"] + r["RL(dupla)"]),
                abb=altura_bst([c.chave(s) for s in ordem]), log=list(t.log))
def linha_avl(nome, a): return f"| {nome} | {a['n']} | {a['h']} | {a['LL']} | {a['RR']} | {a['LR']} | {a['RL']} | {a['prim']} | {a['abb']} |"
def bfs_descoberta(c):                      # variante antiga (teste do objetivo na descoberta)
    s0 = c.inicial(); vis = {c.chave(s0): (None, None)}; desc, exp = 1, 0
    F = deque([s0])
    while F:
        s = F.popleft(); exp += 1
        for v, s2 in c.sucessores(s):
            k = c.chave(s2)
            if k in vis: continue
            vis[k] = (s, v); desc += 1
            if c.objetivo(s2): return reconstruir(c, vis, s2), desc, exp
            F.append(s2)
    return None, desc, exp
def bfs_dup_log(c):
    s0 = c.inicial(); vis = {c.chave(s0)}; F = deque([s0]); log = []
    while F:
        s = F.popleft()
        if c.objetivo(s): return log
        for v, s2 in c.sucessores(s):
            if c.chave(s2) in vis: log.append((s, s2)); continue
            vis.add(c.chave(s2)); F.append(s2)
    return log
def bfs_so_posicao(c):
    s0 = c.inicial(); pai = {s0[0]: None}; F = deque([s0])
    while F:
        s = F.popleft()
        if c.objetivo(s):
            r, u = [], s[0]
            while u is not None: r.append(u); u = pai[u]
            return "-".join(reversed(r))
        for v, s2 in c.sucessores(s):
            if s2[0] in pai: continue
            pai[s2[0]] = s[0]; F.append(s2)
    return None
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
def estado(c, P, L, pos, k, e): return (pos, frozenset(P), frozenset(L), k, e)
def mover(c, rota_str):
    s = c.inicial()
    for v in rota_str[1:]:
        okm, msg = c.validar_mov(s, v); assert okm, (rota_str, v, msg); s = c.mover(s, v)
    return s

# ------------------------------------------------------------------ A. mapas
c0 = MF.S0(4)
rb, mb, db, vb = MF.bfs(c0); rd, md, dd, vd = MF.dfs(c0)
ok("S0 BFS e DFS acham A-B-D-B-F", rota(rb) == rota(rd) == "A-B-D-B-F")
tem("design.md", f"| BFS | {mb['descobertos']} | {mb['visitados']} | {mb['expandidos']} | {mb['duplicados']} | fronteira {mb['max_fronteira']} |")
tem("design.md", f"| DFS rec. | {md['descobertos']} | {md['visitados']} | {md['expandidos']} | {md['duplicados']} | prof {md['prof_max']} |")
o_bfs0 = " ".join(fb(s) for s in vb); o_dfs0 = " ".join(fd(s) for s in vd)
tem("design.md", f"Ordem de visita da BFS em S0: `{o_bfs0}`"); tem("tasks.md", f"ordem de visita `{o_bfs0}`")
tem("tasks.md", f"BFS: {m4(mb)} (descobertos/visitados/expandidos/duplicados), max_fronteira {mb['max_fronteira']}")
tem("tasks.md", f"DFS: {m4(md)}, prof_max {md['prof_max']}, ordem `{o_dfs0}`")
tem("tasks.md", f"portas `{c0.porta_ids}`; estado inicial `(A, ∅, ∅, 0, 4)`, chave `({','.join(map(str, c0.chave(c0.inicial())))})`")
okr, msg, _ = validar_rota(c0, list("ABF"))
ok("S0 A-B-F recusada no mov 2 pela porta AUT@BF", not okr and msg.startswith("mov 2") and "AUT@BF" in msg)
tem("tasks.md", 'recusada no movimento 2: "porta AUT@BF fechada (requer AUT)"')
r3b, m3b, _, _ = MF.bfs(MF.S0(3)); r3d, m3d, _, _ = MF.dfs(MF.S0(3))
ok("S0 E0=3 sem solucao", r3b is None and r3d is None)
tem("tasks.md", f"cada uma com {m3b['descobertos']} descobertos, {m3b['visitados']} visitados, {m3b['duplicados']} duplicados")
ok("S0 E0=3: DFS com os mesmos numeros", (m3d["descobertos"], m3d["visitados"], m3d["duplicados"]) == (m3b["descobertos"], m3b["visitados"], m3b["duplicados"]))
rbd, mbd, _, _ = MF.bfs(c0, True); rdd, mdd, _, _ = MF.dfs(c0, True)
ok("S0 dominancia mesmas rotas e numeros", rota(rbd) == rota(rdd) == "A-B-D-B-F" and m4(mbd) == m4(mdd))
tem("tasks.md", f"BFS e DFS → A-B-D-B-F com {m4(mbd)}; max_fronteira da BFS {mbd['max_fronteira']}")
ok("S0 so por posicao -> sem solucao; S1 so por posicao -> A-B-D-F", bfs_so_posicao(c0) is None and bfs_so_posicao(S1) == "A-B-D-F")
a0 = avl_stats(c0, db)
tem("design.md", linha_avl("S0 / BFS", a0))
ok("S0 AVL: log RR em (0,0,0,0,4) e depois LR em (2,1,1,0,2)", [(t, k) for t, k in a0["log"]] == [("RR", (0, 0, 0, 0, 4)), ("LR", (2, 1, 1, 0, 2))])
tem("tasks.md", f"{a0['n']} chaves, altura {a0['h']}, rotações RR 1 (na chave `(0,0,0,0,4)`) e LR 1 (na chave `(2,1,1,0,2)`), {a0['prim']} primitivas; árvore sem balanceamento com a mesma ordem: altura {a0['abb']}")
tem("tasks.md", "2 desbalanceamentos, o primeiro RR e o segundo LR")

# S1
rb, mb, db, vb = MF.bfs(S1); rd, md, dd, vd = MF.dfs(S1)
ok("S1 rotas", rota(rb) == "A-B-D-F" and rota(rd) == "A-B-A-B-D-F")
tem("design.md", f"| BFS | A-B-D-F | 3 | {mb['descobertos']} | {mb['visitados']} | {mb['expandidos']} | {mb['duplicados']} | fronteira {mb['max_fronteira']} |")
tem("design.md", f"| DFS rec. | A-B-A-B-D-F | 5 | {md['descobertos']} | {md['visitados']} | {md['expandidos']} | {md['duplicados']} | prof {md['prof_max']} |")
o_bfs1 = " ".join(fb(s) for s in vb)
tem("design.md", f"Ordem de visita da BFS em S1: `{o_bfs1}`"); tem("tasks.md", f"ordem de visita `{o_bfs1}`")
tem("tasks.md", f"descobertos {mb['descobertos']}, visitados {mb['visitados']}, expandidos {mb['expandidos']}, duplicados {mb['duplicados']}, max_fronteira {mb['max_fronteira']} (os {mb['descobertos'] - mb['visitados']} descobertos não visitados")
tem("tasks.md", f"descobertos {md['descobertos']}, visitados {md['visitados']}, expandidos {md['expandidos']}, duplicados {md['duplicados']}, prof_max {md['prof_max']}; ordem começa `{' '.join(fd(s) for s in vd[:8])}`")
log = bfs_dup_log(S1)
ok("S1: 2 primeiros duplicados vem de (C,∅,e5) e sao (A,∅,e4), (D,{AUT},e4)",
   [(fb(p), fb(q)) for p, q in log[:2]] == [("(C,∅,e5)", "(A,∅,e4)"), ("(C,∅,e5)", "(D,{AUT},e4)")] and len(log) == mb["duplicados"])
rd_old, desc_old, _ = bfs_descoberta(S1)
ok("S1: teste na descoberta daria a mesma rota com 11 descobertos", rd_old == rb and desc_old == mb["visitados"] == 11)
tem("design.md", f"(S1: {mb['descobertos']} descobertos e {mb['visitados']} visitados; com teste na descoberta seriam {desc_old} descobertos)")
rbd, mbd, _, _ = MF.bfs(S1, True); rdd, mdd, _, _ = MF.dfs(S1, True)
tem("tasks.md", f"BFS {rota(rbd)} com {m4(mbd)} e max_fronteira {mbd['max_fronteira']}; DFS {rota(rdd)} com {m4(mdd)}")
ab1, ad1 = avl_stats(S1, db), avl_stats(S1, dd)
tem("design.md", linha_avl("S1 / BFS", ab1)); tem("design.md", linha_avl("S1 / DFS", ad1))
tem("tasks.md", f"AVL final da BFS com {ab1['n']} chaves, altura {ab1['h']}, rotações LL {ab1['LL']}, RR {ab1['RR']}, LR {ab1['LR']}, RL {ab1['RL']} ({ab1['prim']} primitivas); da DFS com {ad1['n']} chaves, altura {ad1['h']}, LL {ad1['LL']}, RR {ad1['RR']}, LR {ad1['LR']}, RL {ad1['RL']} ({ad1['prim']} primitivas)")
ch, cf = espaco_alcancavel(S1)
tem("design.md", f"S1 (E0=6) {ch} chaves / {cf} configurações")
sols, _ = enumerar_rotas_validas(S1, 6); mins = sorted("-".join(s) for s in sols if len(s) == min(map(len, sols)))
ok("S1 forca bruta: 13 rotas; minimas A-B-D-F e A-C-D-F", len(sols) == 13 and mins == ["A-B-D-F", "A-C-D-F"])
tem("tasks.md", f"{len(sols)} rotas válidas; mínimas {mins[0]} e {mins[1]}")
tem("design.md", f"Rotas mínimas (força bruta sem visitados, até 6 movimentos): {mins[0]} e {mins[1]} (3 mov.)")
okr, msg, _ = validar_rota(S1, list("ACEF"))
ok("S1 A-C-E-F recusada no mov 3 (AUT@EF)", not okr and msg.startswith("mov 3") and "AUT@EF" in msg)
ok("S1 A-B-D-F, A-C-D-F, A-B-D-B-D-F aceitas", all(validar_rota(S1, list(r))[0] for r in ("ABDF", "ACDF", "ABDBDF")))
ok("S1 A-B termina fora do objetivo", validar_rota(S1, list("AB"))[1] == "rota termina fora do objetivo")
s = S1.inicial(); s1b = S1.mover(s, "B"); s1d = S1.mover(s1b, "D")
ok("S1 T-S1-02 estados", (s1b[0], set(s1b[1]), set(s1b[2]), s1b[3], s1b[4]) == ("B", set(), set(), 0, 5)
   and (s1d[0], set(s1d[1]), set(s1d[2]), s1d[3], s1d[4]) == ("D", {"AUT"}, {"AUT@DF", "AUT@EF"}, 0, 4))
ok("S1 T-S1-03 MOVER(F) a partir de A -> sem conexao", "conex" in sem_acento(S1.validar_mov(s, "F")[1]))
for E0 in range(2, 9):
    c = Cenario("S1", "ABCDEF", [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "F"), ("E", "F")],
                "A", "F", pistas={"D": "AUT", "E": "SEQ"}, req_entrada={"F": "AUT"}, energia=E0)
    rbE, rdE = MF.bfs(c)[0], MF.dfs(c)[0]
    if E0 == 2:
        okr, msg, _ = validar_rota(c, list("ABDF"))
        ok("S1 E0=2: sem solucao; A-B-D-F para por energia no mov 3", rbE is None and rdE is None and msg.startswith("mov 3") and "energia insuficiente" in msg)
    else:
        ok(f"S1 E0={E0}: rotas da BFS e DFS passam no replay", validar_rota(c, rbE)[0] and validar_rota(c, rdE)[0])
    if E0 == 3: ok("S1 E0=3: DFS acha A-B-D-F", rota(rdE) == "A-B-D-F")
    if E0 == 1: pass
c1 = Cenario("S1 E0=1", "ABCDEF", [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "F"), ("E", "F")],
             "A", "F", pistas={"D": "AUT", "E": "SEQ"}, req_entrada={"F": "AUT"}, energia=1)
sb = c1.mover(c1.inicial(), "B")
ok("T-MAP-02: S1 E0=1, A->B aceito e B->D recusado por energia", sb[4] == 0 and c1.validar_mov(sb, "D") == (False, "energia insuficiente"))
cm = Cenario("T-MAP-01", "AB", [("A", "B")], "A", "B", pistas={"B": "AUT"}, req_entrada={"B": "AUT"}, energia=3)
okm, msg = cm.validar_mov(cm.inicial(), "B")
ok("T-MAP-01: pista atras da porta -> recusa e sem solucao", not okm and msg == "porta AUT@AB fechada (requer AUT)" and MF.bfs(cm)[0] is None and MF.dfs(cm)[0] is None)
tem("tasks.md", 'recusado "porta AUT@AB fechada (requer AUT)"')
# T-MAP-03: movimentos recusados tambem faltam em sucessores
casos = [(c0, "AB", "F"), (S1, "ACE", "F"), (S2(8), "AH", "F"), (S2(8), "AC", "G"), (S2(8), "AB", "D"), (cm, "A", "B")]
ok("T-MAP-03: recusas nao aparecem em sucessores", all(v not in [x for x, _ in c.sucessores(mover(c, pre))] for c, pre, v in casos))
# T-F4-01/03/04 em S1
e_seq = estado(S1, {"SEQ"}, set(), "E", 0, 2); e_both = estado(S1, {"AUT", "SEQ"}, {"AUT@DF", "AUT@EF"}, "E", 0, 2)
ok("T-F4-01: sucessores [C] x [C,F] e chaves diferentes", [v for v, _ in S1.sucessores(e_seq)] == ["C"] and [v for v, _ in S1.sucessores(e_both)] == ["C", "F"] and S1.chave(e_seq) != S1.chave(e_both))
ok("T-F4-03: (D,{AUT},e4) por A-B-D e A-C-D tem a mesma chave", S1.chave(mover(S1, "ABD")) == S1.chave(mover(S1, "ACD")))
ok("T-F4-04: AUT antes de SEQ e SEQ antes de AUT -> mesma chave em C com e1", S1.chave(mover(S1, "ABDCEC")) == S1.chave(mover(S1, "ACECDC")))

# S2
c2 = S2(8)
rb, mb, db, vb = MF.bfs(c2); rd, md, dd, vd = MF.dfs(c2)
rbd, mbd, _, _ = MF.bfs(c2, True); rdd, mdd, _, _ = MF.dfs(c2, True)
for nome, r, m, n in (("BFS, exata", rb, mb, 5), ("DFS, exata", rd, md, 8), ("BFS, dominância", rbd, mbd, 5), ("DFS, dominância", rdd, mdd, 6)):
    ok(f"S2 {nome}: {n} movimentos", len(r) - 1 == n)
    tem("design.md", f"| {nome} | {rota(r)} | {n} | {m['descobertos']} | {m['visitados']} | {m['expandidos']} | {m['duplicados']} |")
tem("design.md", f"Fronteira máxima da BFS: {mb['max_fronteira']} (exata) e {mbd['max_fronteira']} (dominância); `prof_max` da DFS: {md['prof_max']} nas duas políticas")
ok("S2 prof_max igual nas duas politicas", md["prof_max"] == mdd["prof_max"])
tem("tasks.md", f"BFS {rota(rb)} com {m4(mb)} e max_fronteira {mb['max_fronteira']}; DFS {rota(rd)} com {m4(md)} e prof_max {md['prof_max']}")
tem("tasks.md", f"BFS {rota(rbd)} com {m4(mbd)} e max_fronteira {mbd['max_fronteira']}; DFS {rota(rdd)} com {m4(mdd)}")
esp = [espaco_alcancavel(S2(E)) for E in (5, 6, 8, 10)]
tem("design.md", f"S2 com E0 = 5, 6, 8, 10 → {', '.join(str(a) for a, _ in esp)} chaves ({', '.join(str(b) for _, b in esp)} configurações)")
tem("tasks.md", f"E0 = 5, 6, 8, 10 → {', '.join(str(a) for a, _ in esp)} chaves; {', '.join(str(b) for _, b in esp)} configurações")
ok("S2 E0=4 sem solucao", MF.bfs(S2(4))[0] is None and MF.dfs(S2(4))[0] is None)
ok("S2 8 vertices, 10 arestas", len(c2.vertices) == 8 and c2.n_arestas == 10)
cams = sorted("".join(x) for x in todos_caminhos_simples(c2, "A", "F"))
ok("S2 caminhos simples AHF, ABDF, ACGDF, ACEGDF", cams == sorted(["AHF", "ABDF", "ACGDF", "ACEGDF"]))
ok("S2 BFS no grafo puro = A-H-F", rota(bfs_simples(c2)[0]) == "A-H-F")
for r, mov, porta in (("AHF", 2, "AUT@FH"), ("ACGDF", 2, "SEQ@CG"), ("ABDF", 2, "PAINEL@BD")):
    okr, msg, _ = validar_rota(c2, list(r)); ok(f"S2 {r} recusada no mov {mov} ({porta})", not okr and msg.startswith(f"mov {mov}") and porta in msg)
ok("S2 A-C-E-G-D-F e A-H-A-B-D-F aceitas", validar_rota(c2, list("ACEGDF"))[0] and validar_rota(c2, list("AHABDF"))[0])
sols, _ = enumerar_rotas_validas(c2, 5); mins = sorted("-".join(s) for s in sols if len(s) == 6)
ok("S2 rotas minimas validas = A-C-E-G-D-F e A-H-A-B-D-F", mins == ["A-C-E-G-D-F", "A-H-A-B-D-F"])
tem("design.md", "Rotas mínimas válidas (força bruta): A-C-E-G-D-F e A-H-A-B-D-F")
ab2, ad2 = avl_stats(c2, db), avl_stats(c2, dd)
tem("design.md", linha_avl("S2 / BFS", ab2)); tem("design.md", linha_avl("S2 / DFS", ad2))
tem("tasks.md", f"AVL da BFS exata: {ab2['n']} chaves, altura {ab2['h']}, LL {ab2['LL']}, RR {ab2['RR']}, LR {ab2['LR']}, RL {ab2['RL']} ({ab2['prim']} primitivas), sem balanceamento {ab2['abb']}; da DFS exata: {ad2['n']} chaves, altura {ad2['h']}, LL {ad2['LL']}, RR {ad2['RR']}, LR {ad2['LR']}, RL {ad2['RL']} ({ad2['prim']} primitivas), sem balanceamento {ad2['abb']}")
ok("S2 visitados (retirar) = descobertos (descoberta) = 36", bfs_descoberta(c2)[1] == mb["visitados"] == 36 and bfs_descoberta(c2)[0] == rb)
# T-F4-02 e T-F4-05 em S2; invariantes I2/I3 e parte de I1
h1 = estado(c2, set(), {"PAINEL@BD"}, "H", 0, 1); h2 = estado(c2, {"AUT"}, {"AUT@DF", "AUT@FH", "PAINEL@BD"}, "H", 0, 1)
ok("T-F4-02: sucessores [A] x [A,F]", [v for v, _ in c2.sucessores(h1)] == ["A"] and [v for v, _ in c2.sucessores(h2)] == ["A", "F"])
p = [c2.inicial()]
for v in "BA": p.append(c2.mover(p[-1], v))
ok("T-F4-05: A->B->A em S2 e dominado (mesma configuracao com energia 8)", c2.config(p[2]) == c2.config(p[0]) and p[0][4] == 8 and p[2][4] == 6)
s0 = c2.inicial(); prof = {c2.chave(s0): 0}; F = deque([s0]); inv = True
while F:
    s = F.popleft()
    reqP = {d for d, (ar, req) in c2.portas.items() if req in s[1]}
    inv &= reqP <= set(s[2]) and s[4] == 8 - prof[c2.chave(s)]
    for v, s2 in c2.sucessores(s):
        inv &= s[1] <= s2[1] and s[2] <= s2[2] and s[3] <= s2[3]
        if c2.chave(s2) not in prof: prof[c2.chave(s2)] = prof[c2.chave(s)] + 1; F.append(s2)
ok("T-S2-10: I1 (parte por pistas), I2 e I3 em todos os estados alcancaveis de S2 (E0=8)", inv)

# S3
c3 = S3(14)
t0 = time.perf_counter(); rb, mb, db, vb = MF.bfs(c3); tb = time.perf_counter() - t0
t0 = time.perf_counter(); rd, md, dd, vd = MF.dfs(c3); td = time.perf_counter() - t0
rbd, mbd, _, _ = MF.bfs(c3, True); rdd, mdd, _, _ = MF.dfs(c3, True)
for nome, r, m, n in (("BFS, exata", rb, mb, 11), ("DFS, exata", rd, md, 14), ("BFS, dominância", rbd, mbd, 11), ("DFS, dominância", rdd, mdd, 14)):
    ok(f"S3 {nome}: {n} movimentos", len(r) - 1 == n)
    tem("design.md", f"| {nome} | {rota(r)} | {n} | {m['descobertos']} | {m['visitados']} | {m['expandidos']} | {m['duplicados']} |")
ch3, cf3 = espaco_alcancavel(c3)
tem("design.md", f"Fronteira máxima da BFS: {mb['max_fronteira']} (exata) e {mbd['max_fronteira']} (dominância); `prof_max` da DFS: {md['prof_max']}. Alcançáveis com E0 = 14: {ch3} chaves / {cf3} configurações")
ok("S3 prof_max igual nas duas politicas", md["prof_max"] == mdd["prof_max"])
tem("tasks.md", f"BFS {rota(rb)} (11 mov.) com {m4(mb)} e max_fronteira {mb['max_fronteira']}; DFS {rota(rd)} (14 mov.) com {m4(md)} e prof_max {md['prof_max']}")
tem("tasks.md", f"BFS {rota(rbd)} com {m4(mbd)} e max_fronteira {mbd['max_fronteira']}; DFS {rota(rdd)} com {m4(mdd)}; S3 tem {ch3} chaves e {cf3} configurações")
ok(f"S3: cada busca < 0,1 s no oraculo (BFS {tb*1000:.0f} ms, DFS {td*1000:.0f} ms)", tb < 0.1 and td < 0.1)
ab3, ad3 = avl_stats(c3, db), avl_stats(c3, dd)
tem("design.md", linha_avl("S3 / BFS", ab3)); tem("design.md", linha_avl("S3 / DFS", ad3))
tem("design.md", f"com as {ab3['n']} chaves descobertas pela BFS em S3, uma árvore de busca sem balanceamento chega à altura {ab3['abb']} e a AVL fica em {ab3['h']}")
r_old, desc_old, exp_old = bfs_descoberta(c3)
ok("S3: teste na descoberta (versao antiga) -> mesma rota, 1146 descobertos, 867 expandidos", r_old == rb and desc_old == mb["visitados"] == 1146 and exp_old == 867)
tem("design.md", f"(S1: 11; S2: 36; S3: {mb['visitados']})"); tem("design.md", f"a BFS até o objetivo descobre {mb['descobertos']} estados e visita {mb['visitados']}")
tem("comparacao.md", f"S3 {mb['descobertos']} e {mb['visitados']}"); tem("comparacao.md", f"(antes {desc_old} descobertos e {exp_old} expandidos)")
tem("comparacao.md", f"(S3: {ch3} chaves)")
ok("S3: A-I-J-I-J-K-L-H-A-B-D-F aceita com 11 mov.", validar_rota(c3, list("AIJIJKLHABDF"))[0] and len("AIJIJKLHABDF") - 1 == len(rb) - 1)
okr, msg, _ = validar_rota(c3, list("AIJIJKLHF")); ok("S3: A-I-J-I-J-K-L-H-F recusada no mov 8 (AUT@FH)", not okr and msg.startswith("mov 8") and "AUT@FH" in msg)
ok("S3: A-I-J-K-L termina fora do objetivo", validar_rota(c3, list("AIJKL"))[1] == "rota termina fora do objetivo")
okr, msg, _ = validar_rota(c3, list("ACECJIJKLHF")); ok("T-F5-13: A-C-E-C-J-I-J-K-L-H-F recusada no mov 10 (AUT@FH)", not okr and msg == "mov 10 (H->F): porta AUT@FH fechada (requer AUT)")
tem("tasks.md", '`A-C-E-C-J-I-J-K-L-H-F` → replay recusa no mov. 10 ("porta AUT@FH fechada (requer AUT)")')
sF = mover(c3, "AHABDF"); ok("T-F5-07: entrar em F com AUT e k=0 e aceito sem encerrar", sF[0] == "F" and "AUT" in sF[1] and sF[3] == 0 and not c3.objetivo(sF))
def nos_por_nivel(c, P):
    niv = [0] * (P + 1)
    def rec(s, d):
        niv[d] += 1
        if d == P or c.objetivo(s): return
        for v, s2 in c.sucessores(s): rec(s2, d + 1)
    rec(c.inicial(), 0); return niv
niv = nos_por_nivel(c3, 9)
tem("design.md", ", ".join(map(str, niv))); tem("tasks.md", ", ".join(map(str, niv)) + " nós nos níveis 0…9")
# DFS iterativa = recursiva (ordem e rota) em S0..S3
for nome, c in (("S0", c0), ("S1", S1), ("S2", c2), ("S3", c3)):
    rdr, _, _, vdr = MF.dfs(c); ri, oi, _ = dfs_iter(c)
    ok(f"{nome}: DFS iterativa (marca ao desempilhar) = recursiva", ri == rdr and [c.chave(x) for x in oi] == [c.chave(x) for x in vdr])
# T-F4-06
c46 = Cenario("F406", "ABCF", [("A", "B"), ("A", "C"), ("B", "C"), ("C", "F")], "A", "F", energia=2)
ok("T-F4-06: chave sem energia -> sem solucao; completas -> A-C-F",
   dfs_sem_energia(c46) is None and rota(MF.dfs(c46)[0]) == rota(MF.dfs(c46, True)[0]) == rota(MF.bfs(c46)[0]) == "A-C-F")
# T-F4-11: 400 mapas, em processo e em dois processos com PYTHONHASHSEED 0 e 1
st = PF.st
tem("design.md", f"conferido contra força bruta em {st['forca_bruta']} mapas")
tem("design.md", f"dos {st['com_solucao']} mapas solúveis, a DFS com chave sem energia perde a solução em {st['dfs_sem_energia_falhou']}")
tem("tasks.md", f"{st['com_solucao']} mapas com solução, {st['forca_bruta']} conferidos por força bruta, DFS com chave sem energia falhou em {st['dfs_sem_energia_falhou']} dos {st['com_solucao']}")
import random
rng = random.Random(12345); iguais = 0
for i in range(400):
    c = PF.cenario(rng, i); rdr, _, _, vdr = MF.dfs(c); ri, oi, _ = dfs_iter(c)
    iguais += ri == rdr and [c.chave(x) for x in oi] == [c.chave(x) for x in vdr]
ok("T-F4-11 (d): DFS iterativa = recursiva nos 400 mapas", iguais == 400)
for seed in ("0", "1"):
    out = subprocess.run([sys.executable, V + "/propriedades_final.py"], capture_output=True, text=True,
                         env=dict(os.environ, PYTHONHASHSEED=seed), cwd=V).stdout.strip().splitlines()[-1]
    ok(f"T-F4-11 com PYTHONHASHSEED={seed}: mesmos totais", ast.literal_eval(out) == st)

# ------------------------------------------------------------------ B. Fase 2
def enum_custodia(regra_guardar, cap):
    Q, T = F2.Q, F2.T; ini = (0, (), 0)
    def suc(s):
        i, p, j = s; esp = T[j] if j < len(T) else None; out = []
        if i < len(Q) and Q[i] == esp: out.append((i + 1, p, j + 1))
        if i < len(Q) and len(p) < cap and regra_guardar(Q[i], j): out.append((i + 1, p + (Q[i],), j))
        if p and p[-1] == esp: out.append((i, p[:-1], j + 1))
        if i < len(Q) and Q[i] not in T: out.append((i + 1, p, j))
        return out
    g = {}; dist = {ini: 0}; cont = {ini: 1}; F = deque([ini])
    while F:
        s = F.popleft(); g[s] = suc(s)
        for t in g[s]:
            if t not in dist: dist[t] = dist[s] + 1; cont[t] = cont[s]; F.append(t)
            elif dist[t] == dist[s] + 1: cont[t] += cont[s]
    vit = [s for s in g if s[0] == len(Q) and not s[1] and s[2] == len(T)]
    bom = set(vit); mudou = True
    while mudou:
        mudou = False
        for s, l in g.items():
            if s not in bom and any(t in bom for t in l): bom.add(s); mudou = True
    v = min(vit, key=lambda s: dist[s])
    return len(g), dist[v], cont[v], sum(1 for s in g if not g[s] and s not in vit), len(g) - len(bom)
for cap in (1, 2, 3, 6):
    n, mn, ns, sa, ss = enum_custodia(lambda x, j: True, cap)
    linha = f"| {cap} | {n} | {mn} | {ns} | {sa} | {ss} |" if cap != 3 else f"| **3** | **{n}** | **{mn}** | **{ns}** | **{sa}** | **{ss}** |"
    tem("design.md", linha)
    if cap == 3: tem("tasks.md", f"{n} estados alcançáveis, solução mínima com {mn} ações, {ns} soluções mínimas, {sa} estados sem ação válida, {ss} sem saída"); nI, ssI = n, ss
nA, mnA, nsA, saA, ssA = enum_custodia(lambda x, j: x in F2.T[j:], 99)
ok("regras de A: minimo 7 acoes e 2 solucoes minimas", (mnA, nsA) == (7, 2))
tem("design.md", f"{nA} estados alcançáveis, {ssA} deles sem saída, contra {nI} e {ssI} aqui")
tem("comparacao.md", f"Regras de A: {nA} estados alcançáveis, {ssA} sem saída; regras de I: {nI} e {ssI}")
tem("design.md", f"(18 de 32, contra {ssA} de {nA})")
vistos, testes = F2.enumerar()
ok("Fase 2: 32 estados e 40 pares aplicar+desfazer", len(vistos) == 32 and testes == 40)
tem("design.md", f"nos {len(vistos)} estados alcançáveis (C = 3) há {testes} pares"); tem("tasks.md", f"em cada um dos {testes} pares")
tem("comparacao.md", f"os {testes} pares (estado, ação) dos {len(vistos)} estados alcançáveis")
s = F2.Triagem()
ok("T-F2-01: recusas iniciais", s.validar("ACEITAR") == (False, "E1 nao e a proxima da cadeia (esperada: E2)")
   and not s.validar("ARQUIVAR")[0] and s.validar("RETIRAR") == (False, "pilha vazia"))
for seq, nome in ((("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR", "RETIRAR", "ACEITAR"), "T-F2-02"),
                  (("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR", "ARQUIVAR", "ACEITAR"), "T-F2-03")):
    s = F2.Triagem(); okk = all(s.aplicar(a)[0] for a in seq)
    ok(f"{nome}: vence com lista E2,E4,E1,E6 e arquivo E3,E5", okk and s.vitoria() and s.custodia == ["E2", "E4", "E1", "E6"] and s.arquivo == ["E3", "E5"])
s = F2.Triagem(); [s.aplicar(a) for a in ("GUARDAR", "ACEITAR", "GUARDAR")]
ok("T-F2-04: pilha [E1,E3] e recusa do RETIRAR", s.pilha == ["E1", "E3"] and s.validar("RETIRAR") == (False, "topo E3 nao e a esperada (E4)"))
tem("tasks.md", 'pilha [E1, E3]; `RETIRAR` recusado "topo E3 não é a esperada (E4)"')
s = F2.Triagem(); [s.aplicar("GUARDAR") for _ in range(3)]
ok("T-F2-05: pilha cheia", s.pilha == ["E1", "E2", "E3"] and s.validar("GUARDAR") == (False, "pilha temporaria cheia (capacidade 3)"))
s = F2.Triagem(); ini = s.foto(); [s.aplicar(a) for a in ("GUARDAR", "ACEITAR", "ARQUIVAR")]; [s.desfazer() for _ in range(3)]
ok("T-F2-06: tres desfazer -> estado inicial; 2 remover_fim e 3 devolucoes a frente", s.foto() == ini and not s.hist
   and s.cont["remocoes_lista"] == 2 and s.cont["reinsercoes_frente"] == 3 and s.desfazer() == (False, "nada a desfazer"))
s = F2.Triagem(); s.aplicar("GUARDAR"); s.desfazer(); ok("T-F2-10: guardar E1 e desfazer -> fila E1..E6", s.fila == F2.Q)
s = F2.Triagem(); [s.aplicar(a) for a in ("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR", "ARQUIVAR")]
s.desfazer(); a1 = (list(s.fila), list(s.arquivo)); s.desfazer(); a2 = (list(s.pilha), list(s.custodia))
okk = all(s.aplicar(a)[0] for a in ("RETIRAR", "ARQUIVAR", "ACEITAR"))
ok("T-F2-12: estados intermediarios, vitoria e contadores 8/2/1", a1 == (["E5", "E6"], ["E3"]) and a2 == (["E1"], ["E2", "E4"])
   and okk and s.vitoria() and s.cont == dict(insercoes_lista=8, remocoes_lista=2, reinsercoes_frente=1))
c_ = s.cont
tem("design.md", f"faz {c_['insercoes_lista']} inserções e {c_['remocoes_lista']} remoções nas listas (custódia e arquivo) e {c_['reinsercoes_frente']} devolução à frente da fila")
tem("tasks.md", f"{c_['insercoes_lista']} inserções e {c_['remocoes_lista']} remoções nas listas (custódia e arquivo), {c_['reinsercoes_frente']} devolução à frente da fila")

# ------------------------------------------------------------------ C. Fase 1 / ordenacao
regs = [dict(id=a, zona=b, secao=c, opcao=d, timestamp=e, status=f) for a, b, c, d, e, f in DD.F1]
for r in regs: tem("design.md", f"| {r['id']} | {r['zona']} | {r['secao']} | {r['opcao']} | {r['timestamp']} | {r['status']} |")
base = ORD.embaralhar(list(regs), 2026); emb = ", ".join(r["id"] for r in base)
tem("design.md", emb); tem("tasks.md", f"`embaralhar(registros, 2026)` → `{emb}`")
ok("embaralhar e reproduzivel", [r["id"] for r in ORD.embaralhar(list(regs), 2026)] == [r["id"] for r in base]
   and [r["id"] for r in ORD.embaralhar(list(regs), 2027)] != [r["id"] for r in base])
def pe(crit, alg=ORD.merge_sort):
    v = list(base); alg(v, ORD.cmp_por(*crit), ORD.Cont()); return ORD.primeiro_erro(v), v
e, v = pe(("zona",))
ok("so zona: erro em 5 com VR-0061 antes de VR-0033", e == 5 and (v[5]["id"], v[6]["id"]) == ("VR-0061", "VR-0033"))
tem("design.md", f"| `zona` | {e} (VR-0061 02/014 antes de VR-0033 02/009) |")
tem("tasks.md", f"`primeiro_erro` = {e}; mensagem cita VR-0061 (02/014) antes de VR-0033 (02/009)")
pes = {k: pe(k)[0] for k in (("secao",), ("timestamp",), ("zona", "secao"), ("zona", "timestamp"), ("timestamp", "secao", "zona"))}
for k, rot_ in ((("secao",), "`secao`"), (("timestamp",), "`timestamp`"), (("zona", "secao"), "`zona, secao`"), (("zona", "timestamp"), "`zona, timestamp`")):
    tem("design.md", f"| {rot_} | {pes[k]} |")
tem("design.md", f"| `timestamp, secao, zona` (prioridade invertida) | {pes[('timestamp', 'secao', 'zona')]} |")
tem("tasks.md", f"critérios `secao` → {pes[('secao',)]}; `timestamp` → {pes[('timestamp',)]}; `zona,secao` → {pes[('zona', 'secao')]}; `zona,timestamp` → {pes[('zona', 'timestamp')]}; `timestamp,secao,zona` → {pes[('timestamp', 'secao', 'zona')]}")
fins = {}
for nome, alg in (("bubble", ORD.bubble), ("merge", ORD.merge_sort), ("quick", OF.quick3c)):
    v = list(base); c = ORD.Cont(); alg(v, ORD.cmp_por("zona", "secao", "timestamp"), c); fins[nome] = (ORD.primeiro_erro(v), [r["id"] for r in v], c.comp, c.mov)
ok("chave de auditoria: os tres sem erro e mesma ordem", all(f[0] is None for f in fins.values()) and len({tuple(f[1]) for f in fins.values()}) == 1)
tem("design.md", "Ordem final correta: " + ", ".join(fins["merge"][1])); tem("tasks.md", "ordem final " + ", ".join(fins["merge"][1]))
tem("design.md", f"Bubble C={fins['bubble'][2]}, M={fins['bubble'][3]}; Merge C={fins['merge'][2]}, M={fins['merge'][3]}; Quick C={fins['quick'][2]}, M={fins['quick'][3]}")
tem("tasks.md", f"Bubble C = {fins['bubble'][2]}, M = {fins['bubble'][3]}; Merge C = {fins['merge'][2]}, M = {fins['merge'][3]}; Quick C = {fins['quick'][2]}, M = {fins['quick'][3]}")
lsd = {}
for nome, alg in (("bubble", ORD.bubble), ("merge", ORD.merge_sort), ("quick", OF.quick3c)):
    v = list(base)
    for campo in ("timestamp", "secao", "zona"): alg(v, ORD.cmp_por(campo), ORD.Cont())
    lsd[nome] = (ORD.primeiro_erro(v), v)
eq, vq = lsd["quick"]
ok("LSD: Bubble e Merge sem erro; Quick erra em 5 (VR-0061 antes de VR-0033)", lsd["bubble"][0] is None and lsd["merge"][0] is None
   and eq == 5 and (vq[5]["id"], vq[6]["id"]) == ("VR-0061", "VR-0033"))
tem("design.md", f"| Passadas `timestamp → secao → zona` com Quick | {eq} (VR-0061 antes de VR-0033) |")
v = list(base)
for campo in ("zona", "secao", "timestamp"): ORD.merge_sort(v, ORD.cmp_por(campo), ORD.Cont())
e_err = ORD.primeiro_erro(v)
tem("design.md", f"| Passadas na ordem errada `zona → secao → timestamp` (Merge) | {e_err} |")
tem("tasks.md", f"→ `primeiro_erro` = {eq} (VR-0061 antes de VR-0033); passadas na ordem errada `zona → secao → timestamp` com Merge → {e_err}")
falhas = {"bubble": 0, "merge": 0, "quick": 0}
for seed in range(1, 201):
    b = OF.gerar(16, seed)
    for nome, alg in (("bubble", ORD.bubble), ("merge", ORD.merge_sort), ("quick", OF.quick3c)):
        v = list(b)
        for campo in ("timestamp", "secao", "zona"): alg(v, ORD.cmp_por(campo), ORD.Cont())
        falhas[nome] += ORD.primeiro_erro(v) is not None
ok(f"LSD em 200 sementes: Quick falha em 200, Bubble e Merge em 0 ({falhas})", falhas == {"bubble": 0, "merge": 0, "quick": 200})
tem("tasks.md", f"as passadas com Quick falham em {falhas['quick']} e com Bubble/Merge em 0")
cmpn = lambda a, b: (a["k"] > b["k"]) - (a["k"] < b["k"])
def conta(alg, ks):
    a = [dict(k=k) for k in ks]; c = ORD.Cont(); alg(a, cmpn, c); assert [x["k"] for x in a] == sorted(ks); return c.comp, c.mov
bo, bi = conta(ORD.bubble, list(range(100))), conta(ORD.bubble, list(range(100, 0, -1)))
ok("Bubble n=100: ordenado (99,0); inverso (4950,14850)", bo == (99, 0) and bi == (4950, 14850))
tem("tasks.md", f"C = {bo[0]}, M = {bo[1]}; inversa com chaves distintas → C = {bi[0]}, M = {bi[1]}")
rnd = random.Random(7)
mm = {}
for n in (100, 1000, 2000):
    ks = list(range(n)); rnd.shuffle(ks); mm[n] = {conta(ORD.merge_sort, ks)[1], conta(ORD.merge_sort, list(range(n)))[1], conta(ORD.merge_sort, list(range(n, 0, -1)))[1]}
ok(f"Merge: M depende so de n ({mm})", all(len(x) == 1 for x in mm.values()))
M = {n: next(iter(x)) for n, x in mm.items()}
tem("design.md", f"(100 → {M[100]}; 1000 → {M[1000]}; 2000 → {M[2000]})")
tem("tasks.md", f"M = {M[100]} (n = 100), {M[1000]} (n = 1000), {M[2000]} (n = 2000)")
g = ORD.embaralhar(OF.gerar(5000, 3), 3)            # entrada do design §5.4 e de T-ORD-10
def conta_reg(alg, regs_, campos):
    a = list(regs_); c = ORD.Cont(); alg(a, ORD.cmp_por(*campos), c); assert ORD.primeiro_erro(a, campos) is None; return c.comp, c.mov
q5, m5 = conta_reg(OF.quick3c, g, ("zona",)), conta_reg(ORD.merge_sort, g, ("zona",))
tem("design.md", f"embaralhados com `embaralhar(v, 3)`, chave `zona`: Quick = {q5[0]} comparações e {q5[1]} movimentações; Merge = {m5[0]} comparações e {m5[1]} movimentações")
tem("tasks.md", f"sobre `embaralhar(gerar_registros(5000, 3), 3)` termina sem estourar recursão: C = {q5[0]}, M = {q5[1]}; Merge na mesma entrada: C = {m5[0]}, M = {m5[1]}")
tem("comparacao.md", f"T-ORD-10 passa a {q5[0]} × {m5[0]} comparações")
g_old = ORD.embaralhar(ORD.gerar(5000, 3), 3)       # mesma entrada na analise independente (gerador antigo)
q_old, m_old = conta_reg(ORD.quick3, g_old, ("zona",)), conta_reg(ORD.merge_sort, g_old, ("zona",))
tem("comparacao.md", f"(antes {q_old[0]} × {m_old[0]})")
pc, pm = conta(OF.quick3c, list(range(1000))), conta(ORD.quick3, list(range(1000)))
tem("comparacao.md", f"Em entrada já ordenada (n = 1000) ela fez {pm[0]} comparações contra {pc[0]}")
ca, ma = conta_reg(OF.quick3c, g, ("zona", "secao", "timestamp")), conta_reg(ORD.quick3, g, ("zona", "secao", "timestamp"))
cz, mz = conta_reg(OF.quick3c, g, ("zona",)), conta_reg(ORD.quick3, g, ("zona",))
tem("comparacao.md", f"{ma[0]} contra {ca[0]} comparações e {ma[1]} contra {ca[1]} movimentações; com a chave `zona`, empate")
ok(f"pivo: chave zona quase empata ({cz[0]} x {mz[0]}); auditoria -{100*(1-ma[0]/ca[0]):.1f}% comparacoes", abs(cz[0] - mz[0]) <= 10 and 0.05 <= 1 - ma[0] / ca[0] <= 0.09)
import random as _rr
for n in (1000, 5000):
    tc = tm = 0
    for sd in range(1, 21):
        ks = list(range(n)); _rr.Random(sd).shuffle(ks); tc += conta(OF.quick3c, ks)[0]; tm += conta(ORD.quick3, ks)[0]
    ok(f"pivo: permutacoes n={n}: mediana de tres faz cerca de 5% menos comparacoes ({tm/20:.0f} x {tc/20:.0f})", 0.04 <= 1 - tm / tc <= 0.06)
peq = {nome: (conta(alg, [2, 1]), conta(alg, [5] * 5), conta(alg, [1]), conta(alg, [])) for nome, alg in
       (("Bubble", ORD.bubble), ("Merge", ORD.merge_sort), ("Quick", OF.quick3c))}
tem("tasks.md", "`[2,1]` → " + "; ".join(f"{n} C = {peq[n][0][0]}, M = {peq[n][0][1]}" for n in ("Bubble", "Merge", "Quick")))
tem("tasks.md", "Cinco chaves iguais → " + "; ".join(f"{n} C = {peq[n][1][0]}, M = {peq[n][1][1]}" for n in ("Bubble", "Quick", "Merge")))
ok("um elemento e vazio -> 0 e 0 nos tres", all(p[2] == (0, 0) and p[3] == (0, 0) for p in peq.values()))
vr = [dict(id="VR-0004", zona="02", secao="001", timestamp="08:00:00"), dict(id="VR-0003", zona="01", secao="002", timestamp="08:00:00"),
      dict(id="VR-0002", zona="01", secao="001", timestamp="09:00:00"), dict(id="VR-0001", zona="01", secao="001", timestamp="08:00:00")]
okk = ORD.primeiro_erro(vr) == 0
for alg in (ORD.bubble, ORD.merge_sort, OF.quick3c):
    v = list(vr); alg(v, ORD.cmp_por("zona", "secao", "timestamp"), ORD.Cont()); okk &= [r["id"] for r in v] == ["VR-0001", "VR-0002", "VR-0003", "VR-0004"]
    v = vr + [dict(id="VR-0005", zona="01", secao="001", timestamp="08:00:00")]; alg(v, ORD.cmp_por(*ORD.CAMPOS), ORD.Cont())
    okk &= [r["id"] for r in v] == ["VR-0001", "VR-0005", "VR-0002", "VR-0003", "VR-0004"]
ok("T-ORD-11: casos VR da analise anterior", okk)
OPC = {o: f"OPC-{i + 1}" for i, o in enumerate(OF.OPCOES)}
reg3 = ", ".join(f"`{r['id']} {r['zona']} {r['secao']} {OPC[r['opcao']]} {r['timestamp']} {r['status']}`" for r in OF.gerar(3, 1))
tem("tasks.md", f"`gerar_registros(3, 1)` com o `Random` real → {reg3}")
import random as _random
_Orig = _random.Random
class SoRandom:                                   # gerador falso: so oferece random()
    def __init__(s, seed): s._r = _Orig(seed)
    def random(s): return s._r.random()
_random.Random = SoRandom
try:
    g1 = [r["id"] + r["timestamp"] for r in OF.gerar(50, 1)]; e1 = [r["id"] for r in ORD.embaralhar(list(regs), 1)]; so_random = True
except AttributeError:
    so_random = False
finally:
    _random.Random = _Orig
ok("T-REGV-06: gerar e embaralhar funcionam com gerador que so tem random() e dao o mesmo resultado",
   so_random and g1 == [r["id"] + r["timestamp"] for r in OF.gerar(50, 1)] and e1 == [r["id"] for r in ORD.embaralhar(list(regs), 1)])

# ------------------------------------------------------------------ D. AVL basica
for seq, tipo in (([30, 20, 10], "LL"), ([10, 20, 30], "RR"), ([30, 10, 20], "LR"), ([10, 30, 20], "RL")):
    t = AVL(); [t.inserir(x) for x in seq]
    ok(f"AVL {seq}: {tipo} na chave {seq[0]}, raiz 20, altura 2", [l[0] for l in t.log] == [tipo] and t.log[0][1] == seq[0] and t.raiz.k == 20 and h(t.raiz) == 2)
t = AVL(); [t.inserir(x) for x in [10, 20, 30, 40, 50, 25]]
ok("AVL classica: RR(10), RR(30), RL(20); raiz 30; altura 3", t.log == [("RR", 10), ("RR", 30), ("RL", 20)] and t.raiz.k == 30 and h(t.raiz) == 3
   and (t.raiz.e.k, t.raiz.e.e.k, t.raiz.e.d.k, t.raiz.d.k, t.raiz.d.d.k) == (20, 10, 25, 40, 50) and t.raiz.d.e is None)
ok("AVL classica: buscar(25)=3 passos; buscar(35) falha em 2; teto(35)=40; teto(51)=None; duplicata recusada",
   t.buscar(25) == (True, 3) and t.buscar(35) == (False, 2) and t.teto(35) == 40 and t.teto(51) is None and t.inserir(25) is False and t.n == 6)
t = AVL(); [t.inserir(x) for x in range(10000)]; ok("AVL 0..9999 crescente: altura 14", h(t.raiz) == 14)
tem("design.md", "Inserir 0…9999 em ordem crescente dá altura 14")

# ------------------------------------------------------------------ E. Fase 5
ev = DD.ev; rot_ = DD.rot
ids_E = [r["id"] for r in ev]
tem("tasks.md", "E1…E6 = " + ", ".join(ids_E))
cad = [rot_[r["id"]] for r in DD.cad]; loc = [DD.HOSP[r["secao"]] for r in DD.cad]; arq = [rot_[r["id"]] for r in ev if r["secao"] not in DD.HOSP]
ok("Fase 5: cadeia [E2,E4,E1,E6], locais [J,I,K,L], arquivadas E3,E5", cad == ["E2", "E4", "E1", "E6"] and loc == ["J", "I", "K", "L"] and arq == ["E3", "E5"])
tem("design.md", f"`T = [{', '.join(cad)}]`, locais `[{', '.join(loc)}]`, arquivadas `{', '.join(arq)}`")
tem("tasks.md", f"cadeia derivada = `[{', '.join(cad)}]`, locais `[{', '.join(loc)}]`, arquivadas {', '.join(arq)}")
for r in ev:
    tem("design.md", f"| {r['id']} | {r['zona']} | {r['secao']} | {r['timestamp']} | DIVERGENTE | {rot_[r['id']]}")
ok("Fase 5: cadeia do S3 = cadeia derivada", list(c3.cadeia) == cad and [c3.locais_cadeia[x] for x in cad] == loc)

# ------------------------------------------------------------------ F. analise anterior (oraculo de A)
import previa as PV
fora = []
for E in (8, 20, 50):
    m = PV.base(E); stA = m.aplicar(m.inicial(), "B"); vis = {stA}; F = deque([stA]); alc = False
    while F:
        x = F.popleft()
        if m.objetivo(x): alc = True; break
        for v_, x2 in m.sucessores(x):
            if x2 not in vis: vis.add(x2); F.append(x2)
    fora.append(alc)
ok("A: depois de A->B, F inalcancavel com E0 = 8, 20, 50", fora == [False, False, False])
tem("comparacao.md", "F fica inalcançável com E0 = 8, 20 ou 50")
m = PV.base(8); x = m.inicial(); vistos_ = [x]; ex = dom = 0
for v_ in "CEBDBDB":
    assert m.validar(x, v_)[0]; x = m.aplicar(x, v_)
    ex += x in vistos_; dom += any(t[0] == x[0] and t[1] == x[1] and t[2] >= x[2] for t in vistos_); vistos_.append(x)
tem("comparacao.md", f"{ex} repetições exatas, {dom} configurações dominadas")
ok("A: base BFS ACEBDBOF e DFS ACEBDBOPF; 2 rotas validas", PV.bfs(PV.base(8))[0] == "ACEBDBOF" and PV.dfs(PV.base(8))[0] == "ACEBDBOPF"
   and len(PV.todas_rotas(PV.base(8))) == 2)
rs = PV.todas_rotas(PV.ampliado(12)); mins_A = sorted(r for r in rs if len(r) == min(map(len, rs)))
ok("A: ampliado BFS ACEBDBOQRPF, DFS ACEBDBDBOQRPF, minimas ACEBDBOQROF e ACEBDBOQRPF",
   PV.bfs(PV.ampliado(12))[0] == "ACEBDBOQRPF" and PV.dfs(PV.ampliado(12))[0] == "ACEBDBDBOQRPF" and mins_A == ["ACEBDBOQROF", "ACEBDBOQRPF"])
ok("A: base E0=6 e ampliado E0=9 inalcancaveis", all(f(m)[0] is None for f in (PV.bfs, PV.dfs) for m in (PV.base(6), PV.ampliado(9))))
ok("A: marcacao so por posicao torna o mapa-base insoluvel", PV.bfs(PV.base(8), chave=lambda st: st[0])[0] is None)
ok("A: micro E0=4 -> ABDBF (BFS e DFS); E0=3 -> inalcancavel", PV.bfs(PV.micro(4))[0] == PV.dfs(PV.micro(4))[0] == "ABDBF" and PV.bfs(PV.micro(3))[0] is None)
rbA, rdA = PV.bfs(PV.diamante()), PV.dfs(PV.diamante())
ok("A: diamante BFS A,B,C,D; DFS A,B,D,C; 1 duplicado", rbA[2] == list("ABCD") and rdA[2] == list("ABDC") and rbA[1]["duplicados"] == rdA[1]["duplicados"] == 1)

# ------------------------------------------------------------------ F2. grafos pequenos (estado = vertice)
def caminho(pai, d):
    r = []
    while d is not None: r.append(d); d = pai[d]
    return "-".join(reversed(r))
def g_bfs(adj, ini, dest):
    pai = {ini: None}; F = deque([ini]); ordem = []; dup = 0
    while F:
        u = F.popleft(); ordem.append(u)
        if u == dest: return ordem, caminho(pai, u), dup, pai
        for v in adj.get(u, []):
            if v in pai: dup += 1; continue
            pai[v] = u; F.append(v)
    return ordem, None, dup, pai
def g_dfs(adj, ini, dest):
    pai = {ini: None}; ordem = []; dup = [0]
    def rec(u):
        ordem.append(u)
        if u == dest: return True
        for v in adj.get(u, []):
            if v in pai: dup[0] += 1; continue
            pai[v] = u
            if rec(v): return True
        return False
    return ordem, (caminho(pai, dest) if rec(ini) else None), dup[0], pai
def g_iter(adj, ini, marca_ao_empilhar):
    marc = {ini} if marca_ao_empilhar else set(); P = [ini]; ordem = []
    while P:
        u = P.pop()
        if not marca_ao_empilhar:
            if u in marc: continue
            marc.add(u)
        ordem.append(u)
        for v in reversed(adj.get(u, [])):
            if v not in marc:
                if marca_ao_empilhar: marc.add(v)
                P.append(v)
    return ordem
G5 = {"A": ["B", "C"], "B": ["A", "C", "D"], "C": ["A", "B", "E"], "D": ["B"], "E": ["C"], "Z": []}
o, cam, _, _ = g_bfs(G5, "A", "E"); ok("T-GRA-03: BFS A,B,C,D,E e caminho A-C-E", o == list("ABCDE") and cam == "A-C-E")
o, _, _, pai = g_dfs(G5, "A", "Z"); _, cam, _, _ = g_dfs(G5, "A", "E")
ok("T-GRA-04: DFS A,B,C,E,D; caminho A-B-C-E; pais", o == list("ABCED") and cam == "A-B-C-E" and (pai["B"], pai["C"], pai["E"], pai["D"]) == ("A", "B", "C", "B"))
ok("T-GRA-05: marca ao empilhar visita A,B,D,C,E; ao desempilhar A,B,C,E,D", g_iter(G5, "A", True) == list("ABDCE") and g_iter(G5, "A", False) == list("ABCED"))
ok("T-GRA-06: destino isolado -> sem solucao depois de A..E", g_bfs(G5, "A", "Z")[1] is None and g_bfs(G5, "A", "Z")[0] == list("ABCDE") and g_dfs(G5, "A", "Z")[1] is None)
GP = {"A": ["B", "C"], "B": ["A", "F"], "C": ["A", "D"], "D": ["C", "F"], "F": ["B", "D"]}
W = {("A", "B"): 1, ("B", "F"): 10, ("A", "C"): 1, ("C", "D"): 1, ("D", "F"): 1}
custo = lambda r: sum(W.get((a, b), W.get((b, a))) for a, b in zip(r.split("-"), r.split("-")[1:]))
cam = g_bfs(GP, "A", "F")[1]; ok("T-GRA-07: BFS A-B-F custa 11; A-C-D-F custa 3", cam == "A-B-F" and custo(cam) == 11 and custo("A-C-D-F") == 3)
DI = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
ob, _, db_, pb = g_bfs(DI, "A", "Z"); od, _, dd_, pd = g_dfs(DI, "A", "Z")
ok("T-GRA-08: diamante dirigido BFS A,B,C,D; DFS A,B,D,C; pai de D = B; 1 duplicado; caminho A-B-D",
   ob == list("ABCD") and od == list("ABDC") and pb["D"] == pd["D"] == "B" and db_ == dd_ == 1 and g_bfs(DI, "A", "D")[1] == "A-B-D")

# ------------------------------------------------------------------ G. hashes
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
snap = {}
for linha in open(V + "/snapshot-etapa1/SHA256SUMS").read().splitlines():
    hh, nome = linha.split(); snap[nome] = hh
for nome in ("requirements.md", "design.md", "tasks.md"):
    atual = sha(RAIZ + "/outputs/analise-independente/" + nome)
    ok(f"etapa 1 congelada: {nome} igual ao snapshot", atual == snap[nome])
    tem("comparacao.md", f"`{nome}` {atual[:8]}…{atual[-4:]}")
    a1_ = sha(RAIZ + "/contexto-urna/" + nome)
    if os.path.exists(EXTERNA + nome):
        ok(f"analise anterior: {nome} igual nas duas copias", a1_ == sha(EXTERNA + nome))
    else:
        print(f"aviso: {EXTERNA + nome} nao encontrado; comparacao entre as duas copias pulada")
    tem("comparacao.md", f"`{nome}` {a1_[:8]}…{a1_[-4:]}")

# ------------------------------------------------------------------ relatorio
falhas_ = [d for d, r in RES if not r]
for d in falhas_: print("FALHA:", d)
print(f"verificacoes: {len(RES)}  ok: {len(RES) - len(falhas_)}  falhas: {len(falhas_)}")
