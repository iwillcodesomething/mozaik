"""Ventromedial prefrontal cortex, infralimbic part (IL): extinction memory.

During extinction the conditioned stimulus keeps coming but the shock
does not. The amygdala reports this as a negative aversive error. IL
learns from it a separate, lasting memory that the cue is now safe and
drives the intercalated cells (ITC) of the amygdala, which inhibit the
central nucleus (Milad & Quirk 2002; Quirk & Mueller 2008). IL damage
leaves extinction within a session intact but the next day the fear is
back (Quirk, Russo, Barron & Lebron 2000). Because IL learns from the
hippocampal cue x situation code, the extinction memory belongs to the
situation in which it was learned (Bouton 2004).

When a shock comes again where IL predicted safety (reconditioning), the
extinction weights weaken.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ...core.region import Port, Region


@dataclass
class VentromedialPFC(Region):
    lesion: bool = False
    n_in: int = 916
    alpha_ext: float = 0.05
    gamma: float = 0.98
    lam: float = 0.9
    name: str = "vmpfc"
    full_name: str = "Ventromedial prefrontal korteks (infralimbik)"
    references: tuple = ("Milad & Quirk 2002", "Quirk et al. 2000",
                         "Quirk & Mueller 2008", "Phelps et al. 2004")
    inputs: tuple = (Port("features"), Port("context"),
                     Port("error", description="aversive error from the amygdala"))
    outputs: tuple = (Port("extinction", description="drive to amygdala ITC cells"),)

    def __post_init__(self):
        self.reset_learning()

    def reset_learning(self, rng=None) -> None:
        self.w = np.zeros(self.n_in)
        self.reset(rng)

    def reset(self, rng=None) -> None:
        self.e = np.zeros(self.n_in)       # trace the arriving error refers to
        self._x_prev = np.zeros(self.n_in)

    def _x(self, inputs) -> np.ndarray:
        f = np.asarray(inputs.get("features", ()), dtype=float).ravel()
        c = inputs.get("context")
        c = np.zeros(0) if c is None else np.asarray(c, dtype=float).ravel()
        x = np.concatenate([f, c])
        if x.size != self.n_in:
            x = np.resize(x, self.n_in) if x.size else np.zeros(self.n_in)
        return x

    def step(self, inputs, field, dt):
        if self.lesion:
            return {"extinction": 0.0}
        # the amygdala's error from the previous step refers to the trace
        # built up to that step (one-step conduction delay)
        d = float(inputs.get("error", 0.0) or 0.0)
        if d < 0:
            self.w += self.alpha_ext * (-d) * self.e
        elif d > 0:
            self.w -= self.alpha_ext * d * self.e
            np.maximum(self.w, 0.0, out=self.w)
        x = self._x(inputs)
        self.e = self.gamma * self.lam * self.e + self._x_prev
        self._x_prev = x
        return {"extinction": max(0.0, float(self.w @ x))}
