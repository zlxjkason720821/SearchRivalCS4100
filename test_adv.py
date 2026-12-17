import random
from core import P
from adv import greedy, emx, play, start, step, win

E, M = 3, 4


def one_bean(): return P([(((E, 8),), 40, 1, 1)], Q=1)


def test_first_mover_takes_shared_bean():
    p = one_bean()
    for f in (0, 1):
        ags = [greedy(p, random.Random(0)), greedy(p, random.Random(1))]
        assert play(p, ags, random.Random(0), f) == f


def test_taken_bean_stays_with_owner():
    p = P([(((E, 8),), 20, 1, 3), (((M, 8),), 30, 1, 3)], Q=3)
    x = step(p, start(p), E)
    x = step(p, x, E)
    assert x[3] == (1, 0) and x[2][1][E] == 8


def test_emx_takes_sure_win():
    p = one_bean()
    for m in ('none', 'greedy', 'worst'):
        assert emx(p, None, m)(start(p)) == E


def test_no_winner_when_out_of_time():
    p = P([(((0, 100),), 40, 1, 1)], Q=1)
    ags = [greedy(p, random.Random(0)), greedy(p, random.Random(1))]
    assert play(p, ags, random.Random(0)) is None


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); n += 1; print('ok', k)
    print(n, 'passed')
