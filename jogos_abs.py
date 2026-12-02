import sys
from functools import lru_cache

sys.setrecursionlimit(1000000)

LEFT = []
RIGHT = []
INTERN = {}


def mk(L, R):
    k = (frozenset(L), frozenset(R))
    i = INTERN.get(k)
    if i is None:
        i = len(LEFT)
        INTERN[k] = i
        LEFT.append(k[0])
        RIGHT.append(k[1])
    return i


ZERO = mk([], [])


@lru_cache(maxsize=None)
def W(k):
    if k <= 0:
        return ZERO
    return mk([], [ZERO, W(k - 1)])


@lru_cache(maxsize=None)
def Wb(k):
    if k <= 0:
        return ZERO
    return mk([ZERO, Wb(k - 1)], [])


@lru_cache(maxsize=None)
def add(a, b):
    if a == ZERO:
        return b
    if b == ZERO:
        return a
    if a > b:
        a, b = b, a
    L = [add(x, b) for x in LEFT[a]] + [add(a, y) for y in LEFT[b]]
    R = [add(x, b) for x in RIGHT[a]] + [add(a, y) for y in RIGHT[b]]
    return mk(L, R)


def soma(*gs):
    t = ZERO
    for g in gs:
        t = add(t, g)
    return t


@lru_cache(maxsize=None)
def lw(g):
    if not LEFT[g]:
        return True
    return any(not rw(x) for x in LEFT[g])


@lru_cache(maxsize=None)
def rw(g):
    if not RIGHT[g]:
        return True
    return any(not lw(x) for x in RIGHT[g])


@lru_cache(maxsize=None)
def rank(g):
    ms = list(LEFT[g]) + list(RIGHT[g])
    if not ms:
        return 0
    return 1 + max(rank(x) for x in ms)


@lru_cache(maxsize=None)
def proviso(g):
    n = rank(g)
    k = max(n - 1, 0)
    lo = lw(g) and lw(add(g, W(k)))
    ro = (not rw(g)) or (not rw(add(g, Wb(k))))
    return (lo, ro)


@lru_cache(maxsize=None)
def ge(g, h):
    if g == h:
        return True
    pg, ph = proviso(g), proviso(h)
    if not (pg[0] >= ph[0] and pg[1] >= ph[1]):
        return False
    for hl in LEFT[h]:
        if not (any(ge(gl, hl) for gl in LEFT[g]) or any(ge(g, hlr) for hlr in RIGHT[hl])):
            return False
    for gr in RIGHT[g]:
        if not (any(ge(gr, hr) for hr in RIGHT[h]) or any(ge(grl, h) for grl in LEFT[gr])):
            return False
    return True


def equiv(g, h):
    return ge(g, h) and ge(h, g)


def Hh(n):
    return W(n // 2)


def Vv(n):
    return Wb(n // 2)


@lru_cache(maxsize=None)
def Gam(a, b):
    if a <= 1:
        return Vv(b)
    if b <= 1:
        return Hh(a)
    L = []
    R = []
    for t in range(1, b):
        L.append(add(Hh(a - 1), Vv(b - 1 - t)))
    for s in range(1, b):
        for t in range(s + 1, b):
            L.append(add(Gam(a, s), Vv(b - 1 - t)))
    for t in range(1, a):
        R.append(add(Vv(b - 1), Hh(a - 1 - t)))
    for s in range(1, a):
        for t in range(s + 1, a):
            R.append(add(Gam(s, b), Hh(a - 1 - t)))
    return mk(L, R)
