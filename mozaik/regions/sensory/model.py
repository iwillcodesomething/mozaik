"""Placeholder sensory/contextual input (to be replaced in V5 by thalamus and
sensory cortex, and in V3 by hippocampal time/context cells).

It turns the world's cue vector into a temporal basis: a 'complete serial
compound' (CSC), i.e. one feature per (cue, time-since-onset) pair, active
while the cue is present. This is the standard representation under which
temporal-difference learning reproduces dopamine recordings
(Schultz, Dayan & Montague 1997; Sutton & Barto 1990).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ...core.region import Port, Region


@dataclass
class SensoryInput(Region):
    n_cues: int = 4
    n_bins: int = 20
    name: str = "sensory"
    full_name: str = "Duyusal/bağlamsal girdi (yer tutucu, V5'te talamus+korteks)"
    references: tuple = ("Sutton & Barto 1990", "Schultz, Dayan & Montague 1997")
    inputs: tuple = (Port("cue", description="cue presence vector"),
                     Port("state", description="discrete task state id"))
    outputs: tuple = (Port("features", description="CSC temporal features"),
                      Port("state_id", description="discrete state id"))
    _t_on: np.ndarray = field(default=None, repr=False)

    def __post_init__(self):
        self.reset()

    @property
    def n_features(self) -> int:
        return self.n_cues * self.n_bins

    def reset(self, rng=None) -> None:
        self._t_on = np.full(self.n_cues, -1, dtype=int)

    def step(self, inputs, field, dt):
        cue = np.zeros(self.n_cues)
        if "cue" in inputs:
            c = np.asarray(inputs["cue"], dtype=float).ravel()
            cue[: len(c)] = c[: self.n_cues]
        feats = np.zeros((self.n_cues, self.n_bins))
        for i in range(self.n_cues):
            if cue[i] > 0:
                self._t_on[i] = self._t_on[i] + 1 if self._t_on[i] >= 0 else 0
                if self._t_on[i] < self.n_bins:
                    feats[i, self._t_on[i]] = 1.0
            else:
                self._t_on[i] = -1
        return {"features": feats.ravel(), "state_id": inputs.get("state")}
