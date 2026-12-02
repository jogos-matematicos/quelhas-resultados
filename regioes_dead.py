import sys
from functools import lru_cache
sys.setrecursionlimit(1000000)

V, H = "V", "H"


def barras(cells, p):
    out = []
    dr, dc = (1, 0) if p == V else (0, 1)
    for (r, c) in cells:
        seg = [(r, c)]
        while True:
            nr, nc = seg[-1][0] + dr, seg[-1][1] + dc
            if (nr, nc) not in cells:
                break
            seg.append((nr, nc))
            out.append(frozenset(seg))
    return out


def normaliza(cells):
    if not cells:
        return cells
    r0 = min(r for r, c in cells)
    c0 = min(c for r, c in cells)
    return frozenset((r - r0, c - c0) for (r, c) in cells)


@lru_cache(maxsize=None)
def opcoes(cells, p):
    seen = set()
    res = []
    for m in barras(cells, p):
        n = normaliza(cells - m)
        if n not in seen:
            seen.add(n)
            res.append(n)
    return tuple(res)


@lru_cache(maxsize=None)
def vence(cells, p):
    ms = opcoes(cells, p)
    if not ms:
        return True
    q = H if p == V else V
    return any(not vence(n, q) for n in ms)


def oL(cells):
    return vence(cells, V)


def oR(cells):
    return not vence(cells, H)


@lru_cache(maxsize=None)
def rank(cells):
    ms = opcoes(cells, V) + opcoes(cells, H)
    if not ms:
        return 0
    return 1 + max(rank(n) for n in ms)


def tira_H(L, linha=1000):
    return frozenset((linha, c) for c in range(L))


def desloca(cells, dr, dc):
    return frozenset((r + dr, c + dc) for (r, c) in cells)


@lru_cache(maxsize=None)
def proviso(cells):
    n = rank(cells)
    k = max(n - 1, 0)
    espH = frozenset((5000, c) for c in range(2 * k))
    espV = frozenset((r + 5000, 7000) for r in range(2 * k))
    base = cells
    lo = oL(base) and oL(base | espH)
    ro = oR(base) or oR(base | espV)
    return (lo, ro)


def ordem_proviso(a, b):
    la, ra = a
    lb, rb = b
    return (la >= lb) and (ra >= rb)


@lru_cache(maxsize=None)
def ge(G, Hh):
    if G == Hh:
        return True
    if not ordem_proviso(proviso(G), proviso(Hh)):
        return False
    for HL in opcoes(Hh, V):
        ok = False
        for GL in opcoes(G, V):
            if ge(GL, HL):
                ok = True
                break
        if not ok:
            for HLR in opcoes(HL, H):
                if ge(G, HLR):
                    ok = True
                    break
        if not ok:
            return False
    for GR in opcoes(G, H):
        ok = False
        for HR in opcoes(Hh, H):
            if ge(GR, HR):
                ok = True
                break
        if not ok:
            for GRL in opcoes(GR, V):
                if ge(GRL, Hh):
                    ok = True
                    break
        if not ok:
            return False
    return True


def equiv(G, Hh):
    return ge(G, Hh) and ge(Hh, G)
