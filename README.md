# SearchRivalCS4100

This is my CS 4100 course project for Fall 2026, where I plan the moves of a rival official as a search problem.

In my game "Heart of a Public Servant", a career simulator about local officials in China, the NPC rivals who compete with the player for a promotion only follow fixed rules, so the player does not really face a rival with a strategy. In this project I turn the problem the rival faces into a search problem that works a lot like Pacman eating dots. The rival has a fixed number of quarters, each quarter has 3 time slots, and every action uses one slot to raise a relationship or a skill. A bean is a bonus condition with a time window, and when the rival meets the condition inside that window it eats the bean and gains its points. The goal is to reach a shortlisting score of 40 before the last quarter ends, and the path cost is the number of slots used.

I compare BFS, UCS and A\* with four heuristics, and I check every heuristic for admissibility and consistency on all reachable states of the small instances. I also test two state abstractions, one that is lossy and one that loses no information. After that I add a stochastic version where a visit only succeeds with probability 0.6, and I compare a depth limited Expectimax rival with a random rival, a greedy rival and a rival that replans with A\* before every step.

The last part is a race against a player. The rival and the player share the same beans and the same clock, they take turns inside every time slot, and a bean belongs to whoever meets its condition first, so the first one to reach 40 wins. Here I play five rivals against two kinds of player, a greedy player and a player that replans with A\*. Three of the rivals run Expectimax over one round, and they differ only in how they model the player. The first treats the player as absent, the second assumes the player is greedy, and the third assumes the worst case.

## Requirements

Everything runs on the Python 3 standard library, and I developed it on Python 3.14. There are no third party packages, and the code does not depend on the game. `make_fig.py` writes the three figures as SVG files, and I exported the PDF and PNG versions from those files with headless Microsoft Edge.

## How to run

```
python run.py          # deterministic experiments, about 42 s
python run_stoch.py    # stochastic experiments, about 20 s
python run_adv.py      # race against a player, about 40 s
python test_core.py    # 6 known-answer tests (pytest also works)
python test_stoch.py   # 4 known-answer tests
python test_adv.py     # 4 known-answer tests for the race
python make_fig.py     # rebuild the three figures from out.txt / out_stoch.txt / out_adv.txt
```

`run.py`, `run_stoch.py` and `run_adv.py` print their tables in the same format as `out.txt`, `out_stoch.txt` and `out_adv.txt`, and every number in the report comes from those three saved files. In the `[S3]` tables, "Expectimax" means the Expectimax rival with search depth 2.

## Files

| File | Contents | Report section |
|---|---|---|
| `core.py` | Config dict `CFG`, simulator `P`, instance generator `gen`, BFS, UCS, A\*, heuristics h0–h3, both abstractions, exact h\* and the admissibility and consistency check | 2 Problem Formulation, 3 Simulator, 4 Methods |
| `test_core.py` | 6 deterministic tests with known answers, including the shared bean case that shows h2 overestimates | 3 Simulator and Tests |
| `run.py` | Heuristic check, comparison on the three sizes, abstraction comparison | 5 Experiments, 6 Analysis |
| `out.txt` | Saved output of `run.py`, with the node limit at 15000 | 5, 6 |
| `stoch.py` | Stochastic version with failed visits, the random, greedy, replanning A\* and Expectimax rivals, the exact optimal value and exact policy evaluation | 4 Methods |
| `test_stoch.py` | 4 stochastic tests with known answers, for example P = 1 − 0.4³ for one needed visit in three tries | 3 Simulator and Tests |
| `run_stoch.py` | 1000 games per rival per size | 5 Experiments, 6 Analysis |
| `out_stoch.txt` | Saved output of `run_stoch.py` | 5, 6 |
| `adv.py` | Race version where the rival and a player share beans and time, with the greedy and replanning A\* policies for either side and the Expectimax rival with three player models | 4 Methods |
| `test_adv.py` | 4 race tests with known answers, for example that the first mover takes a shared bean | 3 Simulator and Tests |
| `run_adv.py` | 400 games per rival per setting, plus paired sign tests on the same games | 5 Experiments, 6 Analysis |
| `out_adv.txt` | Saved output of `run_adv.py` | 5, 6 |
| `make_fig.py` | Draws the three figures from the saved outputs | 5 Experiments |
| `fig_det.pdf`, `.png`, `.svg` | Average nodes expanded by algorithm and instance size, on a log scale, from `out.txt` | 5 Experiments, 6 Analysis |
| `fig_stoch.pdf`, `.png`, `.svg` | Success rate by rival and instance size, from `out_stoch.txt` | 5 Experiments, 6 Analysis |
| `fig_adv.pdf`, `.png`, `.svg` | Rival win rate in the race by rival, player and instance size, from `out_adv.txt`. The PDF files are the ones used in LaTeX | 5 Experiments, 6 Analysis |

## Random seeds

All runs are deterministic, so rerunning them reproduces every number in `out.txt`, `out_stoch.txt` and `out_adv.txt` except the timings. Instances come from `gen(tier, seed)` with `seed = 1000 * (ord(tier) - 60) + s` for `s` from 0 to 19, which means the small size uses seeds 23000 to 23019, the medium size uses 17000 to 17019 and the large size uses 16000 to 16019. The deterministic, stochastic and race experiments use the same 20 instances per size, while the heuristic check uses a separate set of 20 small instances from `gen('S', 1000 + s)`.

In the stochastic games, the visit outcomes in game `g` on instance `i` come from `random.Random(i * 10007 + g)`, and every rival gets the same stream, so a difference between two rivals in the same game cannot come from luckier draws. The random rival picks its moves with `random.Random(i)`, and the greedy rival uses the same generator when it has no bean left to chase.

The race games use the same visit stream `random.Random(i * 10007 + g)` for every rival, and the player draws its own choices from `random.Random(i + 500)`. The rival moves first in the even games and the player moves first in the odd games, because whoever moves first has a clear advantage when both chase the same bean. The race only runs on the small and medium sizes, since the A\* player makes the large size take too long for a run of under a minute.

## Relation to the game

The game is a separate project that existed before this course, and it is not in this repository. What I model here is a simplified version of its competition for promotion, with relationships, three skill lines, time slots and a score threshold. The numbers in `CFG`, which are +10 per visit, +8 per skill action, 3 slots per quarter and a threshold of 40, are my own simplification for this project and are not the values in the configuration of the game.
