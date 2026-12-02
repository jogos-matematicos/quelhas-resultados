import sys
from functools import lru_cache
sys.setrecursionlimit(1000000)


def norm(t):
    return tuple(sorted(t))


@lru_cache(maxsize=None)
def vence(J, A, n):
    ms = []
    for i, r in enumerate(J):
        if i and J[i - 1] == r:
            continue
        rest = J[:i] + J[i + 1:]
        ms.append((norm(rest), A, n))
        if r >= 2:
            ms.append((norm(rest + (r - 1,)), A, n))
    if n:
        ms.append((norm(J + (1,)), A, n - 1))
    if not ms:
        return True
    return any(not vence(A2, J2, n2) for (J2, A2, n2) in ms)


def multis(maxcount, maxsize):
    out = [()]

    def rec(prefix, start, left):
        for r in range(start, maxsize + 1):
            t = prefix + (r,)
            out.append(t)
            if left > 1:
                rec(t, r, left - 1)

    rec((), 1, maxcount)
    return out


def regra_curta(d, n):
    if d <= -2 * n:
        return True
    if d >= 2 * n + 1:
        return False
    return (2 * n - d) % 4 in (0, 1)


MAXC = int(sys.argv[1]) if len(sys.argv) > 1 else 4
MAXS = int(sys.argv[2]) if len(sys.argv) > 2 else 7
NMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 4
falhas = 0

ms = multis(MAXC, MAXS)
estados = 0
for n in range(0, NMAX + 1):
    for J in ms:
        for A in ms:
            d = len(J) - len(A)
            v = vence(J, A, n)
            if d <= -2 * n:
                estados += 1
                if not v:
                    falhas += 1
                    print("FALHA (ganha)", J, A, n)
            elif d >= 2 * n + 1:
                estados += 1
                if v:
                    falhas += 1
                    print("FALHA (perde)", J, A, n)
print("Teorema 3: %d estados nas zonas extremas (tiras ate %d, ate %d por lado, ate %d quadrados), %d falhas" % (estados, MAXS, MAXC, NMAX, falhas))

f4 = 0
estados4 = 0
for n in range(0, 41):
    for y in range(0, 90):
        for x in range(0, 90):
            J = (1,) * x
            A = (1,) * y
            v = vence(J, A, n)
            estados4 += 1
            if v != regra_curta(x - y, n):
                f4 += 1
                if f4 < 6:
                    print("FALHA (curtas)", x, y, n, v)
print("Teorema 4: %d estados com só tiras curtas (x e y ate 89, n ate 40), %d falhas" % (estados4, f4))
falhas += f4
print("TOTAL DE FALHAS:", falhas)
sys.exit(1 if falhas else 0)
