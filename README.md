# SearchRivalCS4100: planning a rival official as a search problem

CS 4100, Fall 2026 — course project.

In my game *Heart of a Public Servant* (a career simulator of Chinese local officials), NPC rivals competing with the player for a promotion follow fixed rules and show no strategy. This project turns the rival's problem into a Pacman-style search problem: within a fixed number of quarters, the rival spends time slots on actions that raise relationships and skills, "eats" bonus conditions (beans) inside their time windows, and tries to reach a shortlist score of 40 before the deadline. It compares BFS, UCS and A\* with four heuristics, checks every heuristic for admissibility and consistency on all reachable states, tests a lossy and a lossless state abstraction, and adds a stochastic version (visits succeed with probability 0.6) solved with depth-limited Expectimax against greedy, random and replanning-A\* opponents.

## Requirements

Python 3 standard library only (developed on Python 3.14). `make_fig.py` writes SVGs; the PDFs and PNGs were exported from it with headless Microsoft Edge. No third-party packages, and no dependency on the game itself.

## How to run

```
python run.py          # deterministic experiments, about 42 s
python run_stoch.py    # stochastic experiments, about 20 s
python test_core.py    # 6 known-answer tests (pytest also works)
python test_stoch.py   # 4 known-answer tests
python make_fig.py     # rebuild fig_det.svg and fig_stoch.svg from out.txt / out_stoch.txt
```

`run.py` and `run_stoch.py` print their tables in English, in the same format as `out.txt` and `out_stoch.txt`. `out.txt` and `out_stoch.txt` are the saved outputs that every number in the report comes from; their labels are in English, and every number is unchanged. In the `[S3]` tables, "Expectimax" means Expectimax_d2.

## Files

| File | Contents | Report section |
|---|---|---|
| `core.py` | Config dict `CFG`, simulator `P`, instance generator `gen`, BFS / UCS / A\*, heuristics h0–h3, abstractions, exact h\* and admissibility / consistency check | 2 Problem Formulation, 3 Simulator, 4 Methods |
| `test_core.py` | 6 deterministic known-answer tests, incl. the shared-bean case showing h2 overestimates | 3 Simulator and Tests |
| `run.py` | Heuristic check, 3-tier comparison, abstraction comparison | 5 Experiments, 6 Analysis |
| `out.txt` | Saved output of `run.py` (node limit 15000) | 5, 6 |
| `stoch.py` | Stochastic version: failed visits, random / greedy / replanning A\* / Expectimax agents, exact optimal value and exact policy evaluation | 4 Methods (stochastic) |
| `test_stoch.py` | 4 stochastic known-answer tests (e.g. P = 1 − 0.4³ for one needed visit in three tries) | 3 Simulator and Tests |
| `run_stoch.py` | 1000 games per opponent per tier | 5 Experiments, 6 Analysis |
| `out_stoch.txt` | Saved output of `run_stoch.py` | 5, 6 |
| `make_fig.py` | Draws both figures from the saved outputs (writes `fig_det.svg` and `fig_stoch.svg`) | 5 Experiments |
| `fig_det.pdf` / `.png` / `.svg` | Average nodes expanded by algorithm and instance size, log scale (from `out.txt`) | 5 Experiments, 6 Analysis |
| `fig_stoch.pdf` / `.png` / `.svg` | Success rate by opponent and instance size (from `out_stoch.txt`); the PDFs are for LaTeX | 5 Experiments, 6 Analysis |

## Random seeds

All runs are deterministic; rerunning reproduces every number in `out.txt` and `out_stoch.txt` except the timings.

- **Instances**: `gen(tier, seed)` with `seed = 1000 * (ord(tier) - 60) + s`, `s = 0..19`, i.e. tier S uses 23000–23019, M uses 17000–17019, L uses 16000–16019. The same 20 instances per tier are used in the deterministic and stochastic experiments.
- **Heuristic check**: 20 separate small-tier instances, `gen('S', 1000 + s)`, `s = 0..19`.
- **Stochastic games**: visit outcomes in game `g` on instance `i` are drawn from `random.Random(i * 10007 + g)`, the same stream for every opponent (common random numbers). Agents that need randomness (the random opponent, and greedy's fallback) use `random.Random(i)`.

## Relation to the game

The game is an existing, separate project and is not included here. This repository models a simplified version of its competition-for-promotion rules: relationships, three skill lines, time slots per quarter and a shortlist threshold. The numbers in `CFG` (+10 per visit, +8 per skill action, 3 slots per quarter, threshold 40) are simplified for the course project and are not the game's real configuration values.
