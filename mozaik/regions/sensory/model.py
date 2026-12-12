"""Placeholder sensory/contextual input (to be replaced in V5 by thalamus and
sensory cortex, and in V3 by hippocampal time/context cells).

V2: a simple detection channel. ``signal`` (0/1) is turned into noisy
evidence. Cortical acetylcholine raises the gain of afferent input and
protects it against distraction (Hasselmo & Giocomo 2006; Sarter et al.
2001): gain scales with acetylcholine, and a distractor adds noise that
acetylcholine divides down. The distractor also competes with the target
for processing (divisive normalization; Reynolds & Heeger 2009), which
acetylcholine counters.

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
    signal_gain: float = 2.5
    noise_sd: float = 1.0
    distractor_noise: float = 0.3
    distractor_suppression: float = 0.8
    name: str = "sensory"
    full_name: str = "Duyusal/bağlamsal girdi (yer tutucu, V5'te talamus+korteks)"
    references: tuple = ("Sutton & Barto 1990", "Schultz, Dayan & Montague 1997")
    inputs: tuple = (Port("cue", description="cue presence vector"),
                     Port("state", description="discrete task state id"),
                     Port("signal", description="detection target 0/1"),
                     Port("distractor", description="distractor 0/1"))
    outputs: tuple = (Port("features", description="CSC temporal features"),
                      Port("state_id", description="discrete state id"),
                      Port("evidence", description="noisy signal evidence"))
    _t_on: np.ndarray = field(default=None, repr=False)

    def __post_init__(self):
        self.reset()

    @property
    def n_features(self) -> int:
        return self.n_cues * self.n_bins

    def reset(self, rng=None) -> None:
        self._t_on = np.full(self.n_cues, -1, dtype=int)
        if rng is not None:
            self.rng = rng
        elif getattr(self, "rng", None) is None:
            self.rng = np.random.default_rng(0)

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
        out = {"features": feats.ravel(), "state_id": inputs.get("state")}
        if "signal" in inputs:
            ach = max(0.05, float(field.relative("acetylcholine")))
            sd = self.noise_sd * np.sqrt(
                1 + self.distractor_noise * float(inputs.get("distractor", 0.0))
                / ach)
            gain = self.signal_gain * ach / (
                1 + self.distractor_suppression *
                float(inputs.get("distractor", 0.0)) / ach)
            out["evidence"] = (gain * float(inputs["signal"])
                               + sd * self.rng.normal())
        return out
