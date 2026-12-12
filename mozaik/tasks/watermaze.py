"""Morris water maze (Morris 1984).

A circular pool (radius 1 m) with a hidden platform (radius 0.15 m) in
the north-east quadrant. Each step lasts 0.5 s; the animal swims 0.15 m
in the chosen heading, blended with its previous heading (swimming has
momentum). Trials start at one of four edge points and end on the
platform (reward 1) or after 60 s. A probe trial removes the platform
and counts time in each quadrant.
"""
from __future__ import annotations

import numpy as np

RADIUS = 1.0
PLATFORM = np.array([0.45, 0.45])
PLAT_R = 0.15
STEP_S = 0.5
SPEED = 0.15                 # m per step (0.3 m/s)
MAX_STEPS = 120              # 60 s
N_HEAD = 8
HEADINGS = np.array([[np.cos(a), np.sin(a)]
                     for a in np.arange(N_HEAD) * 2 * np.pi / N_HEAD])
STARTS = 0.95 * np.array([[0, 1], [1, 0], [0, -1], [-1, 0]], dtype=float)
MOMENTUM = 0.5


def _move(pos, head):
    new = pos + SPEED * head
    r = np.linalg.norm(new)
    if r > RADIUS - 0.02:
        new = new / r * (RADIUS - 0.02)
    return new


def swim(brain, start, platform=True, rng=None, record=False):
    """One trial. Returns (latency in s, path) ."""
    brain.reset()
    pos = np.array(start, dtype=float)
    head = -pos / (np.linalg.norm(pos) + 1e-12)
    path = [pos.copy()]
    for t in range(MAX_STEPS):
        out = brain.step({"position": pos, "nav": N_HEAD})
        a = out["striatum"]["choice"]
        h = MOMENTUM * head + (1 - MOMENTUM) * HEADINGS[a]
        head = h / (np.linalg.norm(h) + 1e-12)
        pos = _move(pos, head)
        path.append(pos.copy())
        if platform and np.linalg.norm(pos - PLATFORM) < PLAT_R:
            brain.step({"position": pos, "reward": 1.0})
            return (t + 1) * STEP_S, np.array(path)
    if platform:
        brain.step({"position": pos, "reward": 0.0})
    return MAX_STEPS * STEP_S, np.array(path)


def explore(brain, rng, n_steps=400):
    """Free swim with no platform before training, so place fields form
    (handling and habituation)."""
    pos = np.zeros(2)
    head = np.array([1.0, 0.0])
    brain.reset()
    for _ in range(n_steps):
        brain.step({"position": pos})
        a = rng.normal(size=2)
        h = 0.7 * head + 0.3 * a / np.linalg.norm(a)
        head = h / np.linalg.norm(h)
        pos = _move(pos, head)


def train(brain, rng, days=5, per_day=4):
    lat = []
    for d in range(days):
        for i in rng.permutation(4)[:per_day]:
            lat.append(swim(brain, STARTS[i], rng=rng)[0])
    return np.array(lat)


def probe(brain, rng, start_index=2):
    """Platform removed; fraction of time in each quadrant (NE first)."""
    _, path = swim(brain, STARTS[start_index], platform=False, rng=rng)
    x, y = path[1:, 0], path[1:, 1]
    q = np.array([np.mean((x > 0) & (y > 0)), np.mean((x < 0) & (y > 0)),
                  np.mean((x < 0) & (y < 0)), np.mean((x > 0) & (y < 0))])
    return q, path
