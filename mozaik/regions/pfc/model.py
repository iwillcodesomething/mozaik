"""Prefrontal cortex with three V1 compartments.

Orbitofrontal / medial PFC -- action-outcome model
    Learns P(outcome | state, action) and multiplies it by the *current*
    value of each outcome. Because outcome values are read fresh, this
    system adapts at once when an outcome is devalued (Balleine & O'Doherty
    2010; Valentin et al. 2007).

Lateral PFC -- patient valuation ('brake' on impulsive choice)
    Values delayed rewards with a shallow discount (McClure et al. 2004,
    delta system). ``control`` scales its influence; weakening lateral PFC
    makes choice more impulsive (Figner et al. 2010).

Right inferior frontal gyrus -- stop process
    On a stop signal, a stop unit ramps up and, once it reaches threshold,
    inhibits the striatal go process (Aron et al. 2003; Boucher et al.
    2007). ``control`` scales its ramp speed.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np

from ...core.region import Port, Region


@dataclass
class PrefrontalCortex(Region):
    control: float = 1.0
    # action-outcome model
    alpha_model: float = 0.2
    # patient valuation
    patient_daily_discount: float = 0.998
    patient_weight: float = 0.6
    # stop process
    stop_delay: float = 0.05
    stop_ramp: float = 5.5
    name: str = "pfc"
    full_name: str = "Prefrontal korteks (OFC/mPFC, lateral PFC, rIFG)"
    references: tuple = ("McClure et al. 2004", "Figner et al. 2010",
                         "Balleine & O'Doherty 2010", "Aron et al. 2003",
                         "Boucher et al. 2007")
    inputs: tuple = (Port("state_id"), Port("options"), Port("offers"),
                     Port("outcome"), Port("outcome_values"),
                     Port("stop_cue"),
                     Port("action", description="efference copy of the "
                          "action selected by the basal ganglia, via thalamus"))
    outputs: tuple = (Port("goal_values"), Port("patient_values"),
                      Port("stop"))

    def __post_init__(self):
        self.reset_learning()

    def reset_learning(self, rng=None) -> None:
        self.model: Dict = {}  # (state, action) -> {outcome: prob}
        self.reset(rng)

    def reset(self, rng=None) -> None:
        self._last_state = None
        self._stop = 0.0
        self._stop_t = -1.0

    def contingency(self, s, a) -> Dict[str, float]:
        return self.model.setdefault((s, a), {})

    def step(self, inputs, field, dt):
        out = {}
        # learn action-outcome contingencies from the observed outcome
        if inputs.get("outcome") is not None and \
                inputs.get("action") is not None:
            observed = inputs["outcome"]  # outcome name or "" for nothing
            table = self.contingency(self._last_state, int(inputs["action"]))
            names = set(table) | ({observed} if observed else set())
            for o in names:
                target = 1.0 if o == observed else 0.0
                p = table.get(o, 0.0)
                table[o] = p + self.alpha_model * (target - p)

        if inputs.get("options") is not None and \
                inputs.get("outcome_values") is not None:
            s = inputs.get("state_id")
            n = int(inputs["options"])
            vals = inputs["outcome_values"]
            gv = np.zeros(n)
            for a in range(n):
                for o, p in self.contingency(s, a).items():
                    gv[a] += p * vals.get(o, 0.0)
            out["goal_values"] = gv
            self._last_state = s

        if inputs.get("offers") is not None:
            offers = np.asarray(inputs["offers"], dtype=float)
            out["patient_values"] = (self.control * self.patient_weight *
                                     offers[:, 0] *
                                     self.patient_daily_discount ** offers[:, 1])

        if inputs.get("stop_cue") is not None and inputs["stop_cue"] > 0:
            self._stop_t = 0.0 if self._stop_t < 0 else self._stop_t + dt
            if self._stop_t >= self.stop_delay:
                self._stop = min(1.0, self._stop + self.control *
                                 self.stop_ramp * dt)
        out["stop"] = 1.0 if self._stop >= 1.0 else 0.0
        return out
