import sys, time, itertools

sys.stdout.reconfigure(encoding="utf-8")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 9

exec(open("regioes_dead.py").read())


def gamma(a, b):
    return frozenset([(0, c) for c in range(a)] + [(r, 0) for r in range(b)])


def hs(L):
    return frozenset((0, c) for c in range(L)) if L >= 2 else frozenset()


def vs(L):
    return frozenset((r, 0) for r in range(L)) if L >= 2 else frozenset()


def soma(*ps):
    out = frozenset()
    for k, p in enumerate(ps):
        out |= frozenset((r + 30 * (k + 1), c + 30 * (k + 1)) for r, c in p)
    return normaliza(out)


quad = frozenset({(0, 0), (0, 1), (1, 0), (1, 1)})
atomos = {}
for k in range(1, 5):
    atomos["W%d" % k] = hs(2 * k)
    atomos["Wb%d" % k] = vs(2 * k)
atomos["Q"] = quad
nomes = list(atomos)
cand = [((), frozenset())]
for k in (1, 2):
    for comb in itertools.combinations_with_replacement(nomes, k):
        cand.append((comb, soma(*[atomos[n] for n in comb])))

t0 = time.time()
regs = [(a, b) for a in range(1, N + 1) for b in range(1, N + 1)]
classes = []
for (a, b) in regs:
    g = normaliza(gamma(a, b))
    chave = proviso(g)
    for cl in classes:
        if cl["chave"] == chave and equiv(g, cl["rep"]):
            cl["membros"].append((a, b))
            break
    else:
        classes.append({"chave": chave, "rep": g, "membros": [(a, b)]})
print("Γ(a,b), 1 ≤ a,b ≤ %d: %d regiões, %d classes (%.1f s)" % (N, len(regs), len(classes), time.time() - t0))
for cl in sorted(classes, key=lambda c: c["membros"][0]):
    achou = [c for c, s in cand if equiv(cl["rep"], s)]
    if any(min(m) >= 2 and not (m[0] % 2 == 1 and m[1] % 2 == 1) for m in cl["membros"]):
        assert not achou, cl["membros"]
    ident = " = " + " + ".join(achou[0]) if achou else ""
    if achou and not achou[0]:
        ident = " = 0"
    print("classe %-60s%s" % (",".join("(%d,%d)" % m for m in cl["membros"]), ident))
