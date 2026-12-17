import math, random, sys, time
from core import CFG, gen
from adv import greedy, replan, emx, play
from stoch import PV
from run import tab
from run_stoch import ci
import test_adv

N, G = 20, dict(S=20, M=20)
T0 = time.perf_counter()
RV = {'Greedy': greedy, 'Replanning A*': replan,
      **{f'Expectimax, player model {m}': (lambda m: lambda p, R: emx(p, R, m))(m) for m in ('none', 'greedy', 'worst')}}
PL = {'Greedy': greedy, 'Replanning A*': replan}


def tests():
    rows = []
    for k, f in vars(test_adv).items():
        if k.startswith('test_'):
            try: f(); rows.append((k, 'pass'))
            except AssertionError as e: rows.append((k, f'FAIL {e}'))
    tab('[A1] Known-answer tests, race version', ('Test', 'Result'), rows)


def tier(t):
    ps = [gen(t, 1000 * (ord(t) - 60) + s) for s in range(N)]
    for pn, pm in PL.items():
        rows, O = [], {}
        for rn, rm in RV.items():
            w = [0, 0, 0]; tt = time.perf_counter(); O[rn] = []
            for i, p in enumerate(ps):
                ags = [rm(p, random.Random(i)), pm(p, random.Random(i + 500))]
                for g in range(G[t]):
                    r = play(p, ags, random.Random(i * 10007 + g), g % 2); w[2 if r is None else r] += 1; O[rn].append(r == 0)
            n = N * G[t]
            rows.append((rn, f'{w[0] / n:.1%}', f'±{ci(w[0], n):.1%}', f'{w[1] / n:.1%}', f'{w[2] / n:.1%}', f'{time.perf_counter() - tt:.1f}'))
        c = CFG['tiers'][t]
        tab(f"[A2] Tier {t} ({c['nb']} beans × {c['Q']} quarters), player = {pn}, visit success probability {PV}, "
            f"{N} instances × {G[t]} games = {N * G[t]} games per rival, first move alternates",
            ('Rival', 'Rival wins', '95%CI', 'Player wins', 'Nobody', 'Total s'), rows)
        base = 'Expectimax, player model none'; pr = []
        for b in RV:
            if b == base: continue
            a1 = sum(x and not y for x, y in zip(O[b], O[base])); a2 = sum(y and not x for x, y in zip(O[b], O[base]))
            pr.append((b, a1, a2, f'{(a1 - a2) / math.sqrt(a1 + a2):+.2f}' if a1 + a2 else '-'))
        tab(f'[A3] Tier {t}, player = {pn}, paired on the same games: each rival against "{base}"',
            ('Rival', 'Only this rival wins', 'Only the no-model rival wins', 'Sign test z'), pr)


if __name__ == '__main__':
    tests()
    for t in sys.argv[1:] or 'SM':
        tt = time.perf_counter(); tier(t); print(f'  (tier {t} took {time.perf_counter() - tt:.1f}s)')
    print(f'\nTotal time {time.perf_counter() - T0:.1f}s')
