"""Pavlovian (classical) conditioning with delay-conditioning timing.

Trial layout (dt = 0.1 s, 30 bins = 3 s):
    bins 0-4   inter-trial baseline
    bins 5-19  cue on (1.5 s)
    bin 20     reward (cue off), if delivered
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence

import numpy as np

CUE_ON = 5
REWARD_BIN = 20
T = 30


@dataclass
class TrialRecord:
    rate: np.ndarray      # dopamine firing rate (Hz) per bin
    rpe: np.ndarray
    value: np.ndarray     # ventral-striatal value per bin
    rewarded: bool


def run_trial(brain, cues: Sequence[int], reward: float, n_cues: int,
              cue_on: int = CUE_ON, reward_bin: int = REWARD_BIN,
              t_total: int = T) -> TrialRecord:
    brain.reset()
    rate = np.zeros(t_total)
    rpe = np.zeros(t_total)
    value = np.zeros(t_total)
    for t in range(t_total):
        cue = np.zeros(n_cues)
        if cue_on <= t < reward_bin:
            cue[list(cues)] = 1.0
        world = {"cue": cue, "reward": reward if t == reward_bin else 0.0}
        out = brain.step(world)
        rate[t] = out["vta"]["rate"]
        rpe[t] = out["vta"]["rpe"]
        value[t] = out["striatum"]["value"]
    return TrialRecord(rate, rpe, value, reward > 0)


def run_block(brain, n_trials: int, cues: Sequence[int], p_reward: float,
              n_cues: int, rng, magnitude: float = 1.0) -> List[TrialRecord]:
    recs = []
    for _ in range(n_trials):
        r = magnitude if rng.random() < p_reward else 0.0
        recs.append(run_trial(brain, cues, r, n_cues))
    return recs


def cue_response(rec: TrialRecord) -> float:
    """Phasic response at cue onset, Hz above baseline."""
    return rec.rate[CUE_ON] - rec.rate[0]


def reward_response(rec: TrialRecord) -> float:
    return rec.rate[REWARD_BIN] - rec.rate[0]
