import math, random, sys, time
from core import CFG, gen
from stoch import PV, rnd, greedy, emax, replan, exact, play, evalp
from run import tab
import test_stoch

N, G = 20, 50
T0 = time.perf_counter()
AG = {'Random': rnd, 'Greedy': greedy, 'Replanning A*': replan, **{f'Expectimax_d{d}': (lambda d: lambda p, R: emax(p, R, d=d))(d) for d in (1, 2, 3)}}
EM = 'Expectimax_d2'


def ci(k, n):
    ph = k / n; return 1.96 * math.sqrt(ph * (1 - ph) / n)


def tests():
    rows = []
    for k, f in vars(test_stoch).items():
        if k.startswith('test_'):
            try: f(); rows.append((k, 'pass'))
            except AssertionError as e: rows.append((k, f'FAIL {e}'))
    tab('[S1] Known-answer tests, stochastic version', ('Test', 'Result'), rows)


def tier(t):
    ps = [gen(t, 1000 * (ord(t) - 60) + s) for s in range(N)]
    W, rows = {}, []
    for an, mk in AG.items():
        ok = cs = 0; tt = time.perf_counter(); dn = 0; w = []
        for i, p in enumerate(ps):
            ag = mk(p, random.Random(i)); wi = 0
            for g in range(G):
                o, c = play(p, ag, random.Random(i * 10007 + g)); dn += c
                if o: ok += 1; cs += c; wi += 1
            w.append(wi)
        W[an] = w; n = N * G; dt = time.perf_counter() - tt
        xs = f"{sum(evalp(p, mk(p, random.Random(0)), uni=an == 'Random') for p in ps) / N:.1%}" if t == 'S' else '-'
        rows.append((an, f'{ok / n:.1%}', f'±{ci(ok, n):.1%}', xs, f'{cs / ok:.2f}' if ok else '-', f'{dt / dn * 1e3:.2f}', f'{dt:.1f}'))
    if t == 'S':
        ex = [exact(p)(p.s0) for p in ps]
        rows.append(('Exact optimal policy', '-', '-', f'{sum(ex) / N:.1%}', '-', '-', '-'))
    c = CFG['tiers'][t]
    tab(f"[S2] Tier {t} ({c['nb']} beans × {c['Q']} quarters), visit success probability {PV}, {N} instances × {G} games = {N * G} games per opponent",
        ('Opponent', 'Simulated success', '95%CI', 'Exact success prob.', 'Avg slots when successful', 'ms per decision', 'Total s'), rows)
    e = W[EM]
    rows = [(b, sum(x > y for x, y in zip(e, W[b])), sum(x == y for x, y in zip(e, W[b])), sum(x < y for x, y in zip(e, W[b])))
            for b in AG if b != EM]
    tab(f'[S3] Tier {t}, per instance: number of instances where Expectimax succeeded in more / the same / fewer of the {G} games than the opponent', ('Opponent', 'Expectimax more', 'Same', 'Expectimax fewer'), rows)


if __name__ == '__main__':
    tests()
    for t in sys.argv[1:] or 'SML':
        tt = time.perf_counter(); tier(t); print(f'  (tier {t} took {time.perf_counter() - tt:.1f}s)')
    print(f'\nTotal time {time.perf_counter() - T0:.1f}s')
