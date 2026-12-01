import sys
from functools import lru_cache
sys.setrecursionlimit(100000)

games = []
index = {}


def mk(opts):
    key = frozenset(opts)
    if key in index:
        return index[key]
    games.append(key)
    index[key] = len(games) - 1
    return index[key]


ZERO = mk([])


@lru_cache(maxsize=None)
def ge(g, h):
    if g == h:
        return True
    G = games[g]
    H = games[h]
    if not G:
        return not H
    if not H:
        return False
    return all(any(ge(a, b) for b in H) for a in G)


def reduce_(opts):
    opts = list(set(opts))
    keep = []
    for a in opts:
        if any(b != a and ge(a, b) for b in opts):
            continue
        keep.append(a)
    return mk(keep)


@lru_cache(maxsize=None)
def add(g, h):
    if g == ZERO:
        return h
    if h == ZERO:
        return g
    if g > h:
        g, h = h, g
    return reduce_([add(a, h) for a in games[g]] + [add(g, b) for b in games[h]])


def partes(total, maxk=None):
    maxk = maxk or total

    def rec(rem, m):
        yield ()
        for k in range(min(rem, m), 0, -1):
            for r in rec(rem - k, k):
                yield (k,) + r

    return rec(total, maxk)


def S(A, m):
    return sum(A[:m])


def R(A, B):
    p, q = len(A), len(B)
    if q > p:
        return False
    for m in range(1, p + 1):
        if S(B, m) < S(A, m):
            return False
    return True


def norm(L):
    return tuple(sorted([x for x in L if x > 0], reverse=True))


def D(A, x):
    L = list(A)
    i = max(i for i, v in enumerate(L) if v == x)
    L[i] -= 1
    return norm(L)


def E(A, x):
    L = list(A)
    i = max(i for i, v in enumerate(L) if v == x)
    del L[i]
    return norm(L)


def jogadas(A):
    out = []
    for x in set(A):
        out.append(("D", x, D(A, x)))
        if x >= 2:
            out.append(("E", x, E(A, x)))
    return out


def resposta(A, B, mv):
    kind, x, _ = mv
    q = len(B)
    p = len(A)
    bq = B[-1]
    if kind == "D" and x >= 2:
        return D(B, bq)
    if q <= p - 1:
        return D(B, bq)
    return E(B, bq)


TOT = int(sys.argv[1]) if len(sys.argv) > 1 else 12
TOT_JOGO = int(sys.argv[2]) if len(sys.argv) > 2 else 11
falhas = 0

K = TOT_JOGO
W = [ZERO]
for k in range(1, K + 1):
    W.append(mk([ZERO, W[k - 1]]))

ms = list(partes(TOT_JOGO, K))
gid = {}
for m in ms:
    g = ZERO
    for k in m:
        g = add(g, W[k])
    gid[m] = g

pares = 0
verdadeiros = 0
for A in ms:
    for B in ms:
        real = ge(gid[A], gid[B])
        previsto = R(A, B)
        pares += 1
        verdadeiros += real
        if real != previsto:
            falhas += 1
            if falhas < 10:
                print("FALHA no teorema:", A, B, real, previsto)
print("teorema vs jogos reais: %d multiconjuntos, %d pares, %d verdadeiros, %d discordam" % (len(ms), pares, verdadeiros, falhas))

classes = {}
for m, g in gid.items():
    classes.setdefault(g, []).append(m)
iguais = sum(1 for v in classes.values() if len(v) > 1)
print("multiconjuntos distintos com o mesmo jogo: %d" % iguais)
falhas += iguais

ms2 = list(partes(TOT))
casos = 0
f2 = 0
ida = 0
for A in ms2:
    if not A:
        continue
    for B in ms2:
        if R(A, B):
            if not B:
                f2 += 1
                continue
            for mv in jogadas(A):
                casos += 1
                if not R(mv[2], resposta(A, B, mv)):
                    f2 += 1
                    if f2 < 10:
                        print("FALHA da regra de resposta:", A, B, mv)
        ok = bool(B) and all(any(R(mv[2], mb[2]) for mb in jogadas(B)) for mv in jogadas(A))
        if ok and not R(A, B):
            ida += 1
print("regra de resposta (volta): %d multiconjuntos, %d casos, %d falhas" % (len(ms2), casos, f2))
print("passo da ida: %d falhas" % ida)
falhas += f2 + ida
print("TOTAL DE FALHAS:", falhas)
sys.exit(1 if falhas else 0)
