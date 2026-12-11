import random
from core import P
from stoch import exact, emax, replan, greedy, play

E = 3


def close(a, b): return abs(a - b) < 1e-9


def test_one_visit_three_tries():
    p = P([(((0, 10),), 40, 1, 1)], Q=1)
    assert close(exact(p)(p.s0), 1 - .4 ** 3)


def test_two_visits_three_tries():
    p = P([(((0, 20),), 40, 1, 1)], Q=1)
    assert close(exact(p)(p.s0), .6 ** 3 + 3 * .6 ** 2 * .4)


def test_sure_skill():
    p = P([(((E, 16),), 40, 1, 1)], Q=1)
    assert close(exact(p)(p.s0), 1)
    for mk in (emax, replan, greedy):
        assert play(p, mk(p, random.Random(0)), random.Random(0)) == (True, 2)


def test_pv1_matches_det():
    p = P([(((0, 20), (E, 8)), 40, 1, 2)], Q=2)
    assert close(exact(p, pv=1)(p.s0), 1)
    assert play(p, emax(p, None, pv=1, d=3), random.Random(0), pv=1) == (True, 3)


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); n += 1; print('ok', k)
    print(n, 'passed')
