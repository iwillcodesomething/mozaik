"""Brain: assembles regions + connectome + neuromodulator field."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional

import numpy as np

from .connectome import Connectome
from .neuromod import NeuromodulatorField
from .region import Region

EXTERNAL = "world"  # pseudo-region name for task inputs (senses, reward)


class Brain:
    def __init__(self, regions: Iterable[Region], connectome: Connectome,
                 order: Optional[List[str]] = None,
                 field: Optional[NeuromodulatorField] = None,
                 dt: float = 0.1, seed: int = 0):
        self.regions: Dict[str, Region] = {r.name: r for r in regions}
        self.connectome = connectome
        self.order = order or list(self.regions)
        self.field = field or NeuromodulatorField()
        self.dt = dt
        self.rng = np.random.default_rng(seed)
        self.outputs: Dict[str, Dict[str, Any]] = {n: {} for n in self.regions}
        self._validate()

    # ------------------------------------------------------------------
    def _validate(self) -> None:
        for p in self.connectome.pathways:
            for reg, port, kind in ((p.src_region, p.src_port, "outputs"),
                                    (p.dst_region, p.dst_port, "inputs")):
                if reg == EXTERNAL:
                    continue
                if reg not in self.regions:
                    raise ValueError(f"pathway {p} uses unknown region {reg}")
                names = [q.name for q in getattr(self.regions[reg], kind)]
                if port not in names:
                    raise ValueError(f"{reg} has no {kind[:-1]} port '{port}'")

    def reset(self) -> None:
        """Start of an episode: clear fast state, keep learning."""
        for r in self.regions.values():
            r.reset(self.rng)
        self.field.reset()
        self.outputs = {n: {} for n in self.regions}

    def reset_learning(self) -> None:
        for r in self.regions.values():
            r.reset_learning(self.rng)
        for n in self.field.drive:
            self.field.drive[n] = 0.0
        self.field.reset()
        self.outputs = {n: {} for n in self.regions}

    # ------------------------------------------------------------------
    def _gather(self, name: str, world: Mapping[str, Any]) -> Dict[str, Any]:
        gathered: Dict[str, Any] = {}
        for p in self.connectome.into(name):
            if p.src_region == EXTERNAL:
                if p.src_port not in world:
                    continue
                val = world[p.src_port]
            else:
                if p.src_port not in self.outputs[p.src_region]:
                    continue
                val = self.outputs[p.src_region][p.src_port]
            val = val * p.weight if p.weight != 1.0 else val
            if p.dst_port in gathered:
                gathered[p.dst_port] = gathered[p.dst_port] + val
            else:
                gathered[p.dst_port] = val
        return gathered

    def step(self, world: Mapping[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Advance one time step. Regions run in anatomical feed-forward
        order; an input from a region later in the order is read from the
        previous step (one-step conduction delay)."""
        for name in self.order:
            inputs = self._gather(name, world)
            self.outputs[name] = self.regions[name].step(inputs, self.field,
                                                         self.dt)
        self.field.update(self.dt)
        for name in self.order:
            self.regions[name].learn(self.field, self.dt)
        return self.outputs
