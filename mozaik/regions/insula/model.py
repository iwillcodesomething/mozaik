"""Insula: the body's aversive signals.

Posterior insula receives nociceptive and interoceptive input
(spinothalamic tract via the thalamus; Craig 2002) and anterior insula
re-represents it with its affective weight. Mozaik uses the insula as
the relay that tells the amygdala and the anterior cingulate how bad
an aversive event is: a shock (the unconditioned stimulus in fear
conditioning; Shi & Davis 1999 showed the insula carries footshock
information to the amygdala) and the size of a possible monetary loss
(anterior insula tracks anticipated losses; Knutson et al. 2007; Kuhnen
& Knutson 2005).

The insula does not learn in V4; it scales and forwards.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ...core.region import Port, Region


@dataclass
class Insula(Region):
    lesion: bool = False
    pain_gain: float = 1.0
    name: str = "insula"
    full_name: str = "İnsula (arka ve ön)"
    references: tuple = ("Craig 2002", "Shi & Davis 1999", "Knutson et al. 2007",
                         "Kuhnen & Knutson 2005")
    inputs: tuple = (Port("nociception", description="shock / pain intensity"),
                     Port("prospect", description="(gain, loss) of a mixed gamble"))
    outputs: tuple = (Port("aversive", description="aversive intensity now"),
                      Port("loss", description="expected loss on offer"))

    def __post_init__(self):
        self.reset_learning()

    def step(self, inputs, field, dt):
        if self.lesion:
            return {"aversive": 0.0}
        out = {"aversive": self.pain_gain * float(inputs.get("nociception", 0.0) or 0.0)}
        if inputs.get("prospect") is not None:
            pr = np.asarray(inputs["prospect"], dtype=float)
            p_win = pr[2] if pr.size > 2 else 0.5
            out["loss"] = float(pr[1]) * (1.0 - p_win)    # expected loss
        return out
