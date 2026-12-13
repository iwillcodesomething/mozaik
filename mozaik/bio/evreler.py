"""Life stages (H3): baby, adolescent, adult.

The adult is the network as tuned. A stage changes only a few anatomical and
physiological quantities, each from a published developmental finding. It never
changes a behaviour directly: how a teenager stops, learns or extinguishes fear
has to come out of the network.

The sizes of the changes are round values read from the cited studies, chosen
before any stage was run and never adjusted to make a finding pass
(KARARLAR #84). They are rough: developmental studies report ranges, often in
rodents, and a stage here is one typical brain, not an age band.

What a stage can change
- ``kontrol``: weight of prefrontal top-down projections (PFC, right IFG and
  infralimbic cortex onto striatum, STN, motor cortex, amygdala). Prefrontal
  grey matter and fronto-striatal white matter mature last, into the
  mid-twenties (Gogtay et al. 2004; Liston et al. 2006; Casey et al. 2008).
- ``gecikme``: conduction delay of long cortical projections (cortex to cortex
  and cortex to subcortex). Myelination of long tracts continues through
  adolescence (Paus et al. 2001, 2005); unmyelinated axons conduct several
  times slower.
- ``yogunluk``: number of prefrontal synapses. Frontal synapse density peaks in
  early childhood at about 1.5-2 times the adult value and is pruned through
  adolescence (Huttenlocher 1979; Huttenlocher & Dabholkar 1997; Petanjek et
  al. 2011). More inputs are given proportionally weaker weights, as in
  ``Network(fan_scale)``, so the mean input is unchanged; only its spread and
  the number of plastic synapses change.
- ``da_ogrenme``: gain of the dopamine learning signal at striatal synapses.
  Striatal D1 and D2 receptor density in rats peaks in adolescence about
  30-40 % above the adult level and is then pruned (Teicher et al. 1995;
  Andersen et al. 1997); adolescent dopamine neurons also fire faster
  (McCutcheon & Marinelli 2009).
- ``plastisite``: learning rate of all plastic synapses. Young brains are more
  plastic (critical periods; Hensch 2005); used for the baby only.
"""
from __future__ import annotations

from dataclasses import dataclass

# prefrontal sources of top-down control
KONTROL_KAYNAK = ("PFC", "rIFG", "IL")
# long cortical projections: source and target both in this set, or source
# cortical and target subcortical; local loops (same population, FS) excluded
KORTEKS = ("PFC", "rIFG", "IL", "CTX_sens", "M1", "A1")


@dataclass(frozen=True)
class Evre:
    ad: str
    yas: str
    kontrol: float = 1.0
    gecikme: float = 1.0
    yogunluk: float = 1.0
    da_ogrenme: float = 1.0
    plastisite: float = 1.0
    not_: str = ""


EVRELER = {
    "yetiskin": Evre("Yetişkin", "25-35 yaş"),
    "ergen": Evre("Ergen", "14-16 yaş", kontrol=0.8, gecikme=1.2, yogunluk=1.15, da_ogrenme=1.3,
                  not_="Prefrontal kontrol %20 zayıf, uzun yollar %20 yavaş, prefrontal sinaps %15 fazla, "
                       "dopamin öğrenme sinyali %30 güçlü."),
    "bebek": Evre("Bebek", "1-2 yaş", kontrol=0.4, gecikme=2.0, yogunluk=1.6, da_ogrenme=1.0, plastisite=2.0,
                  not_="Prefrontal kontrol %60 zayıf, uzun yollar iki kat yavaş, prefrontal sinaps %60 fazla, "
                       "öğrenme hızı iki kat (dil hattı bu evreyle eğitilir)."),
}


def _base(name: str) -> str:
    for k in ("CTX_sens", "STR_D1", "STR_D2", "M1", "STN", "GPe", "GPi", "TH_mot", "HPC_time"):
        if name.startswith(k):
            return k
    return name


def uygula(evre: Evre, pre: str, post: str, kw: dict) -> dict:
    """Return the connection keywords changed for this stage."""
    if evre.ad == "Yetişkin":
        return kw
    kw = dict(kw)
    bp, bq = _base(pre), _base(post)
    w = kw.get("w", 0.05)
    wmax = kw.get("w_max") or 3.0 * w
    m = 1.0
    if bp in KONTROL_KAYNAK and bq not in KONTROL_KAYNAK and bq != "PFC_FS":
        m *= evre.kontrol
    if bp == "PFC" and bq in ("PFC", "PFC_FS") and evre.yogunluk != 1.0:
        kw["p"] = min(1.0, kw.get("p", 0.1) * evre.yogunluk)
        m /= evre.yogunluk
    kw["w"], kw["w_max"] = w * m, wmax * m
    if bp in KORTEKS and bq != bp and not bq.endswith("_FS") and evre.gecikme != 1.0:
        kw["delay"] = max(1, int(round(kw.get("delay", 2) * evre.gecikme)))
    if kw.get("plastic"):
        lr = kw.get("lr", 0.0) * evre.plastisite
        if kw.get("plastic") in ("d1", "d2") and kw.get("modulator", "da") == "da" and bq.startswith(("STR", "VS")):
            lr *= evre.da_ogrenme
        kw["lr"] = lr
    return kw
