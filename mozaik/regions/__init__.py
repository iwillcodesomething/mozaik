"""Brain regions. Each region lives in its own package with its own tests."""
from .sensory.model import SensoryInput
from .vta.model import VTA
from .striatum.model import Striatum
from .pfc.model import PrefrontalCortex

REGISTRY = {cls.__name__: cls for cls in (SensoryInput, VTA, Striatum,
                                           PrefrontalCortex)}

__all__ = ["SensoryInput", "VTA", "Striatum", "PrefrontalCortex", "REGISTRY"]
