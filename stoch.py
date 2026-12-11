import copy, random
from core import live, h3, astar, INF

PV = 0.6


def waste(p, x):
    q, r, st, m = x
    if r > 1: return (q, r - 1, st, m)
    return (q + 1, p.T, st, p.eat(q + 1, st, m) if q + 1 <= p.Q else m)


def outs(p, x, a, pv):
    if a < 3: return [(pv, p.nxt(x, a)), (1 - pv, waste(p, x))]
    return [(1, p.nxt(x, a))]


def left(p, x): return x[1] + (p.Q - x[0]) * p.T


def play(p, ag, R, pv=PV):
    x, g = p.s0, 0
    while not p.ok(x) and x[0] <= p.Q:
        a = ag(x); g += 1
        x = p.nxt(x, a) if a >= 3 or R.random() < pv else waste(p, x)
    return p.ok(x), g


def rnd(p, R, pv=PV): return lambda x: R.randrange(7)


def greedy(p, R, pv=PV):
    def f(x):
        _, L = live(p, x)
        if not L: return R.randrange(7)
        v, dk, tc = min(L, key=lambda b: (max(sum(b[1]), b[2]), -b[0]))
        if not sum(dk): return 6
        return max(range(6), key=lambda k: dk[k])
    return f


def exact(p, pv=PV):
    M = {}
    def V(x):
        if p.ok(x): return 1.
        if x[0] > p.Q: return 0.
        if x not in M: M[x] = max(sum(w * V(y) for w, y in outs(p, x, a, pv)) for a in range(7))
        return M[x]
    return V


def emax(p, R, pv=PV, d=2):
    pe = copy.copy(p); pe.inc = tuple(round(i * pv) if k < 3 else i for k, i in enumerate(p.inc))
    M, E = {}, {}
    def ev(x):
        if x not in E:
            h = h3(pe, x)
            E[x] = 0. if h == INF else max(0., .9 * (1 - h / (left(p, x) + 1)))
        return E[x]
    def V(x, k):
        if p.ok(x): return 1 + 1e-3 * left(p, x)
        if x[0] > p.Q: return 0.
        if k == 0: return ev(x)
        if (x, k) not in M: M[x, k] = max(Qv(x, a, k) for a in range(7))
        return M[x, k]
    def Qv(x, a, k): return sum(w * V(y, k - 1) for w, y in outs(p, x, a, pv))
    return lambda x: max(range(7), key=lambda a: Qv(x, a, d))


def replan(p, R, pv=PV):
    M = {}
    def f(x):
        if x not in M:
            pc = copy.copy(p); pc.s0 = x
            r = astar(pc, h3)
            M[x] = r['pl'][0] if r['st'] == 'ok' else 6
        return M[x]
    return f


def evalp(p, ag, pv=PV, uni=False):
    M = {}
    def V(x):
        if p.ok(x): return 1.
        if x[0] > p.Q: return 0.
        if x not in M:
            As = range(7) if uni else (ag(x),)
            M[x] = sum(sum(w * V(y) for w, y in outs(p, x, a, pv)) for a in As) / len(As)
        return M[x]
    return V(p.s0)
