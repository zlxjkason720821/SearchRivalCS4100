from core import P, bfs, ucs, astar, HS, h2, h3, kA, kB

E, M, O = 3, 4, 5


def algs(p):
    yield 'bfs', bfs(p)
    yield 'ucs', ucs(p)
    for k, h in HS.items(): yield k, astar(p, h)
    yield 'bfsA', bfs(p, key=kA(p))
    yield 'h3A', astar(p, h3, key=kA(p))


def same(p, c, nope=()):
    for k, r in algs(p):
        if k in nope: continue
        assert r['c'] == c, (k, r)
        if c is not None:
            x, g = p.run(r['pl']); assert p.ok(x) and g == c, (k, r)


def test_one_visit():
    same(P([(((0, 10),), 40, 1, 8)]), 1)


def test_two_lines():
    same(P([(((E, 16), (M, 8)), 40, 1, 8)]), 3)


def test_window():
    same(P([(((1, 10),), 40, 3, 3)], Q=3), 3)


def test_deadline():
    same(P([(((E, 24),), 40, 1, 1)], Q=3), 3)
    same(P([(((E, 32),), 40, 1, 1)], Q=3), None)


def test_impossible():
    same(P([(((0, 100),), 40, 1, 1)], Q=1), None)


def test_shared():
    p = P([(((E, 16),), 20, 1, 8), (((E, 16), (M, 8)), 20, 1, 8)])
    same(p, 3, nope=('h2',))
    assert h2(p, p.s0) == 5 and h3(p, p.s0) == 3


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); n += 1; print('ok', k)
    print(n, 'passed')
