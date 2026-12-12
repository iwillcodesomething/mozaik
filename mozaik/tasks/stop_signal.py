"""Stop-signal task (Logan & Cowan 1984), simulated at 1 ms resolution."""
from __future__ import annotations

import numpy as np


def stop_trial(brain, ssd=None, t_max=1.5):
    """Returns (responded, rt_seconds). ssd=None means a go trial."""
    brain.reset()
    dt = brain.dt
    n = int(t_max / dt)
    for i in range(n):
        t = i * dt
        world = {"go_cue": 1.0}
        if ssd is not None and t >= ssd:
            world["stop_cue"] = 1.0
        out = brain.step(world)
        if out["striatum"]["response"]:
            return True, out["striatum"]["rt"]
    return False, None


def run_session(brain, rng, n_go=300, ssds=(0.1, 0.2, 0.3, 0.4, 0.5),
                n_per_ssd=40):
    trials = [None] * n_go + [s for s in ssds for _ in range(n_per_ssd)]
    rng.shuffle(trials)
    go_rts, sig = [], {s: [] for s in ssds}
    for ssd in trials:
        responded, rt = stop_trial(brain, ssd)
        if ssd is None:
            if responded:
                go_rts.append(rt)
        else:
            sig[ssd].append(rt if responded else None)
    return np.array(go_rts), sig


def ssrt_integration(go_rts, sig):
    """Integration method, averaged over SSDs with 0.1 < p(respond) < 0.9."""
    est = []
    for ssd, rts in sig.items():
        p = np.mean([r is not None for r in rts])
        if 0.1 < p < 0.9:
            est.append(np.quantile(go_rts, p) - ssd)
    return float(np.mean(est)) if est else float("nan")
