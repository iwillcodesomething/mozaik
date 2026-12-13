"""Hypothalamus (paraventricular nucleus) and the stress-hormone axis.

PVN neurons release CRH into the portal blood; the pituitary answers with
ACTH; the adrenal cortex answers with cortisol (the HPA axis). Each stage
lags the one before, and cortisol is cleared slowly (plasma half-life
about an hour), so cortisol peaks some 20-40 minutes after a short
stressor begins (Dickerson & Kemeny 2004).

Drive to the PVN
    * a daily rhythm from the suprachiasmatic nucleus: high in the
      morning, low around midnight (Weitzman et al. 1971);
    * stress from the central amygdala (via the bed nucleus of the stria
      terminalis; Herman et al. 2005).

Negative feedback
    Cortisol binds glucocorticoid receptors (GR) in the PVN and the
    pituitary and suppresses further release (Keller-Wood & Dallman
    1984). Dexamethasone binds the same receptors, which is why it
    suppresses next-morning cortisol (dexamethasone suppression test;
    Carroll et al. 1981). The hippocampus adds a further, indirect brake
    (``inhibition`` input; Jacobson & Sapolsky 1991; Herman et al. 2005).

The model is three linear stages with these time constants; it is a
physiological description, not fitted to the findings that test it.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ...core.region import Port, Region


@dataclass
class Hypothalamus(Region):
    start_hour: float = 9.0
    crh_tau: float = 5 * 60.0
    acth_tau: float = 10 * 60.0
    cort_tau: float = 95 * 60.0       # half-life ~66 min
    circ_min: float = 0.25
    circ_max: float = 2.0
    circ_peak: float = 7.0            # clock hour of the drive maximum
    stress_gain: float = 6.0
    gr_kd: float = 1.0
    fb_pvn: float = 0.85
    fb_pit: float = 0.5
    dex_potency: float = 25.0          # GR occupancy of 1 mg dexamethasone vs cortisol units
    dex_tau: float = 6 * 3600.0
    max_substep: float = 30.0
    name: str = "hypothalamus"
    full_name: str = "Hipotalamus (PVN) ve HPA ekseni (CRH, ACTH, kortizol)"
    references: tuple = ("Dickerson & Kemeny 2004", "Herman et al. 2005",
                         "Keller-Wood & Dallman 1984", "Carroll et al. 1981",
                         "Jacobson & Sapolsky 1991", "Weitzman et al. 1971")
    inputs: tuple = (Port("stress", description="CeA drive"),
                     Port("inhibition", description="hippocampal brake (0-1)"),
                     Port("dexamethasone", description="dose taken now (mg)"),
                     Port("elapsed", description="extra seconds passed"))
    outputs: tuple = (Port("crh"), Port("acth"), Port("cortisol"), Port("hour"))

    def __post_init__(self):
        self.reset_learning()

    def circadian(self, hour: float) -> float:
        c = 0.5 + 0.5 * np.cos(2 * np.pi * (hour - self.circ_peak) / 24.0)
        return self.circ_min + (self.circ_max - self.circ_min) * c ** 2

    def gr(self) -> float:
        occ = self.cort + self.dex_potency * self.dex
        return occ / (self.gr_kd + occ)

    def reset_learning(self, rng=None) -> None:
        self.hour = self.start_hour
        self.dex = 0.0
        # start near the steady state for this hour
        self.crh = self.acth = self.cort = 1.0
        for _ in range(400):
            self._integrate(60.0, 0.0, 0.0, advance=False)
        self.reset(rng)

    def _integrate(self, t: float, stress: float, inhib: float, advance: bool = True):
        n = max(1, int(np.ceil(t / self.max_substep)))
        h = t / n
        for _ in range(n):
            g = self.gr()
            # the hippocampus damps the stress-driven input to the PVN (via
            # the BNST), not the circadian drive (Herman et al. 2005)
            drive = self.circadian(self.hour) \
                + self.stress_gain * max(0.0, stress) * max(0.0, 1.0 - inhib)
            self.crh += h / self.crh_tau * (drive * (1 - self.fb_pvn * g) - self.crh)
            self.acth += h / self.acth_tau * (self.crh * (1 - self.fb_pit * g) - self.acth)
            self.cort += h / self.cort_tau * (self.acth - self.cort)
            self.dex *= np.exp(-h / self.dex_tau)
            if advance:
                self.hour = (self.hour + h / 3600.0) % 24.0

    def step(self, inputs, field, dt):
        dose = float(inputs.get("dexamethasone", 0.0) or 0.0)
        if dose:
            self.dex += dose
        passed = dt + float(inputs.get("elapsed", 0.0) or 0.0)
        self._integrate(passed, float(inputs.get("stress", 0.0) or 0.0),
                        float(inputs.get("inhibition", 0.0) or 0.0))
        return {"crh": self.crh, "acth": self.acth, "cortisol": self.cort,
                "hour": self.hour}

    def state(self):
        return {"cortisol": self.cort, "hour": self.hour}
