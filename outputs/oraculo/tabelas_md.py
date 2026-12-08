"""Confere que toda linha de tabela markdown tem o mesmo numero de celulas do cabecalho."""
import re, sys
def celulas(linha):
    # ignora barras dentro de `codigo`
    s = re.sub(r"`[^`]*`", "X", linha.strip())
    s = s.replace("\\|", "X")
    return s.strip("|").count("|") + 1
erros = 0
for nome in sys.argv[1:]:
    linhas = open(nome, encoding="utf-8").read().splitlines()
    em_bloco = False; ncab = None
    for i, l in enumerate(linhas, 1):
        if l.strip().startswith("```"): em_bloco = not em_bloco
        if em_bloco: continue
        if l.strip().startswith("|"):
            n = celulas(l)
            if ncab is None: ncab = n
            elif n != ncab:
                erros += 1; print(f"{nome}:{i}: {n} celulas, cabecalho {ncab}: {l[:90]}")
        else:
            ncab = None
print("erros:", erros)
