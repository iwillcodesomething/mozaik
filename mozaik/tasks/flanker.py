"""Eriksen flanker task: say which way the central arrow points while the
arrows beside it point the same way (congruent) or the other way
(incongruent). The brain runs in 10 ms steps; a trial ends shortly after
the response."""
from __future__ import annotations

import numpy as np

DT = 0.01
MAX_T = 2.0


def trial(brain, target: int, congruent: bool):
    brain.reset()
    acc = brain.regions["acc"]
    flk = target if congruent else 1 - target
    t, rt, choice = 0.0, None, None
    st = brain.regions["striatum"]
    while t < MAX_T:
        out = brain.step({"flanker": (target, flk)})
        t += DT
        s = out["striatum"]
        if s.get("flanker_choice") is not None and rt is None:
            choice, rt = s["flanker_choice"], s["rt"]
        if rt is not None and t >= st._fl_rt + st.fl_post + DT:
            break
    # conflict during this trial (before the next reset clears it)
    return dict(congruent=congruent, correct=choice == target, rt=rt,
                conflict=acc._conf, post=acc._post, control=acc.control)


def session(brain, rng, n=200, p_congruent=0.5):
    rows = []
    for _ in range(n):
        r = trial(brain, int(rng.integers(2)), bool(rng.random() < p_congruent))
        rows.append(r)
    return rows
