"""Ordenacoes da sintese final: convencao de Ziviani (toda atribuicao de registro e 1 movimentacao,
inclusive para variavel temporaria; troca = 3; troca de uma posicao consigo mesma nao e feita),
Quick com particao em 3 vias e pivo central v[(lo+hi)//2] (Ziviani 4.1.4). Gerador so com random()."""
import random
from ordenacao import Cont, bubble, merge_sort, cmp_por, embaralhar, primeiro_erro, CAMPOS
def quick3c(a, cmp, c):
    def troca(i, j):
        if i != j: a[i], a[j] = a[j], a[i]; c.mov += 3
    def qs(lo, hi):
        while lo < hi:
            p = a[(lo + hi) // 2]; c.mov += 1          # copia do pivo
            lt, i, gt = lo, lo, hi
            while i <= gt:
                c.comp += 1; r = cmp(a[i], p)
                if r < 0: troca(lt, i); lt += 1; i += 1
                elif r > 0: troca(i, gt); gt -= 1
                else: i += 1
            if lt - lo < hi - gt: qs(lo, lt - 1); lo = gt + 1   # recursao no lado menor
            else: qs(gt + 1, hi); hi = lt - 1
    qs(0, len(a) - 1); return a
ALGS = {"bubble": bubble, "merge": merge_sort, "quick": quick3c}
OPCOES = ["11", "24", "37", "42", "58"]; SITUACOES = ["PENDENTE", "CONFERIDO", "DIVERGENTE"]
def gerar(n, seed, zonas=3, secoes=4):
    rng = random.Random(seed); u = rng.random; regs = []
    for i in range(n):
        z = 1 + int(u() * zonas); s = 1 + int(u() * secoes)
        hh = 17 + int(u() * 2); mm = int(u() * 60); ss = int(u() * 6) * 10
        regs.append(dict(id=f"VR-{i+1:04d}", zona=f"{z:02d}", secao=f"{(z*10+s):03d}",
                         opcao=OPCOES[int(u() * len(OPCOES))], timestamp=f"{hh:02d}:{mm:02d}:{ss:02d}",
                         status=SITUACOES[int(u() * len(SITUACOES))]))
    return regs
