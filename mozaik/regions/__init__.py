"""Brain regions. Each region lives in its own package with its own tests."""
from .sensory.model import SensoryInput
from .vta.model import VTA
from .striatum.model import Striatum
from .pfc.model import PrefrontalCortex
from .locus_coeruleus.model import LocusCoeruleus
from .basal_forebrain.model import BasalForebrain
from .raphe.model import Raphe
from .entorhinal.model import EntorhinalCortex
from .hippocampus.model import Hippocampus
from .neocortex.model import Neocortex
from .insula.model import Insula
from .amygdala.model import Amygdala
from .vmpfc.model import VentromedialPFC
from .acc.model import AnteriorCingulate
from .hypothalamus.model import Hypothalamus

REGISTRY = {cls.__name__: cls for cls in (SensoryInput, VTA, Striatum,
                                           PrefrontalCortex, LocusCoeruleus,
                                           BasalForebrain, Raphe, EntorhinalCortex,
                                           Hippocampus, Neocortex, Insula, Amygdala,
                                           VentromedialPFC, AnteriorCingulate,
                                           Hypothalamus)}

__all__ = ["SensoryInput", "VTA", "Striatum", "PrefrontalCortex",
           "LocusCoeruleus", "BasalForebrain", "Raphe", "EntorhinalCortex",
           "Hippocampus", "Neocortex", "Insula", "Amygdala", "VentromedialPFC",
           "AnteriorCingulate", "Hypothalamus", "REGISTRY"]
