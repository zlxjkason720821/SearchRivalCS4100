import heapq, random, time
from collections import deque

INF = float('inf')
CFG = dict(
    Q=8, T=3, goal=40, cap=100, tie=10, sk=8, c_act=1, c_end=1,
    tie0=(0, 20), val=(8, 20), nk=(1, 1, 2, 2, 3),
    tiers=dict(S=dict(nb=5, Q=3), M=dict(nb=5, Q=5), L=dict(nb=6, Q=8)),
    lim=15000,
)
ACT = ('走动A', '走动B', '走动C', '抓项目', '调研', '谈话', '结束本季度')
STAT = ('交情A', '交情B', '交情C', '经济', '群众', '组织')


class P:
    def __init__(s, bs, Q=None, T=None, s0=(0,) * 6, goal=None, cfg=CFG):
        s.bs = [(tuple(nd), v, lo, hi) for nd, v, lo, hi in bs]
        s.Q, s.T = Q or cfg['Q'], T or cfg['T']
        s.goal = cfg['goal'] if goal is None else goal
        s.inc = (cfg['tie'],) * 3 + (cfg['sk'],) * 3
        s.cap, s.ca, s.ce = cfg['cap'], cfg['c_act'], cfg['c_end']
        n = len(s.bs)
        s.sc = [sum(b[1] for i, b in enumerate(s.bs) if m >> i & 1) for m in range(1 << n)]
        st = tuple(s0)
        s.s0 = (1, s.T, st, s.eat(1, st, 0))
        s.cm = [tuple(max([x for i, (nd, *_) in enumerate(s.bs) if not m >> i & 1 for k2, x in nd if k2 == k] or [0])
                      for k in range(6)) for m in range(1 << n)]
        s.th = [sorted({x for nd, *_ in s.bs for k2, x in nd if k2 == k}) for k in range(6)]

    def eat(s, q, st, m):
        for i, (nd, v, lo, hi) in enumerate(s.bs):
            if not m >> i & 1 and lo <= q <= hi and all(st[k] >= x for k, x in nd):
                m |= 1 << i
        return m

    def ok(s, x): return s.sc[x[3]] >= s.goal

    def nxt(s, x, a):
        q, r, st, m = x
        if a == 6: q2, st2 = q + 1, st
        else:
            t = list(st); t[a] = min(s.cap, t[a] + s.inc[a]); st2 = tuple(t)
            m = s.eat(q, st2, m)
            q2 = q + 1 if r == 1 else q
            if q2 == q: return (q, r - 1, st2, m)
        return (q2, s.T, st2, s.eat(q2, st2, m) if q2 <= s.Q else m)

    def succ(s, x):
        if x[0] > s.Q: return []
        return [(a, s.ce if a == 6 else s.ca, s.nxt(x, a)) for a in range(7)]

    def run(s, plan):
        x, g = s.s0, 0
        for a in plan:
            assert x[0] <= s.Q
            g += s.ce if a == 6 else s.ca
            x = s.nxt(x, a)
        return x, g


