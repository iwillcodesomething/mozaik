"""V4 circuit: V3 + emotion.

Adds the insula (aversive body signals), the amygdala (aversive learning,
fear output, emotional modulation of memory, extra weight of losses), the
infralimbic part of the ventromedial prefrontal cortex (extinction
memory), the dorsal anterior cingulate (surprise, conflict, errors,
directed exploration) and the hypothalamic stress-hormone axis
(CRH -> ACTH -> cortisol).

Two V2/V3 placeholders become anatomical routes here:
  * stress no longer reaches the locus coeruleus directly; it passes
    through the central amygdala (CeA -> LC, CRF);
  * the unsigned surprise reaching the LC now comes from the ACC.
Neither changes the signal those findings used.
"""
from __future__ import annotations

from ..core import Brain, Connectome, NeuromodulatorField, Pathway
from ..regions import (AnteriorCingulate, Amygdala, BasalForebrain,
                       EntorhinalCortex, Hippocampus, Hypothalamus, Insula,
                       LocusCoeruleus, Neocortex, PrefrontalCortex, Raphe,
                       SensoryInput, Striatum, VentromedialPFC, VTA)
from .v3 import v3_connectome

ORDER = ["sensory", "insula", "entorhinal", "hippocampus", "neocortex", "pfc",
         "vmpfc", "amygdala", "hypothalamus", "striatum", "vta", "acc", "lc",
         "bf", "raphe"]

_REPLACED = {("world.stress", "lc.stress"), ("vta.rpe", "lc.surprise")}


