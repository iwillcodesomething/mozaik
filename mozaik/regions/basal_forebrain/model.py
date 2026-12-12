"""Basal forebrain (nucleus basalis of Meynert): cortical acetylcholine.

Prefrontal cortex signals attentional demand to the basal forebrain, which
raises cortical acetylcholine (Sarter, Gehring & Kozak 2006, 'attentional
effort'). Acetylcholine raises the gain of afferent sensory input and
protects it against distractors (Hasselmo & Giocomo 2006; Sarter et al.
2001). A cholinergic lesion is modelled as a negative tonic offset in the
neuromodulator field (192 IgG-saporin lesions; McGaughy & Sarter 1996).
"""
from __future__ import annotations

from dataclasses import dataclass

from ...core.region import Port, Region


@dataclass
class BasalForebrain(Region):
    demand_gain: float = 0.5
    name: str = "bf"
    full_name: str = "Bazal önbeyin (asetilkolin)"
    references: tuple = ("Sarter, Gehring & Kozak 2006", "McGaughy & Sarter 1996",
                         "Hasselmo & Giocomo 2006")
    inputs: tuple = (Port("demand", description="attentional demand from PFC"),)
    outputs: tuple = (Port("tonic_drive"),)

    def step(self, inputs, field, dt):
        drive = self.demand_gain * float(inputs.get("demand", 0.0))
        field.set_drive("acetylcholine", drive)
        return {"tonic_drive": drive}
