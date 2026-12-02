import sys, time, itertools
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
NSIM = int(sys.argv[1]) if len(sys.argv) > 1 else 61
NREAL = int(sys.argv[2]) if len(sys.argv) > 2 else 13
NENG = int(sys.argv[3]) if len(sys.argv) > 3 else 7

exec(open("regioes_dead.py").read())


def sm(A, m):
    return sum(sorted(A, reverse=True)[:m])


def ge_pure(A, B):
    A = [x for x in A if x > 0]
    B = [x for x in B if x > 0]
    if len(B) > len(A):
        return False
    for m in range(1, max(len(A), len(B)) + 1):
        if sm(A, m) > sm(B, m):
            return False
    return True


def norm(P, Q):
    return (tuple(sorted(x for x in P if x > 0)), tuple(sorted(x for x in Q if x > 0)))


def cmp_ge(X, Y):
    if X[1] == Y[1]:
        return ge_pure(X[0], Y[0])
    if X[0] == Y[0]:
        return ge_pure(Y[1], X[1])
    return False


def hv(n):
    return n // 2


def opts_left(a, b):
    out = []
    for t in range(1, b):
        v = norm([hv(a - 1)], [hv(b - 1 - t)])
        out.append(dict(k=("A", t), exact=v, upper=v))
    for s in range(1, b):
        for t in range(s + 1, b):
            if s == 1:
                v = norm([hv(a)], [hv(b - 1 - t)])
                out.append(dict(k=("B", s, t), exact=v, upper=v))
            else:
                up = norm([(a - 1) // 2], [s // 2, hv(b - 1 - t)]) if a % 2 == 1 else None
                ex = up if (a % 2 == 1 and s % 2 == 1) else None
                out.append(dict(k=("B", s, t), exact=ex, upper=up))
    return out


def opts_right(a, b):
    out = []
    for t in range(1, a):
        v = norm([hv(a - 1 - t)], [hv(b - 1)])
        out.append(dict(k=("C", t), exact=v, lower=v))
    for s in range(1, a):
        for t in range(s + 1, a):
            if s == 1:
                v = norm([hv(a - 1 - t)], [hv(b)])
                out.append(dict(k=("D", s, t), exact=v, lower=v))
            else:
                lo = norm([s // 2, hv(a - 1 - t)], [(b - 1) // 2]) if b % 2 == 1 else None
                ex = lo if (b % 2 == 1 and s % 2 == 1) else None
                out.append(dict(k=("D", s, t), exact=ex, lower=lo))
    return out


def S_moves(alpha, beta):
    sl = [norm([alpha], []), norm([alpha], [beta - 1])]
    sr = [norm([], [beta]), norm([alpha - 1], [beta])]
    return sl, sr


def gamma_ge_S(a, b, alpha, beta):
    sl, sr = S_moves(alpha, beta)
    for y in sl:
        if not any(o["exact"] is not None and cmp_ge(o["exact"], y) for o in opts_left(a, b)):
            return "a", y
    for o in opts_right(a, b):
        low = o["exact"] if o["exact"] is not None else o["lower"]
        if low is None or not any(cmp_ge(low, y) for y in sr):
            return "b", o["k"]
    return None


def S_ge_gamma(a, b, alpha, beta):
    sl, sr = S_moves(alpha, beta)
    for o in opts_left(a, b):
        up = o["upper"]
        if up is None or not any(cmp_ge(x, up) for x in sl):
            return "a", o["k"]
    for x in sr:
        if not any(o["exact"] is not None and cmp_ge(x, o["exact"]) for o in opts_right(a, b)):
            return "b", x
    return None


def parte_simbolica():
    t0 = time.time()
    n1 = n2 = 0
    for a in range(3, NSIM + 1, 2):
        for b in range(3, NSIM + 1, 2):
            al, be = (a - 1) // 2, (b - 1) // 2
            assert gamma_ge_S(a, b, al, be) is None, ("Teorema 5, Γ ≥ S", a, b, gamma_ge_S(a, b, al, be))
            assert S_ge_gamma(a, b, al, be) is None, ("Teorema 5, S ≥ Γ", a, b, S_ge_gamma(a, b, al, be))
            n1 += 1
    for a in range(2, NSIM + 1, 2):
        for b in range(3, NSIM + 1, 2):
            al, be = a // 2, (b - 1) // 2
            assert gamma_ge_S(a, b, al, be) is None, ("Teorema 6", a, b, gamma_ge_S(a, b, al, be))
            n2 += 1
    print("simbólica: Teorema 5 em %d pares (a, b ímpares até %d) e Teorema 6 em %d pares, 0 falhas, %.1f s" % (n1, NSIM, n2, time.time() - t0))


def gamma(a, b):
    return frozenset([(0, c) for c in range(a)] + [(r, 0) for r in range(b)])


def componentes(cells):
    cells = set(cells)
    out = []
    while cells:
        st = [cells.pop()]
        comp = {st[0]}
        while st:
            r, c = st.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (r + d[0], c + d[1])
                if n in cells:
                    cells.remove(n)
                    comp.add(n)
                    st.append(n)
        out.append(normaliza(frozenset(comp)))
    return out


def assinatura(comp):
    rs = {r for r, c in comp}
    cs = {c for r, c in comp}
    if len(comp) == 1:
        return None
    if len(rs) == 1:
        return ("H", len(comp))
    if len(cs) == 1:
        return ("V", len(comp))
    ha = sum(1 for r, c in comp if r == 0)
    vb = sum(1 for r, c in comp if c == 0)
    assert (0, 0) in comp and len(comp) == ha + vb - 1
    return ("G", ha, vb)


def sig_regiao(cells):
    s = [assinatura(c) for c in componentes(cells)]
    return tuple(sorted(x for x in s if x is not None))


def esperado(*partes):
    out = []
    for p in partes:
        if p[0] == "H" and p[1] >= 2:
            out.append(p)
        elif p[0] == "V" and p[1] >= 2:
            out.append(p)
        elif p[0] == "G":
            if p[2] == 1:
                if p[1] >= 2:
                    out.append(("H", p[1]))
            elif p[1] == 1:
                if p[2] >= 2:
                    out.append(("V", p[2]))
            else:
                out.append(p)
    return tuple(sorted(out))


def parte_real():
    t0 = time.time()
    n = 0
    for a in range(1, NREAL + 1):
        for b in range(1, NREAL + 1):
            g = gamma(a, b)
            reais_V = Counter(sig_regiao(g - m) for m in barras(g, V))
            reais_H = Counter(sig_regiao(g - m) for m in barras(g, H))
            esp_V = Counter()
            for t in range(1, b):
                esp_V[esperado(("H", a - 1), ("V", b - 1 - t))] += 1
            for s in range(1, b):
                for t in range(s + 1, b):
                    esp_V[esperado(("G", a, s), ("V", b - 1 - t))] += 1
            esp_H = Counter()
            for t in range(1, a):
                esp_H[esperado(("V", b - 1), ("H", a - 1 - t))] += 1
            for s in range(1, a):
                for t in range(s + 1, a):
                    esp_H[esperado(("G", s, b), ("H", a - 1 - t))] += 1
            assert reais_V == esp_V, ("jogadas do Left", a, b)
            assert reais_H == esp_H, ("jogadas do Right", a, b)
            n += 1
    print("jogadas reais: as jogadas de Γ(a,b) são exatamente os tipos A, B, C, D, para 1 ≤ a,b ≤ %d (%d regiões), %.1f s" % (NREAL, n, time.time() - t0))


def tira_h(n, linha=0):
    return frozenset((linha, c) for c in range(n))


def tira_v(n, col=0):
    return frozenset((r, col) for r in range(n))


def uniao(*partes):
    out = frozenset()
    for k, p in enumerate(partes):
        out |= frozenset((r + 40 * (k + 1), c + 40 * (k + 1)) for r, c in p)
    return out


def parte_lema7():
    t0 = time.time()
    n = 0
    for a in range(2, 7):
        for b in range(2, 7):
            g = gamma(a, b)
            for m in range(0, 4):
                if b >= 3:
                    assert vence(uniao(g, tira_h(2 * m)), V), ("Lema 7(i)", a, b, m)
                if a >= 3:
                    assert vence(uniao(g, tira_v(2 * m)), H), ("Lema 7(ii)", a, b, m)
                n += 1
    for al in range(1, 4):
        for be in range(1, 4):
            for m in range(0, 4):
                assert vence(uniao(tira_h(2 * al), tira_v(2 * be), tira_h(2 * m)), V), ("Lema 7(iii), Left", al, be, m)
                assert vence(uniao(tira_h(2 * al), tira_v(2 * be), tira_v(2 * m)), H), ("Lema 7(iii), Right", al, be, m)
                n += 1
    print("Lema 7 em tabuleiros reais: %d testes, 0 falhas, %.1f s" % (n, time.time() - t0))


def hs(L):
    return tira_h(L) if L >= 2 else frozenset()


def vs(L):
    return tira_v(L) if L >= 2 else frozenset()


def soma(*ps):
    out = frozenset()
    for k, p in enumerate(ps):
        out |= frozenset((r + 30 * (k + 1), c + 30 * (k + 1)) for r, c in p)
    return normaliza(out)


def parte_motor():
    t0 = time.time()
    sim = {(True, True): "=", (True, False): ">", (False, True): "<", (False, False): "#"}
    print("motor de comparação (teste de Larsson et al.), Γ(a,b) contra H(a)+V(b): '=' igual, '>' Γ maior, '<' Γ menor, '#' incomparáveis")
    print("      " + " ".join("b=%d" % b for b in range(2, NENG + 1)))
    for a in range(2, NENG + 1):
        linha = []
        for b in range(2, NENG + 1):
            g = normaliza(gamma(a, b))
            s = soma(hs(a), vs(b))
            gs, sg = ge(g, s), ge(s, g)
            r = sim[(gs, sg)]
            if a % 2 == 1 and b % 2 == 1:
                assert r == "=", ("Teorema 5 (motor)", a, b)
            if a % 2 == 0 and b % 2 == 1:
                assert gs, ("Teorema 6 (motor)", a, b)
            if a % 2 == 1 and b % 2 == 0:
                assert sg, ("Teorema 6 conjugado (motor)", a, b)
            linha.append(r)
        print("a=%d:  " % a + "   ".join(linha))
    print("motor: Teoremas 5 e 6 confirmados para 2 ≤ a,b ≤ %d, %.1f s" % (NENG, time.time() - t0))


def contextos():
    quad = frozenset({(0, 0), (0, 1), (1, 0), (1, 1)})
    pool = [("H%d" % n, tira_h(n)) for n in range(2, 6)] + [("V%d" % n, tira_v(n)) for n in range(2, 6)]
    pool += [("Q", quad), ("G22", gamma(2, 2)), ("G23", gamma(2, 3)), ("G32", gamma(3, 2))]
    out = [("0", ())]
    for i, (n, p) in enumerate(pool):
        out.append((n, (p,)))
    for (n1, p1), (n2, p2) in itertools.combinations_with_replacement(pool, 2):
        out.append((n1 + "+" + n2, (p1, p2)))
    return out


def parte_testemunhas():
    t0 = time.time()
    ctx = contextos()
    casos = [(2, 3), (2, 5), (4, 3), (3, 2), (5, 2), (3, 4), (2, 2), (2, 4), (4, 4)]
    print("testemunhas por procura exaustiva de contextos (sem usar o teste de comparação): %d contextos pequenos" % len(ctx))
    for a, b in casos:
        g = gamma(a, b)
        melhor = []
        pior = []
        for nome, partes in ctx:
            og = (vence(uniao(g, *partes), V), not vence(uniao(g, *partes), H))
            os_ = (vence(uniao(hs(a), vs(b), *partes), V), not vence(uniao(hs(a), vs(b), *partes), H))
            if og != os_:
                if og[0] >= os_[0] and og[1] >= os_[1]:
                    melhor.append(nome)
                elif og[0] <= os_[0] and og[1] <= os_[1]:
                    pior.append(nome)
                else:
                    melhor.append(nome + "?")
                    pior.append(nome + "?")
        esperado_ = "Γ ≥ soma" if (a % 2 == 0 and b % 2 == 1) else ("Γ ≤ soma" if (a % 2 == 1 and b % 2 == 0) else "incomparáveis")
        if a % 2 == 0 and b % 2 == 1:
            assert not pior and melhor, (a, b, melhor[:3], pior[:3])
        if a % 2 == 1 and b % 2 == 0:
            assert not melhor and pior, (a, b, melhor[:3], pior[:3])
        if a % 2 == 0 and b % 2 == 0:
            assert melhor and pior, (a, b, melhor[:3], pior[:3])
        print("  Γ(%d,%d) contra H(%d)+V(%d) [%s]: contextos onde Γ é melhor para o Left: %s; pior: %s" % (a, b, a, b, esperado_, ", ".join(melhor[:3]) or "nenhum", ", ".join(pior[:3]) or "nenhum"))
    for a, b in [(3, 3), (3, 5), (5, 3), (5, 5), (3, 7), (7, 3)]:
        g = gamma(a, b)
        for nome, partes in ctx:
            og = (vence(uniao(g, *partes), V), not vence(uniao(g, *partes), H))
            os_ = (vence(uniao(hs(a), vs(b), *partes), V), not vence(uniao(hs(a), vs(b), *partes), H))
            assert og == os_, ("braços ímpares com resultado diferente", a, b, nome)
    print("  braços ímpares: Γ(a,b) e H(a)+V(b) dão o mesmo resultado nos %d contextos, para (a,b) = (3,3), (3,5), (5,3), (5,5), (3,7), (7,3)" % len(ctx))
    print("testemunhas: %.1f s" % (time.time() - t0))


if __name__ == "__main__":
    parte_simbolica()
    parte_real()
    parte_lema7()
    parte_motor()
    parte_testemunhas()
