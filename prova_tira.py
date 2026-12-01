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


def mk_literal(opts):
    return mk(opts)


def rank(g):
    return 0 if not games[g] else 1 + max(rank(a) for a in games[g])


falhas = 0


def verifica(cond, msg):
    global falhas
    if not cond:
        falhas += 1
        print("FALHA:", msg)


K = int(sys.argv[1]) if len(sys.argv) > 1 else 10
N = int(sys.argv[2]) if len(sys.argv) > 2 else 24

W = [ZERO]
for k in range(1, max(K, N // 2) + 2):
    W.append(mk([ZERO, W[k - 1]]))

verifica(not ge(W[1], ZERO), "ge(W1,0) devia ser falso")
verifica(not ge(ZERO, W[1]), "ge(0,W1) devia ser falso")
for n in range(1, K + 1):
    verifica(ge(W[n], W[n + 1]), "ge(W%d,W%d) devia ser verdadeiro" % (n, n + 1))
    verifica(not ge(W[n + 1], W[n]), "ge(W%d,W%d) devia ser falso" % (n + 1, n))
print("ordem entre os W: ok" if not falhas else "ordem entre os W: FALHOU")

n_sums = 0
for k in range(1, K + 1):
    for i in range(0, k):
        for j in range(i, k):
            if i + j == 0 or i + j > k - 1:
                continue
            s = add(W[i], W[j])
            verifica(rank(s) == i + j, "rank(W%d+W%d) != %d" % (i, j, i + j))
            verifica(ge(s, W[k - 1]), "W%d+W%d >= W%d falhou" % (i, j, k - 1))
            n_sums += 1
print("W_i+W_j >= W_(k-1) para 0<i+j<=k-1, k<=%d: %d somas testadas" % (K, n_sums))

Q = [ZERO, ZERO]
for n in range(2, N + 1):
    opts = []
    for s_ in range(0, n - 1):
        for a in range(0, s_ + 1):
            opts.append(add(Q[a], Q[s_ - a]))
    Q.append(mk_literal(opts))
    Qred = reduce_(opts)
    Wk = W[n // 2]
    verifica(ge(Qred, Wk) and ge(Wk, Qred), "Q_%d nao equivalente a W_%d" % (n, n // 2))
    verifica(Qred == Wk, "Q_%d reduzido nao e literalmente W_%d" % (n, n // 2))
    Q[n] = Qred
print("Q_n reduzido igual a W_(n/2) literal para n<=%d" % N)

print("TOTAL DE FALHAS:", falhas)
sys.exit(1 if falhas else 0)
