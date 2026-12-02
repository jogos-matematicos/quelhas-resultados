import sys, time

sys.stdout.reconfigure(encoding="utf-8")
NSIM2 = int(sys.argv[1]) if len(sys.argv) > 1 else 61
NABS = int(sys.argv[2]) if len(sys.argv) > 2 else 12
_args = sys.argv[:]
sys.argv = [sys.argv[0]]
_fonte = open("prova_cantos.py", encoding="utf-8").read().split('if __name__ == "__main__":')[0]
exec(_fonte)
sys.argv = _args


def left_opts(a, b):
    out = []
    ymax = lambda t: hv(b - 1 - t)
    for t in range(1, b):
        v = norm([hv(a - 1)], [ymax(t)])
        out.append(dict(k=("A", t), exact=v, upper=v))
    for s in range(1, b):
        for t in range(s + 1, b):
            up = norm([(a - 1) // 2], [s // 2, ymax(t)])
            ex = norm([hv(a)], [ymax(t)]) if s == 1 else None
            out.append(dict(k=("B", s, t), exact=ex, upper=up))
    return out


def right_opts(a, b):
    y = (b - 1) // 2
    out = []
    for t in range(1, a):
        v = norm([hv(a - 1 - t)], [hv(b - 1)])
        out.append(dict(k=("C", t), exact=v, lower=v))
    for s in range(1, a):
        for t in range(s + 1, a):
            lo = norm([s // 2, hv(a - 1 - t)], [y])
            out.append(dict(k=("D", s, t), exact=None, lower=lo))
    return out


def baixo_dir(o):
    return o["lower"]


def ok_L1(a, b):
    p, y = a // 2, (b - 1) // 2
    g0l = [norm([p], []), norm([p], [y - 1])]
    g0r = [norm([], [y]), norm([p - 1], [y])]
    for y_ in g0l:
        if not any(o["exact"] is not None and cmp_ge(o["exact"], y_) for o in left_opts(a, b)):
            return ("a", y_)
    for o in right_opts(a, b):
        if not any(cmp_ge(o["lower"], z) for z in g0r):
            return ("b", o["k"])
    return None


def F_moves(a, b):
    x, y = (a - 1) // 2, (b - 1) // 2
    C = norm([x], [y])
    fl = [norm([x], []), norm([x], [y - 1])]
    fr = [norm([], [y]), norm([x - 1], [y])]
    if b % 2 == 0:
        fl.append(C)
    if a % 2 == 0:
        fr.append(C)
    return fl, fr


def ok_F_ge(a, b):
    fl, fr = F_moves(a, b)
    for y_ in fl:
        if not any(o["exact"] is not None and cmp_ge(o["exact"], y_) for o in left_opts(a, b)):
            return ("a", y_)
    for o in right_opts(a, b):
        if not any(cmp_ge(o["lower"] if o["exact"] is None else o["exact"], z) for z in fr):
            return ("b", o["k"])
    return None


def ok_F_le(a, b):
    fl, fr = F_moves(a, b)
    for o in left_opts(a, b):
        if not any(cmp_ge(x, o["upper"]) for x in fl):
            return ("a", o["k"])
    for z in fr:
        if not any(o["exact"] is not None and cmp_ge(z, o["exact"]) for o in right_opts(a, b)):
            return ("b", z)
    return None


t0 = time.time()
n1 = n2 = 0
for a in range(1, NSIM2 + 1):
    for b in [1] + list(range(3, NSIM2 + 1)):
        if b == 1:
            continue
        r = ok_L1(a, b)
        assert r is None, ("Lema L1", a, b, r)
        n1 += 1
for a in range(3, NSIM2 + 1):
    for b in range(3, NSIM2 + 1):
        r1 = ok_F_ge(a, b)
        r2 = ok_F_le(a, b)
        assert r1 is None, ("Teorema 7, Γ ≥ F", a, b, r1)
        assert r2 is None, ("Teorema 7, F ≥ Γ", a, b, r2)
        n2 += 1
print("simbólica: Lema L1 em %d pares e Teorema 7 em %d pares (a, b até %d), 0 falhas, %.1f s" % (n1, n2, NSIM2, time.time() - t0))

exec(open("jogos_abs.py", encoding="utf-8").read())


def Fabs(a, b):
    x, y = (a - 1) // 2, (b - 1) // 2
    C = add(W(x), Wb(y))
    L = set(LEFT[C])
    R = set(RIGHT[C])
    if b % 2 == 0:
        L.add(C)
    if a % 2 == 0:
        R.add(C)
    return mk(L, R)


t0 = time.time()
falhas = []
for a in range(1, NABS + 1):
    for b in range(1, NABS + 1):
        if not equiv(Gam(a, b), Fabs(a, b)):
            falhas.append((a, b))
esperadas = sorted([(2, b) for b in range(3, NABS + 1)] + [(a, 2) for a in range(3, NABS + 1)])
assert sorted(falhas) == esperadas, falhas
l1 = [(a, b) for a in range(1, NABS + 1) for b in range(3, NABS + 1) if not ge(Gam(a, b), add(W(a // 2), Wb((b - 1) // 2)))]
assert not l1, l1
print("motor abstrato: Γ(a,b) ≡ F(a,b) para todos os 1 ≤ a,b ≤ %d, exceto exatamente a = 2 ou b = 2 com o outro ≥ 3; Lema L1 confirmado; %.1f s" % (NABS, time.time() - t0))
N14 = 14
regs = [(a, b) for a in range(2, N14 + 1) for b in range(2, N14 + 1) if not (a % 2 == 1 and b % 2 == 1)]
classes_abs = []
for r in regs:
    g = Gam(*r)
    for cl in classes_abs:
        if proviso(g) == proviso(cl[0][1]) and equiv(g, cl[0][1]):
            cl.append((r, g))
            break
    else:
        classes_abs.append([(r, g)])
multi = sorted(sorted(r for r, _ in cl) for cl in classes_abs if len(cl) > 1)
esperado_c = sorted(
    [sorted([(2 * p, 2 * p + 1), (2 * p + 1, 2 * p + 2)]) for p in range(1, N14 // 2) if 2 * p + 2 <= N14]
    + [sorted([(2 * p + 1, 2 * p), (2 * p + 2, 2 * p + 1)]) for p in range(1, N14 // 2) if 2 * p + 2 <= N14]
)
assert multi == esperado_c, (multi, esperado_c)
impares = all(equiv(Gam(a, b), add(W((a - 1) // 2), Wb((b - 1) // 2))) for a in range(3, N14 + 1, 2) for b in range(3, N14 + 1, 2))
assert impares
print("motor abstrato: com 2 ≤ a, b ≤ %d e os braços não ambos ímpares, %d cantos dão %d classes; as únicas coincidências são Γ(2p,2p+1) ≡ Γ(2p+1,2p+2) e o conjugado (%d pares); os cantos de braços ímpares valem os dois braços separados" % (N14, len(regs), len(classes_abs), len(multi)))
parte_real()
