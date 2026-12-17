import math, re

C5 = ('#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac')
TN = dict(S='Small: 5 beans × 3 quarters', M='Medium: 5 beans × 5 quarters', L='Large: 6 beans × 8 quarters')
AT = [('Greedy', 'Greedy'), ('Replanning A*', 'Replanning A*'), ('Expectimax, player model none', 'EM, no model'),
      ('Expectimax, player model greedy', 'EM, greedy model'), ('Expectimax, player model worst', 'EM, worst case')]
ST = [('Random', 'Random'), ('Greedy', 'Greedy'), ('Replanning A*', 'Replanning A*'), ('Expectimax_d2', 'Expectimax (depth 2)')]
DT = [('bfs', 'BFS'), ('ucs', 'UCS (= A* with h0)'), ('A*h1', 'A* h1'), ('A*h2', 'A* h2'), ('A*h3', 'A* h3')]


def rows(fn, tag):
    t = None
    for l in open(fn, encoding='utf-8'):
        m = re.match(re.escape(tag) + r' Tier (\w)', l)
        if m: t = m.group(1); continue
        if l.startswith('['): t = None; continue
        if t and l.strip() and not l.startswith('-'): yield t, re.split(r' {2,}', l.strip())


def load_stoch():
    D, opt = {}, None
    names = {k for k, _ in ST}
    for t, c in rows('out_stoch.txt', '[S2]'):
        if c[0] in names: D[t, c[0]] = (float(c[1][:-1]), float(c[2][1:-1]))
        if t == 'S' and c[0] == 'Exact optimal policy': opt = float(c[3][:-1])
    return D, opt


def load_det():
    D, lim = {}, None
    names = {k for k, _ in DT}
    for l in open('out.txt', encoding='utf-8'):
        m = re.search(r'expansion limit (\d+)', l)
        if m: lim = int(m.group(1))
    for t, c in rows('out.txt', '[3]'):
        if c[0] in names: D[t, c[0]] = (float(c[6]), c[1])
    return D, lim


def frame(W, H, L, R, title, sub, ser, foot):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{L}" y="22" font-size="15" font-weight="600" fill="#191919">{title}</text>',
         f'<text x="{L}" y="40" font-size="11.5" fill="#666666">{sub}</text>']
    lx = L
    for (_, nm), col in zip(ser, C5):
        o.append(f'<rect x="{lx}" y="51" width="10" height="10" rx="2" fill="{col}"/>'
                 f'<text x="{lx + 14}" y="60" font-size="11.5" fill="#191919">{nm}</text>')
        lx += 14 + len(nm) * 6.1 + 18
    o.append(f'<text x="{L}" y="{H - 8}" font-size="10.5" fill="#666666">{foot}</text>')
    return o


def bars(o, W, H, L, R, T, B, ser, D, y, lab, err=False, bw=22, gap=2, groups=None):
    groups = groups or [(t, TN[t]) for t in 'SML']
    pw = W - L - R; gw = pw / len(groups); X0 = {}
    for gi, (t, gl) in enumerate(groups):
        cx = L + gw * (gi + .5); x0 = cx - (len(ser) * bw + (len(ser) - 1) * gap) / 2; X0[t] = x0
        for si, ((k, _), col) in enumerate(zip(ser, C5)):
            v = D[t, k][0]; x = x0 + si * (bw + gap); yt = y(v); yb = H - B; r = min(4, (yb - yt) / 2)
            o.append(f'<path d="M{x:.1f},{yb:.1f} V{yt + r:.1f} Q{x:.1f},{yt:.1f} {x + r:.1f},{yt:.1f} H{x + bw - r:.1f} '
                     f'Q{x + bw:.1f},{yt:.1f} {x + bw:.1f},{yt + r:.1f} V{yb:.1f} Z" fill="{col}"><title>{k}, tier {t}: {lab(v)}</title></path>')
            xm, top = x + bw / 2, yt
            if err:
                e = D[t, k][1]; top = y(min(100, v + e))
                o.append(f'<line x1="{xm:.1f}" x2="{xm:.1f}" y1="{top:.1f}" y2="{y(max(0, v - e)):.1f}" stroke="#191919" stroke-width="1"/>')
            o.append(f'<text x="{xm:.1f}" y="{top - 4:.1f}" font-size="10" fill="#191919" text-anchor="middle" stroke="#ffffff" stroke-width="3" paint-order="stroke">{lab(v)}</text>')
        o.append(f'<text x="{cx:.1f}" y="{H - B + 18}" font-size="11.5" fill="#191919" text-anchor="middle">{gl}</text>')
    o.append(f'<line x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}" stroke="#999999" stroke-width="1"/>')
    return X0


