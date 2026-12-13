"""Pavlovian fear conditioning (tone -> footshock), extinction and relapse.

Same trial layout as ``pavlovian`` (dt = 0.1 s): tone on in bins 5-19,
shock in bin 20 if delivered. Contexts (boxes) are one-hot vectors as in
``extinction``. Freezing is read from the amygdala's conditioned output:
during the tone for cue tests, during the first 0.5 s (before any tone)
for context tests. Output 1.0 is read as 100 % freezing.
"""
from __future__ import annotations

from typing import Sequence

import numpy as np

from .extinction import DAY, ITI, ctx
from .pavlovian import CUE_ON, REWARD_BIN, T

SHOCK_BIN = REWARD_BIN


def trial(brain, context: int, shock: float, elapsed: float = ITI,
          cues: Sequence[int] = (0,), n_cues: int = 4, tone: bool = True,
          pattern=None) -> dict:
    """One trial. ``pattern`` (optional): an episodic pattern stored by the
    hippocampus at the moment of the shock (what happened, for later
    recall). Returns tone and context freezing."""
    brain.reset()
    fear = np.zeros(T)
    for t in range(T):
        cue = np.zeros(n_cues)
        if tone and CUE_ON <= t < SHOCK_BIN:
            cue[list(cues)] = 1.0
        world = {"cue": cue, "shock": shock if t == SHOCK_BIN else 0.0,
                 "context": ctx(context)}
        if t == 0:
            world["elapsed"] = elapsed
        if pattern is not None and t == SHOCK_BIN:
            world["pattern"] = pattern
            world["encode"] = 1.0
        out = brain.step(world)
        fear[t] = out["amygdala"]["fear"]
    return {"tone": float(fear[CUE_ON:SHOCK_BIN].mean()),
            "context": float(fear[:CUE_ON].mean())}


def block(brain, n: int, context: int, shock: float, first_gap: float = ITI,
          key: str = "tone", **kw) -> np.ndarray:
    return np.array([trial(brain, context, shock,
                           elapsed=first_gap if i == 0 else ITI, **kw)[key]
                     for i in range(n)])


def freezing(x):
    """Conditioned output -> per cent freezing."""
    return 100.0 * np.clip(x, 0.0, 1.0)
