"""Anterior cingulate cortex (dorsal ACC): surprise, conflict, errors, exploration.

Surprise -> locus coeruleus
    The size of an outcome error, whatever its sign, is passed to the
    LC (ACC/OFC -> LC; Aston-Jones & Cohen 2005). Until V4 the LC took
    this directly from the VTA error; the signal is unchanged, only its
    route is now the anatomical one.

Conflict monitoring (Botvinick, Braver, Barch, Carter & Cohen 2001)
    ACC reads the two competing response channels of the dorsal
    striatum and measures conflict as their co-activation (Hopfield
    energy, u1 x u2). Conflict on one trial raises control on the next:
    the lateral PFC is told to attend more to the task-relevant
    stimulus. This gives smaller interference after a conflict trial
    (Gratton, Coles & Donchin 1992).

Errors (Yeung, Botvinick & Cohen 2004)
    After a wrong response, evidence for the correct one keeps arriving,
    so conflict continues after the response. ACC reads this
    post-response conflict as an error signal and raises response
    caution on the next trial (via the subthalamic nucleus, Cavanagh et
    al. 2011): slower, more careful responding after errors (Rabbitt 1966).

Directed exploration (horizon task, Wilson et al. 2014)
    When there are future choices left in which new information could
    be used, ACC adds an information bonus to options that have been
    tried less (uncertainty bonus, as in upper-confidence-bound
    exploration). With a single choice left the bonus is zero. ACC and
    frontal pole carry such signals (Kolling et al. 2012; Zajkowski,
    Kossut & Wilson 2017).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ...core.region import Port, Region


@dataclass
class AnteriorCingulate(Region):
    lesion: bool = False
    control_base: float = 0.0
    control_gain: float = 30.0      # conflict -> control (next trial)
    control_memory: float = 0.0     # share of last control kept
    caution_gain: float = 4.0       # post-response conflict -> caution
    caution_memory: float = 0.3
    info_gain: float = 1.0          # bonus per unit of outcome uncertainty
    outcome_sd: float = 8.0         # assumed outcome spread in the horizon task
    name: str = "acc"
    full_name: str = "Anterior singulat korteks (dorsal)"
    references: tuple = ("Botvinick et al. 2001", "Yeung, Botvinick & Cohen 2004",
                         "Gratton, Coles & Donchin 1992", "Aston-Jones & Cohen 2005",
                         "Wilson et al. 2014", "Kolling et al. 2012")
    inputs: tuple = (Port("rpe", description="outcome error (VTA)"),
                     Port("responses", description="two response channels (striatum)"),
                     Port("responded", description="a response was made"),
                     Port("counts", description="samples seen per option"),
                     Port("horizon", description="choices left in this game"))
    outputs: tuple = (Port("surprise"), Port("conflict"), Port("control"),
                      Port("caution"), Port("bonus"))

    def __post_init__(self):
        self.reset_learning()

    def reset_learning(self, rng=None) -> None:
        self.control = self.control_base
        self.caution = 0.0
        self._conf = 0.0
        self._post = 0.0
        self._seen_responses = False
        self.last_conflict = 0.0
        self.last_post = 0.0

    def reset(self, rng=None) -> None:
        # a new trial begins: update control from the last trial's conflict
        if self._seen_responses and not self.lesion:
            self.last_conflict, self.last_post = self._conf, self._post
            k, m = self.control_memory, self.caution_memory
            self.control = k * self.control + (1 - k) * (
                self.control_base + self.control_gain * self._conf)
            self.caution = m * self.caution + (1 - m) * self.caution_gain * self._post
        self._conf = 0.0
        self._post = 0.0
        self._seen_responses = False

    def step(self, inputs, field, dt):
        out = {}
        if inputs.get("rpe") is not None:
            out["surprise"] = abs(float(inputs["rpe"]))
        if self.lesion:
            return out
        if inputs.get("responses") is not None:
            u = np.asarray(inputs["responses"], dtype=float)
            energy = float(u[0] * u[1]) * dt
            if inputs.get("responded"):
                self._post += energy
            else:
                self._conf += energy
            self._seen_responses = True
            out["conflict"] = self._conf
        out["control"] = self.control
        out["caution"] = self.caution
        if inputs.get("counts") is not None:
            n = np.maximum(1.0, np.asarray(inputs["counts"], dtype=float))
            h = max(1.0, float(inputs.get("horizon", 1.0) or 1.0))
            out["bonus"] = self.info_gain * (1.0 - 1.0 / h) * self.outcome_sd / np.sqrt(n)
        return out
