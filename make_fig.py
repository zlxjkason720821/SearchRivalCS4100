import re

SRC, OUT = 'out_stoch.txt', 'fig_stoch.svg'
SER = [('Random', 'Random', '#257de0'), ('Greedy', 'Greedy', '#f47230'),
       ('Replanning A*', 'Replanning A*', '#00b894'), ('Expectimax_d2', 'Expectimax (depth 2)', '#f2a600')]
TN = dict(S='Small: 5 beans × 3 quarters', M='Medium: 5 beans × 5 quarters', L='Large: 6 beans × 8 quarters')


def load():
    D, t, opt = {}, None, None
    for l in open(SRC, encoding='utf-8'):
        m = re.match(r'\[S2\] Tier (\w)', l)
        if m: t = m.group(1); continue
        if l.startswith('['): t = None; continue
        c = re.split(r' {2,}', l.strip())
        if t and c[0] in dict((a, 1) for a, *_ in SER):
            D[t, c[0]] = (float(c[1][:-1]), float(c[2][1:-1]))
        if t == 'S' and c[0] == 'Exact optimal policy': opt = float(c[3][:-1])
    return D, opt


def svg(D, opt):
    W, H, L, R, T, B = 640, 364, 48, 12, 78, 48
    pw, ph = W - L - R, H - T - B
    y = lambda v: T + ph * (1 - v / 100)
    gw, bw, gap = pw / 3, 22, 2
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{L}" y="22" font-size="15" font-weight="600" fill="#191919">Success rate before the deadline, by opponent and instance size</text>',
         f'<text x="{L}" y="40" font-size="11.5" fill="#666666">Visits succeed with probability 0.6; 1,000 games per opponent per size; whiskers = 95% CI</text>']
    lx = L
    for _, nm, col in SER:
        o.append(f'<rect x="{lx}" y="51" width="10" height="10" rx="2" fill="{col}"/>'
                 f'<text x="{lx + 14}" y="60" font-size="11.5" fill="#191919">{nm}</text>')
        lx += 14 + len(nm) * 6.1 + 18
    for v in range(0, 101, 25):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e5e5e5" stroke-width="1"/>'
                 f'<text x="{L - 6}" y="{y(v) + 4:.1f}" font-size="11" fill="#666666" text-anchor="end">{v}%</text>')
    for gi, t in enumerate('SML'):
        cx = L + gw * (gi + .5); x0 = cx - (len(SER) * bw + (len(SER) - 1) * gap) / 2
        for si, (k, _, col) in enumerate(SER):
            v, e = D[t, k]; x = x0 + si * (bw + gap); yt = y(v); r = 4
            o.append(f'<path d="M{x:.1f},{y(0):.1f} V{yt + r:.1f} Q{x:.1f},{yt:.1f} {x + r:.1f},{yt:.1f} H{x + bw - r:.1f} '
                     f'Q{x + bw:.1f},{yt:.1f} {x + bw:.1f},{yt + r:.1f} V{y(0):.1f} Z" fill="{col}"><title>{k}, tier {t}: {v}% ± {e}%</title></path>')
            xm = x + bw / 2
            o.append(f'<line x1="{xm:.1f}" x2="{xm:.1f}" y1="{y(min(100, v + e)):.1f}" y2="{y(max(0, v - e)):.1f}" stroke="#191919" stroke-width="1"/>')
            o.append(f'<text x="{xm:.1f}" y="{y(min(100, v + e)) - 4:.1f}" font-size="10" fill="#191919" text-anchor="middle">{v:.0f}</text>')
        o.append(f'<text x="{cx:.1f}" y="{H - B + 18}" font-size="11.5" fill="#191919" text-anchor="middle">{TN[t]}</text>')
        if t == 'S' and opt is not None:
            xa, xb = L + 6, x0 - 6
            o.append(f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{y(opt):.1f}" y2="{y(opt):.1f}" stroke="#666666" stroke-width="1.5"/>')
            o.append(f'<text x="{xa:.1f}" y="{y(opt) - 18:.1f}" font-size="10.5" fill="#666666">exact</text>'
                     f'<text x="{xa:.1f}" y="{y(opt) - 6:.1f}" font-size="10.5" fill="#666666">optimum {opt}%</text>')
    o.append(f'<line x1="{L}" x2="{W - R}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="#999999" stroke-width="1"/>')
    o.append(f'<text x="{L}" y="{H - 8}" font-size="10.5" fill="#666666">Bar labels: simulated success rate (%). Data: out_stoch.txt; Expectimax depths 1 and 3 are in the table.</text>')
    o.append('</svg>')
    return '\n'.join(o)


if __name__ == '__main__':
    D, opt = load()
    open(OUT, 'w', encoding='utf-8').write(svg(D, opt))
    print(OUT, len(D), 'bars, optimum', opt)
