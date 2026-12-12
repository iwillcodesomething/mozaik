"""Dorsal raphe nucleus: serotonin.

Serotonin is modelled as a patience signal: it slows the discounting of
delayed rewards (Doya 2002; Schweighofer et al. 2008, tryptophan
depletion) and raises the prior belief that a delayed reward will still
come (Miyazaki et al. 2014, 2018). Targets read the serotonin level from
the shared field; the raphe sets its tonic drive. ``stim`` stands for
optogenetic activation of raphe serotonin neurons.
"""
from __future__ import annotations

from dataclasses import dataclass

from ...core.region import Port, Region


@dataclass
class Raphe(Region):
    stim_gain: float = 1.0
    name: str = "raphe"
    full_name: str = "Dorsal raphe çekirdeği (serotonin)"
    references: tuple = ("Doya 2002", "Schweighofer et al. 2008",
                         "Miyazaki et al. 2014", "Miyazaki et al. 2018")
    inputs: tuple = (Port("stim", description="optogenetic activation"),)
    outputs: tuple = (Port("tonic_drive"),)

    def step(self, inputs, field, dt):
        drive = self.stim_gain * float(inputs.get("stim", 0.0))
        field.set_drive("serotonin", drive)
        return {"tonic_drive": drive}