def grid(o, W, L, R, ticks, y):
    for v, s in ticks:
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e5e5e5" stroke-width="1"/>'
                 f'<text x="{L - 6}" y="{y(v) + 4:.1f}" font-size="11" fill="#666666" text-anchor="end">{s}</text>')


def fig_stoch():
    D, opt = load_stoch()
    W, H, L, R, T, B = 640, 364, 48, 12, 78, 48
    y = lambda v: T + (H - T - B) * (1 - v / 100)
    o = frame(W, H, L, R, 'Success rate before the deadline, by opponent and instance size',
              'Visits succeed with probability 0.6; 1,000 games per opponent per size; whiskers = 95% CI', ST,
              'Bar labels: simulated success rate (%). Data: out_stoch.txt; Expectimax depths 1 and 3 are in the table.')
    grid(o, W, L, R, [(v, f'{v}%') for v in range(0, 101, 25)], y)
    X0 = bars(o, W, H, L, R, T, B, ST, D, y, lambda v: f'{v:.0f}', err=True)
    if opt is not None:
        xa, xb = L + 6, X0['S'] - 6
        o.append(f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{y(opt):.1f}" y2="{y(opt):.1f}" stroke="#666666" stroke-width="1.5"/>'
                 f'<text x="{xa:.1f}" y="{y(opt) - 18:.1f}" font-size="10.5" fill="#666666">exact</text>'
                 f'<text x="{xa:.1f}" y="{y(opt) - 6:.1f}" font-size="10.5" fill="#666666">optimum {opt}%</text>')
    return o + ['</svg>']


def fig_det():
    D, lim = load_det()
    W, H, L, R, T, B = 640, 364, 48, 12, 78, 48
    lo, hi = 1, 10 ** 4.8
    y = lambda v: T + (H - T - B) * (1 - (math.log10(max(v, lo)) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)))
    lab = lambda v: f'{v / 1000:.1f}K' if v >= 1000 else f'{v:.0f}'
    o = frame(W, H, L, R, 'Average nodes expanded, by algorithm and instance size (log scale)',
              f'20 instances per size; capped at {lim:,} expansions, so blind-search bars on M and L are lower bounds', DT,
              'Bar labels: average nodes expanded. A* h2 overestimates (not admissible); its low count comes with non-optimal plans.')
    grid(o, W, L, R, [(1, '1'), (10, '10'), (100, '100'), (1000, '1K'), (10000, '10K')], y)
    o.append(f'<line x1="{L}" x2="{W - R}" y1="{y(lim):.1f}" y2="{y(lim):.1f}" stroke="#666666" stroke-width="1.5"/>'
             f'<text x="{L + 6}" y="{y(lim) - 5:.1f}" font-size="10.5" fill="#666666">expansion limit {lim:,}</text>')
    bars(o, W, H, L, R, T, B, DT, D, y, lab, bw=20, gap=9)
    return o + ['</svg>']


def load_adv():
    D, t = {}, None
    for l in open('out_adv.txt', encoding='utf-8'):
        m = re.match(r'\[A2\] Tier (\w) .*player = ([^,]+),', l)
        if m: t = m.group(1) + m.group(2); continue
        if l.startswith('['): t = None; continue
        c = re.split(r' {2,}', l.strip())
        if t and c[0] in {k for k, _ in AT}: D[t, c[0]] = (float(c[1][:-1]), float(c[2][1:-1]))
    return D


def fig_adv():
    D = load_adv()
    W, H, L, R, T, B = 640, 364, 48, 12, 78, 48
    y = lambda v: T + (H - T - B) * (1 - v / 100)
    gs = [('SGreedy', 'Small, vs greedy player'), ('SReplanning A*', 'Small, vs A* player'),
          ('MGreedy', 'Medium, vs greedy player'), ('MReplanning A*', 'Medium, vs A* player')]
    o = frame(W, H, L, R, 'Rival win rate in the race against a player, by rival and setting',
              'Visits succeed with probability 0.6; 400 games per bar; first move alternates; whiskers = 95% CI', AT,
              'EM = Expectimax over one round, with the player modelled as absent, greedy, or worst case. Data: out_adv.txt.')
    grid(o, W, L, R, [(v, f'{v}%') for v in range(0, 101, 25)], y)
    bars(o, W, H, L, R, T, B, AT, D, y, lambda v: f'{v:.0f}', err=True, bw=20, gap=2, groups=gs)
    return o + ['</svg>']


if __name__ == '__main__':
    for fn, f in (('fig_stoch.svg', fig_stoch), ('fig_det.svg', fig_det), ('fig_adv.svg', fig_adv)):
        open(fn, 'w', encoding='utf-8').write('\n'.join(f())); print(fn)
