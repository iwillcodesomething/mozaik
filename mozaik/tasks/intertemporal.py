"""Intertemporal choice: smaller-sooner vs larger-later offers."""
from __future__ import annotations

import numpy as np


def choose(brain, offers):
    brain.reset()
    out = brain.step({"offers": np.asarray(offers, dtype=float)})
    return out["striatum"]["choice"], out["striatum"]["choice_probs"]


def p_immediate(brain, now_amount, later_amount, delay):
    """Probability of choosing the immediate offer, as computed by the
    basal ganglia for this offer pair."""
    return float(choose(brain, [[now_amount, 0.0], [later_amount, delay]])[1][0])


def indifference_curve(brain, delays, later_amount=100.0, step=1.0):
    """Immediate amount at which the immediate offer is chosen half of the
    time, for each delay (linear interpolation of the choice curve)."""
    amounts = np.arange(0.0, later_amount + 1e-9, step)
    points = []
    for d in delays:
        p = np.array([p_immediate(brain, x, later_amount, d) for x in amounts])
        points.append(float(np.interp(0.5, p, amounts)))
    return np.array(points)
