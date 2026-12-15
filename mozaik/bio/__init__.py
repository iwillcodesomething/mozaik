"""Biological layer: spiking neuron populations, synapses with conduction
delays, and dopamine-modulated plasticity. Pure NumPy/SciPy; no runtime
external services. See docs/GERCEKCILIK.md and docs/BIYOLOJIK.md."""
from .engine import CELL_TYPES, Network, Population, Projection

__all__ = ["CELL_TYPES", "Network", "Population", "Projection"]
