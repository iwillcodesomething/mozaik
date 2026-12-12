"""Locus coeruleus (LC): noradrenaline and arousal.

Tonic mode (adaptive gain theory, Aston-Jones & Cohen 2005):
    LC compares a fast and a slow running average of the outcomes it is
    told about (``feedback``). When recent outcomes fall below their usual
    level (a run of losses, or the world has changed), tonic noradrenaline
    goes up. Downstream this lowers choice gain (more exploration). When
    outcomes recover, tonic noradrenaline falls and the agent exploits
    again. ``mode="surprise"`` keeps the alternative tried first (fast vs
    slow unsigned surprise, Yu & Dayan 2005); see docs/KARARLAR.md, 21.

Stress input (placeholder for amygdala CRF input, V4) raises tonic
noradrenaline as well (Valentino & Van Bockstaele 2008).

Phasic mode: a burst proportional to the momentary surprise
(Aston-Jones & Bloom 1981; pupil and surprise, Preuschoff et al. 2011).
"""
from __future__ import annotations

from dataclasses import dataclass

from ...core.region import Port, Region


@dataclass
class LocusCoeruleus(Region):
    fast_rate: float = 0.3
    slow_rate: float = 0.02
    utility_gain: float = 3.0
    max_utility_drive: float = 1.0
    stress_gain: float = 1.0
    phasic_gain: float = 0.5
    max_drive: float = 2.5
    adaptive: bool = True        # False: tonic level does not follow outcomes
    mode: str = "utility"        # "utility" (Aston-Jones & Cohen) or "surprise"
    baseline_hz: float = 1.5
    name: str = "lc"
    full_name: str = "Locus coeruleus (noradrenalin)"
    references: tuple = ("Aston-Jones & Cohen 2005", "Yu & Dayan 2005",
                         "Jepma & Nieuwenhuis 2011", "Preuschoff et al. 2011",
                         "Valentino & Van Bockstaele 2008")
    inputs: tuple = (Port("surprise", description="|outcome error| from ACC/OFC"),
                     Port("stress", description="stress drive (CRF, V4)"),
                     Port("feedback", description="an outcome is being "
                          "delivered at this step"))
    outputs: tuple = (Port("rate", description="firing rate Hz"),
                      Port("tonic_drive"))

    def __post_init__(self):
        self.reset_learning()

    def reset_learning(self, rng=None) -> None:
        self.fast = 0.0
        self.slow = 0.0
        self.reset(rng)

    def reset(self, rng=None) -> None:
        self._drive = None

    def step(self, inputs, field, dt):
        s = inputs.get("surprise")
        burst = 0.0
        fb = inputs.get("feedback")
        if s is not None and fb is not None:
            s = abs(float(s))   # unsigned surprise
            x = float(fb) if self.mode == "utility" else s
            self.fast += self.fast_rate * (x - self.fast)
            self.slow += self.slow_rate * (x - self.slow)
            burst = self.phasic_gain * s
        drive = self.stress_gain * float(inputs.get("stress", 0.0))
        if self.adaptive:
            gap = (self.slow - self.fast if self.mode == "utility"
                   else self.fast - self.slow)
            drive += min(self.max_utility_drive,
                         self.utility_gain * max(0.0, gap))
        drive = min(drive, self.max_drive)
        field.set_drive("noradrenaline", drive)
        if burst:
            field.release("noradrenaline", burst)
        self._drive = drive
        return {"rate": self.baseline_hz * (1 + drive) + 10.0 * burst,
                "tonic_drive": drive}

    def state(self):
        return {"fast": self.fast, "slow": self.slow, "drive": self._drive}
