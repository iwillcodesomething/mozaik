"""Declarative memory tasks: paired associates over days of simulated life.

An item pair is one sparse pattern: the first half codes the cue word,
the second half the word to be recalled (cued recall). A day has 16
waking hours, in which the hippocampus also stores ordinary experiences
(``bg_rate`` random patterns an hour; they cause interference), and 8
hours of sleep, in which the hippocampus replays and the neocortex
learns. One brain step stands for one hour (or part of one); the time
passed is sent as ``elapsed``.
"""
from __future__ import annotations

import numpy as np

WAKE, SLEEP = 7.0, 23.0     # clock hours


def make_pairs(rng, n: int, size: int = 800, k: int = 16) -> np.ndarray:
    half = size // 2
    P = np.zeros((n, size))
    for i in range(n):
        P[i, rng.choice(half, k, replace=False)] = 1.0
        P[i, half + rng.choice(half, k, replace=False)] = 1.0
    return P


class Life:
    """Keeps the clock and runs waking and sleeping hours."""

    def __init__(self, brain, rng, start_hour: float = 9.0, bg_rate: float = 5.0,
                 strength_sd: float = 1.0, bg_sd: float = 0.5):
        self.b, self.rng = brain, rng
        self.clock = start_hour
        self.bg_rate, self.sd, self.bg_sd = bg_rate, strength_sd, bg_sd
        hc = brain.regions["hippocampus"]
        self.size, self.k = hc.mem_size, hc.mem_k
        self.asleep = False
        self.night_ach = 0.0       # extra acetylcholine during sleep (drug)

    def strengths(self, n: int, sd: float | None = None) -> np.ndarray:
        """Encoding strength varies from item to item (attention,
        familiarity): lognormal with median 1. Deliberately studied items
        vary more than passing everyday experiences."""
        return np.exp((self.sd if sd is None else sd) * self.rng.normal(size=n))

    def _wake_hours(self, h: float):
        if self.asleep:
            self.asleep = False
            self.b.field.tonic_offset["acetylcholine"] -= self.night_ach
            self.b.step({"sleep": 0.0, "elapsed": 0.0})
        n = int(self.rng.poisson(self.bg_rate * h))
        w = {"elapsed": 3600.0 * h}
        if n:
            w["pattern"] = make_pairs(self.rng, n, self.size, self.k)
            w["encode"] = self.strengths(n, self.bg_sd)
        self.b.step(w)

    def _sleep_hours(self, h: float):
        if not self.asleep:
            self.asleep = True
            self.b.field.tonic_offset["acetylcholine"] += self.night_ach
            self.b.step({"sleep": 1.0, "elapsed": 0.0})   # falling asleep
        self.b.step({"sleep": 1.0, "elapsed": 3600.0 * h})

    def advance(self, hours: float):
        left = hours
        while left > 1e-9:
            hod = self.clock % 24
            if WAKE <= hod < SLEEP:
                d = min(left, SLEEP - hod, 1.0)
                self._wake_hours(d)
            else:
                to_wake = (WAKE - hod) % 24 or 24.0
                d = min(left, to_wake, 1.0)
                self._sleep_hours(d)
            self.clock += d
            left -= d
        if self.asleep and WAKE <= self.clock % 24 < SLEEP:
            self._wake_hours(0.0)

    def advance_to(self, hour_of_day: float):
        self.advance((hour_of_day - self.clock % 24) % 24)

    def study(self, P: np.ndarray, strengths=None, minutes: float = 2.0):
        if self.asleep:
            self._wake_hours(0.0)
        s = self.strengths(len(P)) if strengths is None else strengths
        self.b.step({"pattern": P, "encode": s, "elapsed": 60.0 * minutes})
        self.clock += minutes / 60.0

    def test(self, P: np.ndarray, threshold: float = 0.8):
        """Cued recall of every pair: show the first half, check the
        second. Returns (fraction correct, fraction answered from the
        hippocampus)."""
        if self.asleep:
            self._wake_hours(0.0)
        half = P.shape[1] // 2
        cue = P.copy()
        cue[:, half:] = 0.0
        out = self.b.step({"recall_cue": cue})
        r = out["neocortex"]["recalled"]
        ok = (r[:, half:] * P[:, half:]).sum(1) / self.k >= threshold
        return float(ok.mean()), float(np.mean(out["neocortex"]["source"]))
