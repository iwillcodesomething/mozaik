"""Ventral tegmental area (VTA): dopamine neurons as reward-prediction error.

delta_t = r_t + gamma * V_t - V_{t-1}

* ``V`` arrives from the ventral striatum (in the brain this reaches VTA via
  direct and indirect GABAergic projections; Watabe-Uchida et al. 2012).
* ``r`` is primary reward, relayed from lateral hypothalamus / PPTg.

Two outputs are separated on purpose:

* ``rate`` is the observable firing rate in Hz: a ~5 Hz tonic baseline plus
  a phasic burst. Bursts can reach ~20-40 Hz but a pause cannot go below
  0 Hz, so negative errors have a compressed firing range
  (Bayer & Glimcher 2005).
* The learning signal released into the dopamine field is ``gain * delta``.
  Following Bayer, Lau & Glimcher (2007), negative errors are carried by
  pause *duration*, so the learning signal is symmetric within its range.
"""
from __future__ import annotations

from dataclasses import dataclass

from ...core.region import Port, Region


@dataclass
class VTA(Region):
    gamma: float = 0.98
    baseline_hz: float = 5.0
    burst_hz_per_unit: float = 15.0
    release_gain: float = 0.3
    name: str = "vta"
    full_name: str = "Ventral tegmental alan (VTA)"
    references: tuple = ("Schultz, Dayan & Montague 1997",
                         "Bayer & Glimcher 2005", "Bayer, Lau & Glimcher 2007",
                         "Watabe-Uchida et al. 2012")
    inputs: tuple = (Port("value", description="V(t) from ventral striatum"),
                     Port("reward", description="primary reward"))
    outputs: tuple = (Port("rpe"), Port("rate", description="firing rate Hz"))

    def __post_init__(self):
        self.reset()

    def reset(self, rng=None) -> None:
        self._v_prev = 0.0
        self._rpe = 0.0

    def step(self, inputs, field, dt):
        v = float(inputs.get("value", 0.0))
        r = float(inputs.get("reward", 0.0))
        delta = r + self.gamma * v - self._v_prev
        self._v_prev = v
        self._rpe = delta
        field.release("dopamine", self.release_gain * delta)
        rate = max(0.0, self.baseline_hz + self.burst_hz_per_unit * delta)
        return {"rpe": delta, "rate": rate}

    def state(self):
        return {"rpe": self._rpe, "v_prev": self._v_prev}

    @staticmethod
    def decode(field, release_gain: float = 0.3) -> float:
        """What a dopamine target reads: delta estimated from the field."""
        return field.phasic("dopamine") / release_gain
