"""Waiting for a delayed reward (Miyazaki et al. 2014, 2018).

Each trial the agent waits for a reward that normally arrives after
``delay`` seconds. On omission trials (25 %) it never arrives; the
measure is how long the agent waits before giving up. Each 0.1 s step the
basal ganglia choose between waiting and quitting, based on the PFC's
belief that the reward is still coming.
"""
from __future__ import annotations

import numpy as np


def trial(brain, delay=6.0, rewarded=True, stim=0.0, t_max=30.0):
    """Returns the time waited (s); on rewarded trials, the reward time if
    the agent was still waiting."""
    brain.reset()
    dt = brain.dt
    n = int(t_max / dt)
    for i in range(n):
        t = i * dt
        if rewarded and t >= delay:
            brain.step({"reward": 1.0, "raphe_stim": stim})
            return t
        out = brain.step({"waiting": (t, delay), "raphe_stim": stim})
        if out["striatum"]["choice"] == 1:
            return t
    return t_max


def session(brain, rng, n_trials=80, p_omit=0.25, delay=6.0, stim=0.0):
    omitted, rewarded = [], []
    for _ in range(n_trials):
        om = rng.random() < p_omit
        w = trial(brain, delay, not om, stim)
        (omitted if om else rewarded).append(w)
    return np.array(omitted), np.array(rewarded)
