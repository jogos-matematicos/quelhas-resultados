import itertools
import sys
import time
from z3 import And, BoolVal, If, Int, Not, Or, Solver, simplify, unsat

GRANDE_MAX = 11
y0, x0, c0 = Int("y"), Int("x"), Int("c")
PERTURBAR = len(sys.argv) > 1 and sys.argv[1] == "perturbar"


def juntar(g, y, x, c, tamanho):
    if tamanho >= 4:
        return tuple(sorted(g + (tamanho,))), y, x, c
    if tamanho == 3:
        return g, y + 1, x, c
    if tamanho == 2:
        return g, y, x + 1, c
    if tamanho == 1:
        return g, y, x, c + 1
    return g, y, x, c


def tirar(g, m):
    l = list(g)
    l.remove(m)
    return tuple(l)


def blocos_presentes(s):
    g, y, x, c = s
    out = [(BoolVal(True), m, (tirar(g, m), y, x, c)) for m in sorted(set(g))]
    out.append((y >= 1, 3, (g, y - 1, x, c)))
    out.append((x >= 1, 2, (g, y, x - 1, c)))
    return out


def jogadas_v(s):
    g, y, x, c = s
    out = [(c >= 1, (g, y, x, c - 1))]
    for guarda, m, resto in blocos_presentes(s):
        for i in range(0, (m - 1) // 2 + 1):
            novo = juntar(*juntar(*resto, i), m - 1 - i)
            out.append((guarda, novo))
    return out


def jogadas_h(s):
    for guarda, m, resto in blocos_presentes(s):
        for f in (0, 1, 2):
            if m - f >= 2:
                yield guarda, juntar(*resto, f)


def em_w(s):
    g, y, x, c = s
    if g:
        return BoolVal(True)
    t = 2 * x + y - 1
    sem_blocos = And(y == 0, x == 0)
    so_dois = Not(And(c <= 2 * x - 1, (2 * x - 1 - c) % 4 <= (0 if PERTURBAR else 1)))
    com_tres = Not(And(c <= t, (t - c) % 4 == 0))
    return Or(sem_blocos, y >= 4, If(y == 0, so_dois, com_tres))


def sem_boa_jogada(s):
    todas_mas = []
    for guarda_h, d in jogadas_h(s):
        v1 = jogadas_v(d)
        refutacoes = [Not(Or([g for g, _ in v1]))]
        for g1, t in v1:
            v2 = jogadas_v(t)
            sem_v2 = Not(Or([g for g, _ in v2]))
            mau_v2 = Or([And(g2, Not(em_w(u))) for g2, u in v2])
            refutacoes.append(And(g1, Or(sem_v2, mau_v2)))
        todas_mas.append(Or(Not(guarda_h), Or(refutacoes)))
    return And(todas_mas)


t0 = time.time()
casos = 0
falhas = []
for quantos in range(0, 4):
    for g in itertools.combinations_with_replacement(range(4, GRANDE_MAX + 1), quantos):
        s = (g, y0, x0, c0)
        z = Solver()
        z.add(y0 >= 0, x0 >= 0, c0 >= 0, em_w(s))
        z.add(Or(bool(g), y0 >= 1, x0 >= 1))
        z.add(sem_boa_jogada(s))
        r = z.check()
        casos += 1
        if r != unsat:
            falhas.append((g, str(r), str(z.model()) if str(r) == "sat" else ""))
            if len(falhas) >= 3:
                break
    print("blocos grandes:", quantos, "casos ate agora:", casos, "falhas:", len(falhas), "t=%.0fs" % (time.time() - t0), flush=True)
    if len(falhas) >= 3:
        break
print("TOTAL casos", casos, "falhas", len(falhas), falhas[:3])
