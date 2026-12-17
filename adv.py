import copy
from core import P, h3, astar, live, _subs, _fs, INF
from stoch import PV


def eatx(p, q, st, own, tk):
    for i, (nd, v, lo, hi) in enumerate(p.bs):
        if not (own | tk) >> i & 1 and lo <= q <= hi and all(st[k] >= x for k, x in nd): own |= 1 << i
    return own


def start(p, f=0):
    s = tuple(p.s0[2]); return (1, p.T, (s, s), (p.s0[3], 0), f, f)


def win(p, x):
    for i in (0, 1):
        if p.sc[x[3][i]] >= p.goal: return i
    return None


def over(p, x): return win(p, x) is not None or x[0] > p.Q


def step(p, x, a, ok=True):
    q, r, S, M, w, f = x; S, M = list(S), list(M)
    if a < 6 and (a >= 3 or ok):
        t = list(S[w]); t[a] = min(p.cap, t[a] + p.inc[a]); S[w] = tuple(t)
        M[w] = eatx(p, q, S[w], M[w], M[1 - w])
    if w == f or p.sc[M[0]] >= p.goal or p.sc[M[1]] >= p.goal: return (q, r, tuple(S), tuple(M), 1 - w, f)
    if r > 1: return (q, r - 1, tuple(S), tuple(M), f, f)
    q += 1
    if q <= p.Q:
        for i in (f, 1 - f): M[i] = eatx(p, q, S[i], M[i], M[1 - i])
    return (q, p.T, tuple(S), tuple(M), f, f)


def outs(p, x, a, pv=PV):
    if a < 3: return [(pv, step(p, x, a)), (1 - pv, step(p, x, a, False))]
    return [(1, step(p, x, a))]


def play(p, ags, R, f=0, pv=PV):
    x = start(p, f)
    while not over(p, x):
        a = ags[x[4]](x)
        x = step(p, x, a, a >= 3 or R.random() < pv)
    return win(p, x)


def view(x, i): return (x[0], x[1], x[2][i], x[3][i]), x[3][1 - i]


def greedy(p, R, fb=True):
    def f(x):
        v, tk = view(x, x[4]); _, L = live(p, v, tk)
        if not L: return R.randrange(7) if fb else 6
        _, dk, tc = min(L, key=lambda b: (max(sum(b[1]), b[2]), -b[0]))
        return 6 if not sum(dk) else max(range(6), key=lambda k: dk[k])
    return f


def replan(p, R):
    M = {}
    def f(x):
        v, tk = view(x, x[4]); q, r, st, own = v
        if (v, tk) not in M:
            bs = [b for i, b in enumerate(p.bs) if not (own | tk) >> i & 1]
            pc = P(bs, Q=p.Q, T=p.T, s0=st, goal=p.goal - p.sc[own])
            pc.s0 = (q, r, st, pc.eat(q, st, 0))
            res = astar(pc, h3)
            M[v, tk] = res['pl'][0] if res['st'] == 'ok' and res['pl'] else 6
        return M[v, tk]
    return f


def emx(p, R, model='none', d=1):
    pe = copy.copy(p); pe.inc = tuple(round(i * PV) if k < 3 else i for k, i in enumerate(p.inc))
    gp = greedy(p, R, fb=False); E, M = {}, {}
    def est(x, i):
        v, tk = view(x, i); h = _subs(pe, v, _fs, tk)
        return 0. if h == INF else max(0., .9 * (1 - h / (x[1] + (p.Q - x[0]) * p.T + 1)))
    def ev(x):
        if x not in E: E[x] = est(x, 0) * (1 - est(x, 1))
        return E[x]
    def V(x, k):
        w = win(p, x)
        if w is not None: return 1. if w == 0 else 0.
        if x[0] > p.Q: return 0.
        if x[4] == 0 and k == 0: return ev(x)
        if (x, k) not in M:
            if x[4] == 0: M[x, k] = max(Qv(x, a, k) for a in range(7))
            elif model == 'none': M[x, k] = Qv(x, 6, k)
            elif model == 'greedy': M[x, k] = Qv(x, gp(x), k)
            else: M[x, k] = min(Qv(x, a, k) for a in range(7))
        return M[x, k]
    def Qv(x, a, k): return sum(w * V(y, k - 1 if x[4] == 0 else k) for w, y in outs(p, x, a))
    return lambda x: max(range(7), key=lambda a: Qv(x, a, d))
