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

import numpy as np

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
    sonme: float = 1.0
    not_: str = ""


# How much of its learning rate the extinction pathway keeps in adolescence.
# Measured, not guessed: in this brain the extinction pathway carries the whole
# of extinction, so at 0 a conditioned fear does not fade at all (remaining
# share +1,00 on every screening seed) and anywhere above about 0,02 it fades
# completely, as in the adult. The curve between 0,02 and 1 is smooth, so 0,02
# is where an adolescent still extinguishes but less than an adult does, which
# is what the finding asks for. A fitted number: fit on the tuning seeds alone,
# judged on the separate group, listed in `holdout.py` (KARARLAR #125).
ERGEN_SONME = 0.02

# The synapses that learn while a fear is being extinguished (KARARLAR #118):
# the tone's own links into the infralimbic cortex and into the extinction
# cells of the amygdala. Nothing else in the brain learns an extinction.
SONME_HEDEF = ("IL", "BLA_ext")


# One brain, one developmental schedule (KARARLAR #87). Each row is an age in
# years and the factors at that age; between rows the factors change linearly.
# The rows at 1.5, 15 and 30 years are the baby, adolescent and adult of
# KARARLAR #84 (unchanged); the rows in between follow the shape of the same
# studies: prefrontal control and myelination mature steadily into the
# mid-twenties, prefrontal synapse density peaks in early childhood and is
# pruned through adolescence, striatal dopamine receptors peak in mid-
# adolescence, plasticity falls through childhood. Rough and round, not tuned.
# The last column is the extinction pathway's own learning rate. It dips in
# adolescence and is 1 everywhere else, because that is the shape the finding
# rests on: adolescent mice and people extinguish a conditioned fear far less
# than children or adults do, and the infralimbic cortex, which carries
# extinction, does not engage in them (Pattwell et al. 2012). The depth of the
# dip is a fitted number, fit on the tuning seeds alone and listed in
# `holdout.py` (KARARLAR #125).
TAKVIM = (
    # yas  kontrol gecikme yogunluk da_ogrenme plastisite sonme
    (0.5,  0.30,   2.50,   1.40,    1.00,      2.50,      1.00),
    (1.5,  0.40,   2.00,   1.60,    1.00,      2.00,      1.00),
    (5.0,  0.55,   1.50,   1.50,    1.00,      1.50,      1.00),
    (10.0, 0.70,   1.30,   1.30,    1.10,      1.20,      1.00),
    (15.0, 0.80,   1.20,   1.15,    1.30,      1.00,      ERGEN_SONME),
    (20.0, 0.92,   1.08,   1.05,    1.15,      1.00,      1.00),
    (25.0, 1.00,   1.00,   1.00,    1.00,      1.00,      1.00),
    (30.0, 1.00,   1.00,   1.00,    1.00,      1.00,      1.00),
)
ALANLAR = ("kontrol", "gecikme", "yogunluk", "da_ogrenme", "plastisite", "sonme")


def takvim(yas: float, ad: str | None = None) -> Evre:
    """The stage factors at this age (years), from the schedule above."""
    yaslar = [r[0] for r in TAKVIM]
    vals = {k: float(np.interp(yas, yaslar, [r[i + 1] for r in TAKVIM])) for i, k in enumerate(ALANLAR)}
    if ad is None:
        ad = "Yetişkin" if yas >= 25 else f"{yas:g} yaş"
    return Evre(ad, f"{yas:g} yaş", **vals)


EVRELER = {
    "yetiskin": Evre("Yetişkin", "25-35 yaş"),
    "ergen": Evre("Ergen", "14-16 yaş", kontrol=0.8, gecikme=1.2, yogunluk=1.15, da_ogrenme=1.3,
                  sonme=ERGEN_SONME,
                  not_="Prefrontal kontrol %20 zayıf, uzun yollar %20 yavaş, prefrontal sinaps %15 fazla, "
                       "dopamin öğrenme sinyali %30 güçlü, sönme yolunun öğrenme hızı düşük."),
    "bebek": Evre("Bebek", "1-2 yaş", kontrol=0.4, gecikme=2.0, yogunluk=1.6, da_ogrenme=1.0, plastisite=2.0,
                  not_="Prefrontal kontrol %60 zayıf, uzun yollar iki kat yavaş, prefrontal sinaps %60 fazla, "
                       "öğrenme hızı iki kat (dil hattı bu evreyle eğitilir)."),
}
# the three named stages are snapshots of the schedule
EVRE_YASI = {"bebek": 1.5, "ergen": 15.0, "yetiskin": 30.0}


def evre_al(evre: str) -> Evre:
    """A named stage ("bebek", "ergen", "yetiskin") or any age on the
    schedule written as "yas:7"."""
    if evre.startswith("yas:"):
        return takvim(float(evre[4:]))
    return EVRELER[evre]


def evre_yasi(evre: str) -> float:
    return float(evre[4:]) if evre.startswith("yas:") else EVRE_YASI.get(evre, 30.0)


def _base(name: str) -> str:
    for k in ("CTX_sens", "BLA_ext", "STR_D1", "STR_D2", "M1", "STN", "GPe", "GPi", "TH_mot", "HPC_time"):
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
        if bq in SONME_HEDEF and evre.sonme != 1.0:
            lr *= evre.sonme
        kw["lr"] = lr
    return kw


def _carpanlar(evre: Evre, pre: str, post: str, kw: dict):
    """(weight factor, delay factor, learning-rate factor) of one connection,
    without the synapse-density change (which needs rewiring)."""
    bp, bq = _base(pre), _base(post)
    m = evre.kontrol if (bp in KONTROL_KAYNAK and bq not in KONTROL_KAYNAK and bq != "PFC_FS") else 1.0
    d = evre.gecikme if (bp in KORTEKS and bq != bp and not bq.endswith("_FS")) else 1.0
    lr = 1.0
    if kw.get("plastic"):
        lr = evre.plastisite
        if bq in SONME_HEDEF and evre.sonme != 1.0:
            lr *= evre.sonme
        if kw.get("plastic") in ("d1", "d2") and kw.get("modulator", "da") == "da" and bq.startswith(("STR", "VS")):
            lr *= evre.da_ogrenme
    return m, d, lr


def yasa_gec(sk, yas: float):
    """Let a built brain grow (or be set) to ``yas`` years in place, keeping
    everything it has learned: weights keep their learned differences and are
    only multiplied by the change in prefrontal control, delays follow
    myelination, learning rates follow the schedule. Synapse density is not
    rewired in place: its mean input is unchanged by design, and pruning of
    single synapses is left to a later step (KARARLAR #87)."""
    eski = getattr(sk, "yas", evre_yasi(getattr(sk, "evre", "yetiskin")))
    a, b = takvim(eski), takvim(yas)
    for pr in sk.net.projs:
        kw = dict(plastic=pr.plastic, modulator=pr.modulator)
        ma, da, la = _carpanlar(a, pr.pre.name, pr.post.name, kw)
        mb, db, lb = _carpanlar(b, pr.pre.name, pr.post.name, kw)
        delay = None
        if db != da:
            d0 = pr.delay / da
            delay = int(round(d0 * db))
        sk.net.rescale_projection(pr, w=mb / ma, lr=(lb / la) if la else 1.0, delay=delay)
    sk.yas = yas
    return sk
