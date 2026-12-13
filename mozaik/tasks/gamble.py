"""Mixed gambles (Tom et al. 2007): a 50/50 chance to win G or lose L,
accept or reject. Option 0 is the gamble, option 1 is keeping what you
have (worth 0)."""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

GAINS = np.arange(10, 41, 2, dtype=float)
LOSSES = np.arange(5, 21, 1, dtype=float)


def trial(brain, gain, loss, extra=None):
    brain.reset()
    w = {"prospect": np.array([gain, loss, 0.5]), "options": 2}
    if extra:
        w.update(extra)
    out = brain.step(w)
    return int(out["striatum"]["choice"] == 0), float(out["striatum"]["choice_probs"][0])


def session(brain, rng, reps=1, extra=None):
    rows = []
    for _ in range(reps):
        for g in GAINS:
            for l in LOSSES:
                a, p = trial(brain, g, l, extra)
                rows.append((g, l, a, p))
    return np.array(rows)


def fit_lambda(rows):
    """Logistic regression P(accept) = s(b0 + bG G - bL L); lambda = bL/bG."""
    G, L, y = rows[:, 0], rows[:, 1], rows[:, 2]

    def nll(w):
        z = w[0] + w[1] * G - w[2] * L
        return np.sum(np.logaddexp(0, z) - y * z) + 1e-3 * np.sum(w ** 2)

    w = minimize(nll, np.array([0.0, 0.1, 0.1]), method="L-BFGS-B").x
    return float(w[2] / w[1]) if w[1] > 1e-6 else float("nan"), w
