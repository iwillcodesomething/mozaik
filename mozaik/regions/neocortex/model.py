"""Neocortex as the long-term store (association cortex).

The neocortex learns the same sparse patterns as the hippocampus, but
slowly, and only from what the hippocampus replays during sleep
(complementary learning systems; McClelland, McNaughton & O'Reilly 1995;
Squire & Alvarez 1995). Its traces fade far more slowly than
hippocampal ones, so an old memory comes to rest on the neocortex alone
(systems consolidation). At recall there are three candidate answers:
the cortex's own completion, the hippocampus's, and one driven by both
together (the hippocampal drive reaches association cortex through the
deep entorhinal layers and adds to the cortical one), so two weak traces
can sum. The answer whose recalled second half calls the cue back most
faithfully is given (Norman & O'Reilly 2003, recall-to-reject; here a
simple consistency check).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ...core.region import Port, Region
from ..hippocampus.model import complete_b, hebb_covariance


@dataclass
class Neocortex(Region):
    mem_size: int = 800
    mem_k: int = 16
    eta_c: float = 0.4
    eps_c: float = 0.0001
    name: str = "neocortex"
    full_name: str = "Neokorteks (uzun süreli depo)"
    references: tuple = ("McClelland, McNaughton & O'Reilly 1995",
                         "Squire & Alvarez 1995", "Frankland & Bontempi 2005")
    inputs: tuple = (Port("replay"), Port("cue"), Port("hc_recalled"),
                     Port("hc_conf"), Port("hc_weights"))
    outputs: tuple = (Port("recalled"), Port("source", description="1 = hippocampus"),
                      Port("conf"))

    def __post_init__(self):
        self.reset_learning()

    def reset_learning(self, rng=None) -> None:
        self.W = np.zeros((self.mem_size, self.mem_size))

    def step(self, inputs, field, dt):
        out = {}
        X = inputs.get("replay")
        if X is not None and len(X):
            a = self.mem_k / (self.mem_size // 2)
            self.W = hebb_covariance(self.W, np.asarray(X, dtype=float),
                                     np.full(len(X), self.eta_c), self.eps_c, a)
        if inputs.get("cue") is not None:
            c = np.atleast_2d(np.asarray(inputs["cue"], dtype=float))
            xc, cc = complete_b(c, self.W, self.mem_k)
            hx, hc = inputs.get("hc_recalled"), inputs.get("hc_conf")
            hw = inputs.get("hc_weights")
            if hx is not None and hc is not None:
                cands = [np.asarray(hx), xc]       # ties go to the hippocampus
                confs = [np.asarray(hc), cc]
                if hw is not None:
                    xj, cj = complete_b(c, self.W + hw, self.mem_k)
                    cands.append(xj)
                    confs.append(cj)
                confs = np.stack(confs)
                best = np.argmax(confs, axis=0)
                out["recalled"] = np.stack(cands)[best, np.arange(len(c))]
                out["source"] = (best == 0).astype(float)
                out["conf"] = confs.max(0)
            else:
                out["recalled"], out["source"], out["conf"] = xc, np.zeros(len(c)), cc
        return out
