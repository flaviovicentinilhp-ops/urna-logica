"""Referencias cruzadas: todo ID citado (REQ/SUG/AMB/DEC/RF/RNF/T-...) precisa estar definido.
Uso: python3 xref.py requirements.md design.md tasks.md [comparacao.md]
Definicao: linha de tabela '| ID |' (requirements) ou item '- ID (' (tasks).
Intervalos 'X-01…05' e 'X-01..05' sao expandidos; 'T-S2-*' exige ao menos um T-S2-."""
import re, sys
from collections import defaultdict
arquivos = sys.argv[1:]
txt = {a: open(a, encoding="utf-8").read() for a in arquivos}
ID = r"(?:REQ-[A-Z0-9]+-\d{2}|SUG-\d{2}|AMB-\d{2}|DEC-\d{2}|RF\d{2}|RNF-\d{2}|T-[A-Z0-9]+-\d{2})"
definidos = set()
for a, t in txt.items():
    for m in re.finditer(r"^\|\s*(" + ID + r")\s*\|", t, re.M): definidos.add(m.group(1))
    for m in re.finditer(r"^-\s+(" + ID + r")\s+\(", t, re.M): definidos.add(m.group(1))
    for m in re.finditer(r"\*\*(" + ID + r")\*\*\s*(?:\([^)]*\))?\s*:", t): definidos.add(m.group(1))   # **DEC-01**: ...
    for m in re.finditer(r"→\s*`(" + ID + r")`", t): definidos.add(m.group(1))            # ... → `REQ-COB-01`
# RF01..RF12 e RNF definidos pelo PDF (tabela de cobertura): aceitar se aparecem em linha de tabela
citados = defaultdict(set)
for a, t in txt.items():
    for m in re.finditer(r"(" + ID + r")(?:\s*(?:…|\.\.|–)\s*(\d{2}))?", t):
        base, fim = m.group(1), m.group(2)
        citados[base].add(a)
        if fim:
            pre, ini = base[:-2], int(base[-2:])
            for k in range(ini, int(fim) + 1): citados[f"{pre}{k:02d}"].add(a)
    for m in re.finditer(r"\b(T-[A-Z0-9]+)-\*", t):
        if not any(d.startswith(m.group(1) + "-") for d in definidos):
            print(f"curinga sem definicao: {m.group(0)} em {a}")
faltando = sorted(i for i in citados if i not in definidos and not i.startswith(("RF", "RNF")))
for i in faltando: print("citado e nao definido:", i, "em", sorted(citados[i]))
testes_def = sorted(d for d in definidos if d.startswith("T-"))
nao_usados = [d for d in testes_def if sum(txt[a].count(d) for a in arquivos) == 1
              and not any(re.search(re.escape(d[:-2]) + r"\d{2}\s*(?:…|\.\.)", txt[a]) for a in arquivos)]
print(f"definidos: {len(definidos)}  citados: {len(citados)}  faltando: {len(faltando)}")
print("testes definidos e nunca citados fora da definicao (informativo):", len(nao_usados))
