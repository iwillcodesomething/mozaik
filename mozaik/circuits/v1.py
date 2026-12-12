"""V1 circuit: reward loop (VTA, striatum, prefrontal cortex)."""
from __future__ import annotations

from ..core import Brain, Connectome, NeuromodulatorField, Pathway
from ..regions import PrefrontalCortex, SensoryInput, Striatum, VTA


def v1_connectome() -> Connectome:
    P = Pathway
    return Connectome().add(
        # --- inputs from the task (placeholders for later regions) ---
        P("world.cue", "sensory.cue", "-", reference="görev girdisi"),
        P("world.state", "sensory.state", "-", reference="görev girdisi"),
        P("world.reward", "vta.reward", "glutamate/ACh",
          reference="lateral hipotalamus, PPTg -> VTA (yer tutucu; V4)"),
        P("world.options", "striatum.options", "-", reference="görev girdisi"),
        P("world.options", "pfc.options", "-", reference="görev girdisi"),
        P("world.offers", "striatum.offers", "-", reference="görev girdisi"),
        P("world.offers", "pfc.offers", "-", reference="görev girdisi"),
        P("world.outcome", "pfc.outcome", "-",
          reference="duyusal sonuç bilgisi (yer tutucu; V5)"),
        P("world.outcome_values", "pfc.outcome_values", "-",
          reference="motivasyonel durum (yer tutucu; V4 hipotalamus/insula)"),
        P("world.go_cue", "striatum.go_cue", "glutamate",
          reference="duyusal korteks -> striatum (yer tutucu; V5)"),
        P("world.stop_cue", "pfc.stop_cue", "glutamate",
          reference="duyusal korteks -> rIFG (yer tutucu; V5)"),
        # --- anatomical pathways ---
        P("sensory.features", "striatum.features", "glutamate",
          reference="korteks/talamus/hipokampus -> ventral striatum"),
        P("sensory.state_id", "striatum.state_id", "glutamate",
          reference="kortikostriatal yol"),
        P("sensory.state_id", "pfc.state_id", "glutamate",
          reference="duyusal -> prefrontal"),
        P("striatum.value", "vta.value", "GABA",
          reference="nükleus akumbens -> VTA (Watabe-Uchida ve ark. 2012)"),
        P("pfc.goal_values", "striatum.goal_values", "glutamate",
          reference="OFC/mPFC -> dorsomedial striatum (Haber 2003)"),
        P("pfc.patient_values", "striatum.patient_values", "glutamate",
          reference="lateral PFC -> kaudat (Haber 2003; McClure ve ark. 2004)"),
        P("pfc.stop", "striatum.stop", "glutamate",
          reference="rIFG -> STN 'hiperdirekt yol' (Aron ve ark. 2007); "
                    "V1'de doğrudan striatal go sürecine kısaltıldı, V6'da STN eklenecek"),
        P("striatum.choice", "pfc.action", "GABA->glutamate",
          reference="bazal ganglion -> talamus -> korteks döngüsü "
                    "(Alexander, DeLong & Strick 1986)"),
    )


def build_v1(seed: int = 0, n_cues: int = 4, n_bins: int = 20,
             dt: float = 0.1, striatum: dict | None = None,
             pfc: dict | None = None, vta: dict | None = None,
             tonic_dopamine: float = 0.0) -> Brain:
    sens = SensoryInput(n_cues=n_cues, n_bins=n_bins)
    stri = Striatum(n_features=sens.n_features, **(striatum or {}))
    pf = PrefrontalCortex(**(pfc or {}))
    v = VTA(**(vta or {}))
    if v.release_gain != stri.release_gain:
        raise ValueError("VTA and striatum must agree on dopamine gain")
    field = NeuromodulatorField()
    field.tonic_offset["dopamine"] = tonic_dopamine
    brain = Brain([sens, pf, stri, v], v1_connectome(),
                  order=["sensory", "pfc", "striatum", "vta"],
                  field=field, dt=dt, seed=seed)
    brain.reset_learning()
    return brain
