"""V2 circuit: V1 reward loop + arousal and attention.

Adds locus coeruleus (noradrenaline), basal forebrain (acetylcholine) and
dorsal raphe (serotonin). Their transmitters reach targets through the
shared neuromodulator field; the pathways below carry the inputs that
drive these nuclei.
"""
from __future__ import annotations

from ..core import Brain, Connectome, NeuromodulatorField, Pathway
from ..regions import (BasalForebrain, LocusCoeruleus, PrefrontalCortex, Raphe,
                       SensoryInput, Striatum, VTA)
from .v1 import v1_connectome

ORDER = ["sensory", "pfc", "striatum", "vta", "lc", "bf", "raphe"]


def v2_connectome() -> Connectome:
    P = Pathway
    c = v1_connectome()
    return c.add(
        # --- task inputs (placeholders) ---
        P("world.signal", "sensory.signal", "-", reference="görev girdisi"),
        P("world.distractor", "sensory.distractor", "-",
          reference="görev girdisi (dikkat dağıtıcı)"),
        P("world.distractor", "pfc.distractor", "glutamate",
          reference="dikkat dağıtıcının fark edilmesi (yer tutucu; V5)"),
        P("world.task_demand", "pfc.task_demand", "-",
          reference="görev talimatı (yer tutucu)"),
        P("world.waiting", "pfc.waiting", "-",
          reference="geçen süre (yer tutucu; V3 hipokampus zaman hücreleri)"),
        P("world.stress", "lc.stress", "CRF",
          reference="amigdala merkez çekirdeği -> LC, CRF (Valentino & Van "
                    "Bockstaele 2008); yer tutucu, V4'te amigdala"),
        P("world.reward", "lc.feedback", "-",
          reference="sonuç anı bilgisi (yer tutucu)"),
        P("world.raphe_stim", "raphe.stim", "-",
          reference="optogenetik uyarım (Miyazaki ve ark. 2014)"),
        # --- anatomical pathways ---
        P("vta.rpe", "lc.surprise", "glutamate",
          reference="ACC/OFC -> LC (Aston-Jones & Cohen 2005). V2'de "
                    "işaretsiz sürpriz VTA'nın hatasından alınıyor; V4'te "
                    "anterior singulat eklenince oradan gelecek"),
        P("sensory.evidence", "pfc.evidence", "glutamate",
          reference="duyusal korteks -> prefrontal"),
        P("pfc.demand", "bf.demand", "glutamate",
          reference="prefrontal -> bazal önbeyin (Zaborszky ve ark. 1997; "
                    "Sarter ve ark. 2006)"),
        P("pfc.wait_values", "striatum.wait_values", "glutamate",
          reference="mPFC/OFC -> striatum"),
    )


def build_v2(seed: int = 0, n_cues: int = 4, n_bins: int = 20,
             dt: float = 0.1, striatum: dict | None = None,
             pfc: dict | None = None, vta: dict | None = None,
             lc: dict | None = None, bf: dict | None = None,
             raphe: dict | None = None, sensory: dict | None = None,
             tonic_dopamine: float = 0.0, tonic_noradrenaline: float = 0.0,
             tonic_serotonin: float = 0.0,
             tonic_acetylcholine: float = 0.0) -> Brain:
    sens = SensoryInput(n_cues=n_cues, n_bins=n_bins, **(sensory or {}))
    stri = Striatum(n_features=sens.n_features, **(striatum or {}))
    pf = PrefrontalCortex(**(pfc or {}))
    v = VTA(**(vta or {}))
    if v.release_gain != stri.release_gain:
        raise ValueError("VTA and striatum must agree on dopamine gain")
    field = NeuromodulatorField()
    field.tonic_offset.update(dopamine=tonic_dopamine,
                              noradrenaline=tonic_noradrenaline,
                              serotonin=tonic_serotonin,
                              acetylcholine=tonic_acetylcholine)
    brain = Brain([sens, pf, stri, v, LocusCoeruleus(**(lc or {})),
                   BasalForebrain(**(bf or {})), Raphe(**(raphe or {}))],
                  v2_connectome(), order=ORDER, field=field, dt=dt, seed=seed)
    brain.reset_learning()
    return brain