def gen(tier, seed, cfg=CFG):
    R = random.Random(seed)
    t = cfg['tiers'][tier]; Q, nb, T = t['Q'], t['nb'], cfg['T']
    inc = (cfg['tie'],) * 3 + (cfg['sk'],) * 3
    s0 = tuple(R.randrange(cfg['tie0'][0], cfg['tie0'][1] + 1, 5) for _ in range(3)) + (0,) * 3
    bs = []
    for _ in range(nb):
        ks = R.sample(range(6), R.choice(cfg['nk']))
        st = R.randint(1, max(2, Q * T // 2))
        c = [1] * len(ks)
        for _ in range(max(0, st - len(ks))): c[R.randrange(len(ks))] += 1
        nd = tuple((k, min(cfg['cap'], s0[k] + inc[k] * n)) for k, n in zip(ks, c))
        if R.random() < .5: lo, hi = 1, Q
        else:
            lo = R.randint(1, Q); hi = R.randint(lo, Q) if R.random() < .5 else Q
        bs.append((nd, R.randint(*cfg['val']), lo, hi))
    return P(bs, Q=Q, T=T, s0=s0, cfg=cfg)


def live(p, x, tk=0):
    q, r, st, m = x
    d = p.goal - p.sc[m]
    if d <= 0 or q > p.Q: return d, []
    L = []
    for i, (nd, v, lo, hi) in enumerate(p.bs):
        if (m | tk) >> i & 1 or q > hi: continue
        dk = [0] * 6
        for k, n in nd: dk[k] = max(0, -(-(n - st[k]) // p.inc[k]))
        tc = max(0, lo - q)
        if max(sum(dk), tc) > r + (hi - q) * p.T: continue
        L.append((v, dk, tc))
    return d, L


def h0(p, x): return 0


def h1(p, x):
    d, L = live(p, x)
    if d <= 0: return 0
    if sum(b[0] for b in L) < d: return INF
    G = max(sum(v for v, dk, tc in L if dk[k] > 0 or tc > 0) for k in range(6))
    return -(-d // G) if G else INF


def _subs(p, x, f, tk=0):
    d, L = live(p, x, tk)
    if d <= 0: return 0
    n = len(L)
    if sum(b[0] for b in L) < d: return INF
    sv, best = [0] * (1 << n), INF
    acc = [None] * (1 << n); acc[0] = (0, [0] * 6, 0)
    for S in range(1, 1 << n):
        i = (S & -S).bit_length() - 1; v, dk, tc = L[i]; a = acc[S & (S - 1)]
        acc[S] = f(a, v, dk, tc)
        sv[S] = sv[S & (S - 1)] + v
        if sv[S] >= d:
            c = acc[S][2] if f is _fi else max(sum(acc[S][1]), acc[S][2])
            if c < best: best = c
    return best


def _fi(a, v, dk, tc): return (0, None, a[2] + max(sum(dk), tc))
def _fs(a, v, dk, tc): return (0, [max(u, w) for u, w in zip(a[1], dk)], max(a[2], tc))
def h2(p, x): return _subs(p, x, _fi)
def h3(p, x): return _subs(p, x, _fs)


HS = dict(h0=h0, h1=h1, h2=h2, h3=h3)


def kA(p): return lambda x: (x[0], x[1], tuple(min(a, b) for a, b in zip(x[2], p.cm[x[3]])), x[3])
def kB(p): return lambda x: (x[0], x[1], tuple(sum(t <= v for t in p.th[k]) for k, v in enumerate(x[2])), x[3])


def path(par, x):
    pl = []
    while par[x] is not None: x, a = par[x]; pl.append(a)
    return pl[::-1]


def bfs(p, lim=None, key=None):
    lim = lim or CFG['lim']; key = key or (lambda x: x)
    x0 = p.s0
    if p.ok(x0): return dict(c=0, n=0, pl=[], st='ok')
    par, seen, dq, n = {x0: None}, {key(x0)}, deque([(x0, 0)]), 0
    while dq:
        x, g = dq.popleft(); n += 1
        if n > lim: return dict(c=None, n=n - 1, st='lim')
        for a, c, y in p.succ(x):
            ky = key(y)
            if ky in seen: continue
            seen.add(ky); par[y] = (x, a)
            if p.ok(y): return dict(c=g + c, n=n, pl=path(par, y), st='ok')
            dq.append((y, g + c))
    return dict(c=None, n=n, st='none')


def best1(p, h=h0, lim=None, key=None, ucs=False):
    lim = lim or CFG['lim']; key = key or (lambda x: x)
    x0 = p.s0; hx = h(p, x0)
    if hx == INF: return dict(c=None, n=0, st='none')
    oq, bg, done, par, n, ct = [(hx, 0 if ucs else hx, 0, 0, x0)], {key(x0): 0}, set(), {x0: None}, 0, 1
    while oq:
        f, _, _, g, x = heapq.heappop(oq); kx = key(x)
        if kx in done: continue
        if p.ok(x): return dict(c=g, n=n, pl=path(par, x), st='ok')
        done.add(kx); n += 1
        if n > lim: return dict(c=None, n=n - 1, st='lim')
        for a, c, y in p.succ(x):
            ky, g2 = key(y), g + c
            if ky in done or g2 >= bg.get(ky, INF): continue
            hy = 0 if ucs else h(p, y)
            if hy == INF: continue
            bg[ky] = g2; par[y] = (x, a)
            heapq.heappush(oq, (g2 + hy, 0 if ucs else hy, ct, g2, y)); ct += 1
    return dict(c=None, n=n, st='none')


def ucs(p, lim=None, key=None): return best1(p, h0, lim, key, ucs=True)
def astar(p, h, lim=None, key=None): return best1(p, h, lim, key)


def reach(p):
    seen, dq, E = {p.s0}, deque([p.s0]), []
    while dq:
        x = dq.popleft()
        if p.ok(x): continue
        for a, c, y in p.succ(x):
            E.append((x, c, y))
            if y not in seen: seen.add(y); dq.append(y)
    return seen, E


def hstar(p):
    S, E = reach(p)
    rv = {}
    for x, c, y in E: rv.setdefault(y, []).append((x, c))
    D = {x: 0 for x in S if p.ok(x)}
    oq = [(0, i, x) for i, x in enumerate(D)]; ct = len(oq)
    while oq:
        d, _, y = heapq.heappop(oq)
        if d > D[y]: continue
        for x, c in rv.get(y, ()):
            if d + c < D.get(x, INF): D[x] = d + c; heapq.heappush(oq, (d + c, ct, x)); ct += 1
    return S, E, D


def check(p, h, S, E, D):
    na = nc = 0; ma = mc = 0
    hv = {x: h(p, x) for x in S}
    for x in S:
        if x in D and hv[x] > D[x]: na += 1; ma = max(ma, hv[x] - D[x])
    ne = 0
    for x, c, y in E:
        if x not in D: continue
        ne += 1
        if hv[x] > c + hv[y]: nc += 1; mc = max(mc, hv[x] - c - hv[y])
    return dict(na=na, ns=len(D), ma=ma, nc=nc, ne=ne, mc=mc)


def timed(f, *a, **k):
    t = time.perf_counter(); r = f(*a, **k); r['t'] = time.perf_counter() - t
    return r
