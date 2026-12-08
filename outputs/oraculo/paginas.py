"""Confere citacoes '§X[.Y][, ...] p. N' contra as paginas do PDF (ep.txt separado por \\f)."""
import re, sys
t = open(__file__.rsplit("/", 1)[0] + "/ep.txt", encoding="utf-8").read()
pags = t.split("\f")
inicio = {}
for i, p in enumerate(pags, 1):
    if i == 18:  # pagina 18 tem lista numerada 1..9 (nao sao secoes)
        p = p.split("16.1.", 1)[0] + "16.1. Estrutura"
    for s in re.findall(r"^\s*(\d{1,2}(?:\.\d{1,2})?)\.\s+\S", p, re.M):
        inicio.setdefault(s, i)
def chave(s): return tuple(int(x) for x in s.split("."))
ordem = sorted(inicio, key=chave)
def fim(s):
    # fim = pagina de inicio da proxima secao do mesmo nivel ou superior
    nivel = s.count(".")
    seguintes = [o for o in ordem if chave(o) > chave(s) and o.count(".") <= nivel
                 and not o.startswith(s + ".")]
    return inicio[seguintes[0]] if seguintes else len(pags)
erros = 0; total = 0
for nome in sys.argv[1:]:
    for ln, linha in enumerate(open(nome, encoding="utf-8"), 1):
        for m in re.finditer(r"§\s?(\d{1,2}(?:\.\d{1,2})?)[^§|;]{0,60}?\bp\.\s?(\d{1,2})(?:[–-](\d{1,2}))?", linha):
            s, p1 = m.group(1), int(m.group(2)); p2 = int(m.group(3) or p1)
            total += 1
            if s not in inicio:
                erros += 1; print(f"{nome}:{ln}: secao {s} nao encontrada no PDF: {m.group(0)}"); continue
            a, b = inicio[s], fim(s)
            if not (a <= p1 <= b and a <= p2 <= b):
                erros += 1; print(f"{nome}:{ln}: §{s} ocupa p. {a}–{b}, citado p. {p1}{'–'+str(p2) if p2!=p1 else ''}: {m.group(0)[:70]}")
print(f"citacoes conferidas: {total}  divergencias: {erros}")
