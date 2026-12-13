"""V3 circuit: V2 + memory.

Adds the entorhinal cortex (grid cells, item and context input), the
hippocampus (place cells, episodic store, situation inference) and the
neocortex as the slow long-term store. Cue features now reach the
striatum through the hippocampus, which adds cue x situation
conjunctions (and place cells) to them.
"""
from __future__ import annotations

from ..core import Brain, Connectome, NeuromodulatorField, Pathway
from ..regions import (BasalForebrain, EntorhinalCortex, Hippocampus,
                       LocusCoeruleus, Neocortex, PrefrontalCortex, Raphe,
                       SensoryInput, Striatum, VTA)
from .v2 import v2_connectome

ORDER = ["sensory", "entorhinal", "hippocampus", "neocortex", "pfc",
         "striatum", "vta", "lc", "bf", "raphe"]


def v3_connectome() -> Connectome:
    P = Pathway
    old = v2_connectome()
    # cue features now pass through the hippocampus on their way to the
    # striatum (entorhinal-hippocampal output -> ventral striatum)
    kept = [p for p in old.pathways
            if not (p.source == "sensory.features" and p.target == "striatum.features")]
    c = Connectome(kept)
    return c.add(
        # --- task inputs (placeholders) ---
        P("world.position", "entorhinal.position", "-",
          reference="konum (yol entegrasyonu yer tutucu; V6)"),
        P("world.context", "entorhinal.context", "-",
          reference="bağlam (ortam) girdisi; yer tutucu, V5'te duyusal korteks"),
        P("world.pattern", "entorhinal.item", "-",
          reference="öğrenilecek madde (yer tutucu, V5'te duyusal korteks)"),
        P("world.recall_cue", "entorhinal.cue", "-", reference="hatırlama ipucu"),
        P("world.encode", "hippocampus.encode", "-",
          reference="kodlama gücü (dikkat; yer tutucu)"),
        P("world.reward", "hippocampus.outcome", "glutamate",
          reference="sonuç bilgisi; yer tutucu, V4'te amigdala/LEC üzerinden"),
        P("world.sleep", "hippocampus.sleep", "-",
          reference="uyku anahtarı (beyin sapı/hipotalamus; yer tutucu, V9)"),
        P("world.sleep", "bf.sleep", "-",
          reference="yavaş dalga uykusunda bazal önbeyin susar (Jasper & "
                    "Tessier 1971); yer tutucu, V9"),
        P("world.elapsed", "hippocampus.elapsed", "-", reference="geçen süre"),
        P("world.nav", "striatum.nav_options", "-", reference="yön seçenekleri"),
        # --- anatomical pathways ---
        P("sensory.features", "hippocampus.features", "glutamate",
          reference="duyusal korteks -> entorinal -> hipokampus (perforant yol)"),
        P("entorhinal.grid", "hippocampus.grid", "glutamate",
          reference="MEC katman II -> DG/CA3 perforant yol (Witter 2007)"),
        P("entorhinal.context_code", "hippocampus.context", "glutamate",
          reference="LEC -> hipokampus (Knierim ve ark. 2014)"),
        P("entorhinal.pattern", "hippocampus.pattern", "glutamate",
          reference="entorinal -> DG -> CA3 (Witter 2007)"),
        P("entorhinal.cue_code", "hippocampus.cue", "glutamate",
          reference="entorinal -> CA3 doğrudan yol"),
        P("entorhinal.cue_code", "neocortex.cue", "glutamate",
          reference="ilişki korteksi girdisi"),
        P("hippocampus.replay", "neocortex.replay", "glutamate",
          reference="CA1 -> subikulum -> derin entorinal -> neokorteks, uyku "
                    "tekrarı (Ji & Wilson 2007)"),
        P("hippocampus.recalled", "neocortex.hc_recalled", "glutamate",
          reference="CA1 -> entorinal katman V -> neokorteks"),
        P("hippocampus.recall_conf", "neocortex.hc_conf", "glutamate",
          reference="CA1 -> entorinal katman V -> neokorteks"),
        P("hippocampus.recall_weights", "neocortex.hc_weights", "glutamate",
          reference="hipokampal hatırlama sürücüsü, derin EC üzerinden ilişkilendirme "
                    "korteksine (Squire & Alvarez 1995)"),
        P("hippocampus.features", "striatum.features", "glutamate",
          reference="ventral subikulum/CA1 -> nucleus accumbens (Groenewegen "
                    "ve ark. 1987); yer hücreleri -> striatum (Foster ve ark. 2000)"),
    )


def build_v3(seed: int = 0, n_cues: int = 4, n_bins: int = 20,
             dt: float = 0.1, striatum: dict | None = None,
             pfc: dict | None = None, vta: dict | None = None,
             lc: dict | None = None, bf: dict | None = None,
             raphe: dict | None = None, sensory: dict | None = None,
             entorhinal: dict | None = None, hippocampus: dict | None = None,
             neocortex: dict | None = None,
             tonic_dopamine: float = 0.0, tonic_noradrenaline: float = 0.0,
             tonic_serotonin: float = 0.0,
             tonic_acetylcholine: float = 0.0) -> Brain:
    sens = SensoryInput(n_cues=n_cues, n_bins=n_bins, **(sensory or {}))
    ec = EntorhinalCortex(**(entorhinal or {}))
    hc_kw = dict(n_grid=ec.n_grid, csc_size=sens.n_features)
    hc_kw.update(hippocampus or {})
    hc = Hippocampus(**hc_kw)
    nc_kw = dict(mem_size=hc.mem_size, mem_k=hc.mem_k)
    nc_kw.update(neocortex or {})
    nc = Neocortex(**nc_kw)
    stri = Striatum(n_features=hc.n_features, **(striatum or {}))
    pf = PrefrontalCortex(**(pfc or {}))
    v = VTA(**(vta or {}))
    if v.release_gain != stri.release_gain:
        raise ValueError("VTA and striatum must agree on dopamine gain")
    field = NeuromodulatorField()
    field.tonic_offset.update(dopamine=tonic_dopamine,
                              noradrenaline=tonic_noradrenaline,
                              serotonin=tonic_serotonin,
                              acetylcholine=tonic_acetylcholine)
    brain = Brain([sens, ec, hc, nc, pf, stri, v, LocusCoeruleus(**(lc or {})),
                   BasalForebrain(**(bf or {})), Raphe(**(raphe or {}))],
                  v3_connectome(), order=ORDER, field=field, dt=dt, seed=seed)
    brain.reset_learning()
    return brain
