"""Shared neuromodulator 'medium'.

Dopamine, noradrenaline, serotonin and acetylcholine are not point-to-point
signals: they are released by small nuclei and diffuse over wide targets.
Mozaik models them as a shared field with a tonic baseline, phasic releases
and first-order clearance (reuptake).

Concentrations are in arbitrary units where the tonic baseline is 1.0 by
default. ``phasic(name)`` returns the deviation from baseline, which is the
signal that drives learning in V1 (dopamine = reward prediction error).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict

NEUROMODULATORS = ("dopamine", "noradrenaline", "serotonin", "acetylcholine")


@dataclass
class NeuromodulatorField:
    baseline: Dict[str, float] = field(
        default_factory=lambda: {n: 1.0 for n in NEUROMODULATORS})
    # clearance time constant in seconds (dopamine ~ 0.1-0.2 s in striatum)
    tau: Dict[str, float] = field(
        default_factory=lambda: {"dopamine": 0.15, "noradrenaline": 0.5,
                                 "serotonin": 1.0, "acetylcholine": 0.1})
    level: Dict[str, float] = field(default_factory=dict)
    _pending: Dict[str, float] = field(default_factory=dict)
    # Tonic level offsets (drugs, disease models, individual differences)
    tonic_offset: Dict[str, float] = field(
        default_factory=lambda: {n: 0.0 for n in NEUROMODULATORS})
    # Tonic drive set each step by the source nucleus (e.g. LC raises tonic
    # noradrenaline under stress). Offsets model drugs/lesions on top.
    drive: Dict[str, float] = field(
        default_factory=lambda: {n: 0.0 for n in NEUROMODULATORS})

    def __post_init__(self):
        if not self.level:
            self.reset()

    def reset(self) -> None:
        self.level = {n: self.tonic(n) for n in self.baseline}
        self._pending = {n: 0.0 for n in self.baseline}

    def tonic(self, name: str) -> float:
        return max(0.0, self.baseline[name] + self.tonic_offset.get(name, 0.0)
                   + self.drive.get(name, 0.0))

    def set_drive(self, name: str, value: float) -> None:
        self.drive[name] = value

    def relative(self, name: str) -> float:
        """Current level relative to the normal baseline (1.0 = normal)."""
        return self.level[name] / self.baseline[name]

    def release(self, name: str, amount: float) -> None:
        """Queue a phasic release (positive) or pause (negative)."""
        self._pending[name] = self._pending.get(name, 0.0) + amount

    def update(self, dt: float) -> None:
        for n in self.level:
            tonic = self.tonic(n)
            # phasic event sets the transient, then it clears toward tonic
            if self._pending.get(n, 0.0) != 0.0:
                self.level[n] = max(0.0, tonic + self._pending[n])
            else:
                decay = min(1.0, dt / self.tau[n])
                self.level[n] += (tonic - self.level[n]) * decay
            self._pending[n] = 0.0

    def phasic(self, name: str) -> float:
        return self.level[name] - self.tonic(name)