def v4_connectome() -> Connectome:
    P = Pathway
    old = v3_connectome()
    kept = [p for p in old.pathways if (p.source, p.target) not in _REPLACED]
    c = Connectome(kept)
    return c.add(
        # --- task inputs (placeholders) ---
        P("world.shock", "insula.nociception", "-",
          reference="ağrı/şok: spinotalamik yol -> talamus -> arka insula (Craig 2002)"),
        P("world.prospect", "insula.prospect", "-",
          reference="gösterilen kazanç/kayıp (yer tutucu, V5'te görme korteksi)"),
        P("world.prospect", "pfc.prospect", "-",
          reference="gösterilen kazanç/kayıp (yer tutucu, V5'te görme korteksi)"),
        P("world.stress", "amygdala.threat", "glutamate",
          reference="koşulsuz tehdit/stres etkeni (yer tutucu; V5 duyusal girdi)"),
        P("world.emotional", "amygdala.arousal", "glutamate",
          reference="uyarıcının duygusal yükü (yer tutucu; V5 duyusal korteks)"),
        P("world.elapsed", "amygdala.elapsed", "-", reference="geçen süre"),
        P("world.elapsed", "hypothalamus.elapsed", "-", reference="geçen süre"),
        P("world.dexamethasone", "hypothalamus.dexamethasone", "-",
          reference="ilaç: deksametazon (GR agonisti)"),
        P("world.samples", "pfc.samples", "-",
          reference="ekranda duran önceki sonuçlar (yer tutucu, V5)"),
        P("world.horizon", "acc.horizon", "-", reference="kalan seçim sayısı"),
        P("world.flanker", "striatum.flanker", "glutamate",
          reference="hedef ve yan uyarıcıların yönü (yer tutucu; V5 görme korteksi)"),
        P("world.flanker", "pfc.flanker", "-", reference="görev ekranı"),
        # --- anatomical pathways ---
        P("insula.aversive", "amygdala.us", "glutamate",
          reference="insula -> lateral amigdala, şok bilgisi (Shi & Davis 1999)"),
        P("insula.loss", "amygdala.loss", "glutamate",
          reference="ön insula -> amigdala (Augustine 1996)"),
        P("hippocampus.features", "amygdala.features", "glutamate",
          reference="ventral CA1/subikulum ve entorinal -> BLA (Pitkänen ve ark. 2000)"),
        P("hippocampus.context_rep", "amygdala.context", "glutamate",
          reference="ventral hipokampus -> BLA, bağlam (Maren & Fanselow 1995)"),
        P("hippocampus.features", "vmpfc.features", "glutamate",
          reference="ventral hipokampus -> infralimbik (Hoover & Vertes 2007)"),
        P("hippocampus.context_rep", "vmpfc.context", "glutamate",
          reference="ventral hipokampus -> infralimbik (Hoover & Vertes 2007)"),
        P("vmpfc.extinction", "amygdala.extinction", "glutamate",
          reference="infralimbik -> ara hücreler (ITC) -> CeA inhibisyonu "
                    "(Quirk & Mueller 2008)"),
        P("amygdala.error", "vmpfc.error", "glutamate",
          reference="BLA -> infralimbik (Senn ve ark. 2014)"),
        P("amygdala.error", "hippocampus.aversive_error", "glutamate",
          reference="BLA -> entorinal/hipokampus"),
        P("amygdala.us", "hippocampus.outcome", "glutamate",
          reference="BLA -> entorinal/hipokampus, kötü sonuç bilgisi"),
        P("amygdala.memory_mod", "hippocampus.modulation", "glutamate",
          reference="BLA -> hipokampus, duygusal bellek düzenlemesi (McGaugh 2004)"),
        P("amygdala.aversive_values", "striatum.option_values", "glutamate",
          reference="BLA -> ventral striatum (Ambroggi ve ark. 2008)"),
        P("amygdala.cea", "lc.stress", "CRF",
          reference="CeA -> LC, CRF (Valentino & Van Bockstaele 2008)"),
        P("amygdala.cea", "hypothalamus.stress", "GABA/CRF",
          reference="CeA -> BNST -> PVN (Herman ve ark. 2005)"),
        P("hypothalamus.cortisol", "hippocampus.cortisol", "kortizol",
          reference="dolaşımdaki kortizol, hipokampal GR/MR"),
        P("hippocampus.hpa_inhibition", "hypothalamus.inhibition", "glutamate",
          reference="ventral subikulum -> BNST -> PVN freni (Herman ve ark. 2005)"),
        P("pfc.option_values", "striatum.option_values", "glutamate",
          reference="OFC/vmPFC -> ventral striatum"),
        P("pfc.counts", "acc.counts", "glutamate", reference="PFC -> ACC"),
        P("acc.bonus", "striatum.option_values", "glutamate",
          reference="ACC -> striatum (Haber 2003)"),
        P("pfc.attention", "striatum.attention", "glutamate",
          reference="lateral PFC dikkati -> duyusal-motor yol (Miller & Cohen 2001)"),
        P("acc.control", "pfc.control", "glutamate",
          reference="ACC -> lateral PFC (Kerns ve ark. 2004)"),
        P("acc.caution", "striatum.caution", "glutamate",
          reference="mPFC/ACC -> subtalamik çekirdek, eşik yükselir "
                    "(Cavanagh ve ark. 2011)"),
        P("striatum.responses", "acc.responses", "glutamate",
          reference="yanıt kanalları -> ACC (Botvinick ve ark. 2001)"),
        P("striatum.responded", "acc.responded", "-", reference="yanıt verildi"),
        P("vta.rpe", "acc.rpe", "dopamine",
          reference="VTA -> ACC (Holroyd & Coles 2002)"),
        P("acc.surprise", "lc.surprise", "glutamate",
          reference="ACC/OFC -> LC (Aston-Jones & Cohen 2005)"),
    )


def build_v4(seed: int = 0, n_cues: int = 4, n_bins: int = 20,
             dt: float = 0.1, striatum: dict | None = None,
             pfc: dict | None = None, vta: dict | None = None,
             lc: dict | None = None, bf: dict | None = None,
             raphe: dict | None = None, sensory: dict | None = None,
             entorhinal: dict | None = None, hippocampus: dict | None = None,
             neocortex: dict | None = None, insula: dict | None = None,
             amygdala: dict | None = None, vmpfc: dict | None = None,
             acc: dict | None = None, hypothalamus: dict | None = None,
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
    n_ctx = hc.max_states * hc.n_contexts
    am_kw = dict(n_features=hc.n_features, n_context=n_ctx)
    am_kw.update(amygdala or {})
    vm_kw = dict(n_in=hc.n_features + n_ctx)
    vm_kw.update(vmpfc or {})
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
    brain = Brain([sens, Insula(**(insula or {})), ec, hc, nc, pf,
                   VentromedialPFC(**vm_kw), Amygdala(**am_kw),
                   Hypothalamus(**(hypothalamus or {})), stri, v,
                   AnteriorCingulate(**(acc or {})),
                   LocusCoeruleus(**(lc or {})), BasalForebrain(**(bf or {})),
                   Raphe(**(raphe or {}))],
                  v4_connectome(), order=ORDER, field=field, dt=dt, seed=seed)
    brain.reset_learning()
    return brain
