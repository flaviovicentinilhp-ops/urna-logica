import sys
sys.path.insert(0, __file__.rsplit("/",1)[0])
from ordenacao import *

# Fase 1: 12 registros curados (secao repete entre zonas; horarios iguais em zonas diferentes)
F1 = [
 ("VR-0081","03","014","OPC-2","18:42:10","PENDENTE"),
 ("VR-0007","01","014","OPC-1","18:42:10","CONFERIDO"),
 ("VR-0033","02","009","OPC-3","17:15:00","DIVERGENTE"),
 ("VR-0052","01","009","OPC-2","17:58:30","PENDENTE"),
 ("VR-0014","03","009","OPC-4","17:15:00","CONFERIDO"),
 ("VR-0090","01","014","OPC-3","17:20:45","CONFERIDO"),
 ("VR-0061","02","014","OPC-1","18:05:00","PENDENTE"),
 ("VR-0045","03","014","OPC-5","17:40:20","DIVERGENTE"),
 ("VR-0026","02","009","OPC-2","18:30:00","CONFERIDO"),
 ("VR-0072","01","009","OPC-4","17:05:10","DIVERGENTE"),
 ("VR-0038","02","014","OPC-5","17:15:00","CONFERIDO"),
 ("VR-0019","03","009","OPC-1","18:42:10","PENDENTE"),
]
regs=[dict(id=a,zona=b,secao=c,opcao=d,timestamp=e,status=f) for a,b,c,d,e,f in F1]
ids=[r["id"] for r in regs]; assert len(set(ids))==len(ids)
from collections import defaultdict
d=defaultdict(set)
for r in regs: d[r["timestamp"]].add(r["zona"])
print("mesmo horario, zonas diferentes:", {t:sorted(z) for t,z in d.items() if len(z)>1})
for seed in (2026,):
    base=embaralhar(list(regs), seed)
    print("seed",seed,"embaralhado:", [r["id"] for r in base])
    for crit in [("zona",),("secao",),("timestamp",),("zona","secao"),("zona","timestamp"),("secao","timestamp"),
                 ("timestamp","secao","zona"),("zona","secao","timestamp")]:
        for alg in ("bubble","merge","quick"):
            v=list(base); c=Cont(); ALGS[alg](v, cmp_por(*crit), c)
            e=primeiro_erro(v)
            if alg=="merge" or e is None:
                print(f"  {alg:6s} {'+'.join(crit):26s} primeiro_erro={e} C={c.comp} M={c.mov}")
    v=list(base); merge_sort(v, cmp_por("zona","secao","timestamp"), Cont())
    print("ordem final (zona,secao,ts):"); [print("   ",r["id"],r["zona"],r["secao"],r["timestamp"],r["status"]) for r in v]
    # LSD
    for alg in ("bubble","merge","quick"):
        v=list(base)
        for campo in ("timestamp","secao","zona"): ALGS[alg](v, cmp_por(campo), Cont())
        print("  LSD", alg, "primeiro_erro=", primeiro_erro(v))
    # LSD na ordem errada (zona primeiro) com merge
    v=list(base)
    for campo in ("zona","secao","timestamp"): merge_sort(v, cmp_por(campo), Cont())
    print("  passadas na ordem errada (zona->secao->ts) merge primeiro_erro=", primeiro_erro(v))
    # mostrar o primeiro erro com zona so
    v=list(base); merge_sort(v, cmp_por("zona"), Cont()); e=primeiro_erro(v)
    print("  so zona: posicoes", e, e+1, ":", [(v[i]["id"],v[i]["zona"],v[i]["secao"],v[i]["timestamp"]) for i in (e,e+1)])

# Fase 5: lote curado
F5 = [
 ("VR-0107","01","011","OPC-3","17:41:30","DIVERGENTE"),  # E1 -> K
 ("VR-0112","01","012","OPC-1","17:05:00","DIVERGENTE"),  # E2 -> J
 ("VR-0103","01","013","OPC-4","17:20:10","DIVERGENTE"),  # E3 (secao fora do mapa)
 ("VR-0110","02","021","OPC-2","17:20:10","DIVERGENTE"),  # E4 -> I
 ("VR-0101","02","022","OPC-5","17:58:40","DIVERGENTE"),  # E5 (fora do mapa)
 ("VR-0105","03","031","OPC-1","18:02:50","DIVERGENTE"),  # E6 -> L
 ("VR-0109","01","011","OPC-2","17:12:00","CONFERIDO"),
 ("VR-0102","01","012","OPC-5","17:44:20","PENDENTE"),
 ("VR-0111","02","021","OPC-3","17:05:00","CONFERIDO"),
 ("VR-0104","03","031","OPC-4","17:30:30","PENDENTE"),
 ("VR-0108","03","032","OPC-2","18:10:00","CONFERIDO"),
 ("VR-0106","02","022","OPC-1","17:58:40","PENDENTE"),
]
lote=[dict(id=a,zona=b,secao=c,opcao=d,timestamp=e,status=f) for a,b,c,d,e,f in F5]
base=embaralhar(list(lote), 2042)
v=list(base); merge_sort(v, cmp_por("zona","secao","timestamp","id"), Cont())
ev=[r for r in v if r["status"]=="DIVERGENTE"]
rot={r["id"]:f"E{i+1}" for i,r in enumerate(ev)}
print("evidencias (ordem de auditoria):", [(rot[r["id"]],r["id"],r["zona"],r["secao"],r["timestamp"]) for r in ev])
HOSP={"011":"K","012":"J","021":"I","031":"L"}
cad=[r for r in ev if r["secao"] in HOSP]
merge_sort(cad, cmp_por("timestamp","id"), Cont())
print("cadeia (cronologica):", [rot[r["id"]] for r in cad], "locais:", [HOSP[r["secao"]] for r in cad],
      "arquivadas:", [rot[r["id"]] for r in ev if r["secao"] not in HOSP])
d=defaultdict(set)
for r in lote: d[r["timestamp"]].add(r["zona"])
print("lote: mesmo horario, zonas diferentes:", {t:sorted(z) for t,z in d.items() if len(z)>1})
