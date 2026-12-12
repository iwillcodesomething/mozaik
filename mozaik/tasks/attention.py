"""Sustained attention task (McGaughy & Sarter 1995; distractor version,
dSAT, Sarter et al.). Simulated at 25 ms resolution.

Each trial lasts 1.5 s. On signal trials a brief signal appears 0.5 s in,
for 25, 50 or 500 ms. The PFC reports 'signal' if its evidence
accumulator crosses threshold during the trial. Non-signal trials measure
false alarms. A distractor (flashing house light) may be on the whole trial.
"""
from __future__ import annotations

import numpy as np

DT = 0.025
ONSET = 0.5
T_TRIAL = 1.5
DURATIONS = (0.025, 0.05, 0.5)


def trial(brain, duration=None, distractor=False):
    """Returns (said_signal, mean acetylcholine level during the trial)."""
    brain.reset()
    n = int(round(T_TRIAL / DT))
    ach = []
    for i in range(n):
        t = i * DT
        on = duration is not None and ONSET <= t < ONSET + duration - 1e-9
        out = brain.step({"signal": 1.0 if on else 0.0,
                          "distractor": 1.0 if distractor else 0.0,
                          "task_demand": 1.0})
        ach.append(brain.field.level["acetylcholine"])
    return bool(out["pfc"]["detect"]), float(np.mean(ach))


def session(brain, rng, n_per_duration=60, n_blank=180, distractor=False):
    trials = [d for d in DURATIONS for _ in range(n_per_duration)]
    trials += [None] * n_blank
    rng.shuffle(trials)
    hits = {d: [] for d in DURATIONS}
    fa, ach = [], []
    # a few warm-up trials so attentional effort (ACh) is at task level
    for _ in range(3):
        trial(brain, None, distractor)
    for d in trials:
        said, a = trial(brain, d, distractor)
        ach.append(a)
        (fa if d is None else hits[d]).append(said)
    return ({d: float(np.mean(v)) for d, v in hits.items()},
            float(np.mean(fa)), float(np.mean(ach)))
