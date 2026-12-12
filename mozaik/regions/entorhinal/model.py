"""Entorhinal cortex: the main gateway between neocortex and hippocampus.

Medial entorhinal cortex (MEC) -- grid cells
    Each grid cell fires at the vertices of a triangular (hexagonal)
    lattice that tiles the environment (Hafting et al. 2005). Cells are
    grouped in modules; within a module spacing and orientation are shared
    and phases differ, and spacing grows from module to module by a fixed
    ratio of about 1.4 (Stensola et al. 2012). The firing pattern is
    written as the sum of three plane waves 60 degrees apart (Solstad,
    Moser & Einevoll 2006). The grid is built in by construction here;
    how grids arise from self-motion (path integration, attractor
    networks) is left for the spiking stage (V6).

Lateral entorhinal cortex (LEC) -- objects, items and context
    Carries 'what' and contextual information to the hippocampus
    (Hargreaves et al. 2005; Knierim, Neunuebel & Deshmukh 2014). Here it
    passes the item pattern to be stored, the recall cue and the context
    code on to the hippocampus.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ...core.region import Port, Region


@dataclass
class EntorhinalCortex(Region):
    n_modules: int = 6
    base_spacing: float = 0.35      # m, smallest module (Stensola 2012: ~0.3-0.4 m in rat)
    spacing_ratio: float = 1.42     # Stensola et al. 2012
    orientation_step: float = 8.0   # degrees between module orientations
    n_phase: int = 5                # phases per side -> n_phase**2 cells per module
    name: str = "entorhinal"
    full_name: str = "Entorinal korteks (grid hücreleri, nesne/bağlam girdisi)"
    references: tuple = ("Hafting et al. 2005", "Stensola et al. 2012",
                         "Solstad, Moser & Einevoll 2006",
                         "Knierim, Neunuebel & Deshmukh 2014")
    inputs: tuple = (Port("position", 2, "animal position (m), path-integration placeholder"),
                     Port("context", description="context identity vector"),
                     Port("item", description="item pattern(s) to store"),
                     Port("cue", description="recall cue pattern(s)"))
    outputs: tuple = (Port("grid", description="grid-cell rates"),
                      Port("context_code"), Port("pattern"), Port("cue_code"))
    _k: np.ndarray = field(default=None, repr=False)
    _phi: np.ndarray = field(default=None, repr=False)

    def __post_init__(self):
        ks, phis = [], []
        for m in range(self.n_modules):
            lam = self.base_spacing * self.spacing_ratio ** m
            th = np.deg2rad(self.orientation_step * m)
            kmag = 4 * np.pi / (np.sqrt(3) * lam)
            k = np.array([[np.cos(th + i * np.pi / 3), np.sin(th + i * np.pi / 3)]
                          for i in range(3)]) * kmag
            # lattice vectors lie 30 degrees off the wave vectors
            a1 = lam * np.array([np.cos(th + np.pi / 6), np.sin(th + np.pi / 6)])
            a2 = lam * np.array([np.cos(th + np.pi / 2), np.sin(th + np.pi / 2)])
            u = (np.arange(self.n_phase) + 0.5) / self.n_phase
            for i in u:
                for j in u:
                    ks.append(k)
                    phis.append(i * a1 + j * a2)
        self._k = np.array(ks)          # cells x 3 x 2
        self._phi = np.array(phis)      # cells x 2

    @property
    def n_grid(self) -> int:
        return self.n_modules * self.n_phase ** 2

    def spacings(self) -> np.ndarray:
        return self.base_spacing * self.spacing_ratio ** np.arange(self.n_modules)

    def grid_rates(self, pos) -> np.ndarray:
        """Grid-cell rates (0..1) at one position (2,) or many (n, 2)."""
        p = np.atleast_2d(np.asarray(pos, dtype=float))
        d = p[:, None, :] - self._phi[None, :, :]                # n x cells x 2
        s = np.cos(np.einsum("ncd,cid->nci", d, self._k)).sum(-1)  # -1.5..3
        r = np.maximum(0.0, s) / 3.0
        return r[0] if np.ndim(pos) == 1 else r

    def step(self, inputs, field, dt):
        out = {}
        if inputs.get("position") is not None:
            out["grid"] = self.grid_rates(np.asarray(inputs["position"], dtype=float))
        if inputs.get("context") is not None:
            out["context_code"] = np.asarray(inputs["context"], dtype=float)
        if inputs.get("item") is not None:
            out["pattern"] = np.asarray(inputs["item"], dtype=float)
        if inputs.get("cue") is not None:
            out["cue_code"] = np.asarray(inputs["cue"], dtype=float)
        return out
