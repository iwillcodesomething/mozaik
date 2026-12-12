"""Common interface every brain region implements.

A region is a self-contained module with named input ports, named output
ports and an internal state. The Brain calls, on every time step:

1. ``step(inputs, field, dt)``  -> dict of outputs (fast dynamics)
2. the neuromodulator field is updated from releases made during step()
3. ``learn(field, dt)``          -> plasticity using the *updated* field

This two-phase order lets a region (e.g. striatum) learn from the dopamine
that another region (VTA) released in the same step, which is how a
reward-prediction error reaches its targets.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Mapping


@dataclass(frozen=True)
class Port:
    name: str
    size: int = 1
    description: str = ""


@dataclass
class Region:
    """Base class. Subclasses set ``name``, ``inputs``, ``outputs``."""

    name: str = "region"
    inputs: tuple = ()
    outputs: tuple = ()
    # Anatomical metadata (used in docs and connectome checks)
    full_name: str = ""
    references: tuple = ()
    params: Dict[str, Any] = field(default_factory=dict)

    # --- lifecycle ---------------------------------------------------
    def reset(self, rng=None) -> None:  # pragma: no cover - default no-op
        """Clear fast state (trial/episode start). Learned weights stay."""

    def reset_learning(self, rng=None) -> None:
        """Clear learned weights as well (new simulated subject)."""
        self.reset(rng)

    def step(self, inputs: Mapping[str, Any], field: "NeuromodulatorField",
             dt: float) -> Dict[str, Any]:
        raise NotImplementedError

    def learn(self, field: "NeuromodulatorField", dt: float) -> None:
        """Plasticity. Default: no learning."""

    def state(self) -> Dict[str, Any]:
        """Snapshot of internal state for logging/plots."""
        return {}

    # --- helpers -------------------------------------------------------
    def input_names(self) -> Iterable[str]:
        return [p.name for p in self.inputs]

    def output_names(self) -> Iterable[str]:
        return [p.name for p in self.outputs]


from .neuromod import NeuromodulatorField  # noqa: E402  (type reference)
