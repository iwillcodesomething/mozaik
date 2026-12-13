"""Horizon task (Wilson, Geana, White, Ludvig & Cohen 2014). Two slot
machines pay noisy points (sd 8). Four forced plays show 1 sample of one
machine and 3 of the other ("unequal information"); then the player
chooses freely, with 1 or 6 choices left in the game. Only the first free
choice is analysed."""
from __future__ import annotations

import numpy as np

SD = 8.0
DIFFS = np.array([-20, -12, -8, -4, 4, 8, 12, 20], dtype=float)


def game(brain, rng, horizon: int, diff: float):
    """``diff`` = mean(less known machine) - mean(better known machine).
    Returns 1 if the less known (more informative) machine is chosen."""
    brain.reset()
    base = rng.choice([40.0, 60.0])
    mu = np.array([base + diff, base])      # machine 0 is the less known one
    if rng.random() < 0.5:
        mu, swap = mu[::-1], True
    else:
        swap = False
    info = 1 if swap else 0
    other = 1 - info
    samples = [[], []]
    samples[info] = list(rng.normal(mu[info], SD, 1))
    samples[other] = list(rng.normal(mu[other], SD, 3))
    # two looks at the same display: the ACC's information bonus is
    # computed after the striatum in the processing order, so it reaches
    # the choice on the second step (deliberation before the press)
    w = {"samples": samples, "horizon": float(horizon), "options": 2}
    brain.step(w)
    out = brain.step(w)
    return int(out["striatum"]["choice"] == info)


def session(brain, rng, n_per_cell=20):
    rows = []
    for h in (1, 6):
        for d in DIFFS:
            for _ in range(n_per_cell):
                rows.append((h, d, game(brain, rng, h, d)))
    return np.array(rows)
