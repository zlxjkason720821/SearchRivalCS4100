import sys, time, unicodedata
from core import CFG, HS, gen, bfs, ucs, astar, h3, kA, kB, hstar, check, timed
import test_core

sys.stdout.reconfigure(encoding='utf-8')

N = 20
T0 = time.perf_counter()


def w(s): return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in str(s))


def tab(title, hd, rows):
    print('\n' + title)
    ws = [max(w(r[i]) for r in [hd] + rows) for i in range(len(hd))]
    f = lambda r: '  '.join(str(c) + ' ' * (ws[i] - w(c)) for i, c in enumerate(r))
    print(f(hd)); print('-' * (sum(ws) + 2 * len(ws) - 2))
    for r in rows: print(f(r))


def avg(a): return sum(a) / len(a) if a else float('nan')


def tests():
    rows = []
    for k, f in vars(test_core).items():
        if k.startswith('test_'):
            try: f(); rows.append((k, 'pass'))
            except AssertionError as e: rows.append((k, f'FAIL {e}'))
    tab('[1] Known-answer tests', ('Test', 'Result'), rows)


def hcheck():
    agg = {k: [0] * 6 for k in HS}; ns = []
    for s in range(N):
        p = gen('S', 1000 + s)
        S, E, D = hstar(p); ns.append(len(S))
        for k, h in HS.items():
            r = check(p, h, S, E, D); a = agg[k]
            a[0] += r['na']; a[1] += r['ns']; a[2] = max(a[2], r['ma'])
            a[3] += r['nc']; a[4] += r['ne']; a[5] = max(a[5], r['mc'])
    rows = [(k, 'yes' if a[0] == 0 else 'no', f'{a[0]}/{a[1]}', a[2], 'yes' if a[3] == 0 else 'no', f'{a[3]}/{a[4]}', a[5])
            for k, a in agg.items()]
    tab(f'[2] Heuristic check: {N} small-tier instances, {sum(ns)} reachable states in total ({min(ns)}~{max(ns)} per instance), h* computed exactly by reverse Dijkstra',
        ('h', 'admissible', 'overestimated / goal-reachable states', 'max overestimate', 'consistent', 'violating edges / edges', 'max violation'), rows)


def ref(rs):
    for k in ('bfs', 'ucs', 'A*h3'):
        if rs[k]['st'] == 'ok': return rs[k]['c']
    return None


def summ(name, rs, opt):
    ok = [r for r in rs if r['st'] == 'ok']
    oc = [r['c'] == o for r, o in zip(rs, opt) if r['st'] == 'ok' and o is not None]
    return (name, f"{len(ok)}/{len(rs)}", sum(r['st'] == 'none' for r in rs), sum(r['st'] == 'lim' for r in rs),
            f"{avg([r['c'] for r in ok]):.2f}", f"{avg(oc):.0%}" if oc else '-',
            f"{avg([r['n'] for r in rs]):.0f}", f"{avg([r['t'] for r in rs]) * 1e3:.1f}")


HD = ('Algorithm', 'Solved', 'Proved unsolvable', 'Hit limit', 'Avg cost', 'Optimal rate', 'Avg expanded', 'Avg ms')
AL = dict(bfs=lambda p, **k: bfs(p, **k), ucs=lambda p, **k: ucs(p, **k),
          **{f'A*{n}': (lambda h: lambda p, **k: astar(p, h, **k))(h) for n, h in HS.items()})


def main_tab():
    res = {}
    for t in 'SML':
        ps = [gen(t, 1000 * (ord(t) - 60) + s) for s in range(N)]
        R = {k: [timed(f, p) for p in ps] for k, f in AL.items()}
        opt = [ref({k: R[k][i] for k in R}) for i in range(N)]
        c = CFG['tiers'][t]
        tab(f"[3] Tier {t}: {c['nb']} beans × {c['Q']} quarters, {N} instances, expansion limit {CFG['lim']}", HD,
            [summ(k, R[k], opt) for k in R])
        res[t] = ps, opt
    return res


def abst(res):
    for t in 'ML':
        ps, opt = res[t]
        rows = []
        for an, f in (('bfs', lambda p, **k: bfs(p, **k)), ('A*h3', lambda p, **k: astar(p, h3, **k))):
            for kn, kf in (('raw', None), ('capped (lossless)', kA), ('thresholds only (lossy)', kB)):
                rows.append(summ(f'{an} {kn}', [timed(f, p, key=kf(p) if kf else None) for p in ps], opt))
        tab(f'[4] State abstraction, tier {t} (optimal rate measured against the true optimum from the raw search)', HD, rows)


if __name__ == '__main__':
    tm = []
    for nm, f in (('Tests', tests), ('Heuristic check', hcheck), ('Three-tier tables', main_tab), ('Abstraction comparison', None)):
        t = time.perf_counter(); r = f() if f else abst(r); tm.append((nm, f'{time.perf_counter() - t:.1f}'))
    tab('[5] Time per section (seconds)', ('Section', 'Seconds'), tm + [('Total', f'{time.perf_counter() - T0:.1f}')])
