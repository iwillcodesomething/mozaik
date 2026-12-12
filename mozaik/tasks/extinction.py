"""Pavlovian acquisition, extinction and tests of relapse (Bouton 2004).

A trial is the delay-conditioning trial of ``pavlovian`` with a context
(the box the animal is in) and the time that passed since the last
trial. Contexts are one-hot vectors (A = 0, B = 1, ...). The conditioned
response is read as the ventral-striatal value just after cue onset.
"""
from __future__ import annotations

import numpy as np

from .pavlovian import CUE_ON, REWARD_BIN, T

ITI = 120.0          # s between trials
DAY = 24 * 3600.0
N_CONTEXTS = 4


def ctx(i: int) -> np.ndarray:
    c = np.zeros(N_CONTEXTS)
    c[i] = 1.0
    return c


def trial(brain, context: int, reward: float, elapsed: float = ITI,
          cue_index: int = 0, n_cues: int = 4) -> float:
    """One trial. Returns the conditioned response (value at cue onset)."""
    brain.reset()
    cr = 0.0
    for t in range(T):
        cue = np.zeros(n_cues)
        if CUE_ON <= t < REWARD_BIN:
            cue[cue_index] = 1.0
        world = {"cue": cue, "reward": reward if t == REWARD_BIN else 0.0,
                 "context": ctx(context)}
        if t == 0:
            world["elapsed"] = elapsed
        out = brain.step(world)
        if t == CUE_ON:
            cr = float(out["striatum"]["value"])
    return cr


def block(brain, n: int, context: int, reward: float,
          first_gap: float = ITI) -> np.ndarray:
    return np.array([trial(brain, context, reward,
                           elapsed=first_gap if i == 0 else ITI)
                     for i in range(n)])


def acquisition_trials_to(crs: np.ndarray, level: float) -> int:
    """First trial (1-based) whose CR reaches ``level``; len+1 if never."""
    hit = np.nonzero(crs >= level)[0]
    return int(hit[0]) + 1 if hit.size else len(crs) + 1
