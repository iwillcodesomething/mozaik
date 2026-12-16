"""Pull connection strengths from the human atlas table.

The table (`aal_baglanti.csv`) is one number per pair of Mozaik regions: how
strongly a human brain connects them, relative to the strongest pair, measured
with diffusion MRI across 88 adults. `scripts/veri/aal_baglanti.py` builds it
and `KAYNAK.md` beside it says where it came from.

The atlas does not replace the literature wiring; it bends it. Each connection
keeps the weight the literature gave it and is multiplied by how far that
pair's atlas value sits from the average mapped pair, with `kazanc` deciding
how far the atlas gets to pull. At 0 nothing changes and the brain is
bit-identical, which is the default.

Four things the atlas cannot say, and so is not allowed to say here:
  * It measures no direction. A pair has one number for both ways.
  * An empty cell is not an absent pathway. Tractography misses long and
    crossing fibres, so a zero is read as "nothing measured" and leaves the
    literature weight alone, counted in `rapor()` rather than dropped.
  * It covers no brainstem or hypothalamic nucleus, no ventral striatum and
    no cerebellum, so those connections are never touched.
  * It cannot tell two populations apart that live in one atlas region. The
    direct and indirect striatal pathways are both the putamen and caudate to
    this atlas, the two pallidal segments are both the pallidum, and the
    thalamic nuclei are all the thalamus; the two amygdalar nuclei are one
    region too. Giving all of those one number multiplies a single measurement
    into projections that oppose each other inside a loop, which is why only
    the populations in `GUVENILIR` are bent (KARARLAR #124).
"""
from __future__ import annotations

import os
from typing import Dict, Optional, Tuple

CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aal_baglanti.csv")

# How far a single pair may be pushed, whatever the atlas says. A pair 20
# times the average would silence or blow up a pathway the literature put
# there on direct evidence, and the table's extremes are the places
# tractography is least to be trusted.
ALT, UST = 0.25, 4.0

# The populations the atlas is allowed to speak for: each one has an atlas
# region of its own that no other population shares, so a number read for a
# pair of them is a number about that pair and not about their neighbours.
# They are all cortical, which is also where fibre tracking is most to be
# trusted: a thin, long or crossing tract is systematically under-measured and
# a short dense one over-measured, and that bias is what pushed the
# putamen-pallidum pair to the top of the table and the amygdalar pairs to the
# bottom. `tests/test_atlas.py` checks this list against the mapping the table
# was built from, so a new mapping cannot quietly widen it.
GUVENILIR = frozenset({"PFC", "IL", "rIFG", "ACC", "AI", "M1", "S1", "A1", "STS"})

_TABLO: Optional[Dict[Tuple[str, str], float]] = None
_ORT: float = 0.0
_SAYAC = {"uygulandi": 0, "bos_hucre": 0, "atlasta_yok": 0, "paylasilan_bolge": 0}


def _oku() -> Dict[Tuple[str, str], float]:
    global _TABLO, _ORT
    if _TABLO is not None:
        return _TABLO
    t: Dict[Tuple[str, str], float] = {}
    if os.path.exists(CSV):
        with open(CSV, encoding="utf-8") as f:
            basliklar = f.readline().strip().split(",")[1:]
            for satir in f:
                if not satir.strip():
                    continue
                parcalar = satir.strip().split(",")
                for ad, deger in zip(basliklar, parcalar[1:]):
                    t[(parcalar[0], ad)] = float(deger)
    # The average is taken over the pairs the atlas is allowed to speak for,
    # not over the whole table: the pairs left out are the ones fibre tracking
    # over-measures, and including them would push every pair that is used
    # down to the floor.
    dolu = [v for (a, b), v in t.items()
            if v > 0 and a in GUVENILIR and b in GUVENILIR]
    _TABLO, _ORT = t, (sum(dolu) / len(dolu) if dolu else 0.0)
    return _TABLO


def var() -> bool:
    """Whether the table has been fetched into the repository."""
    return bool(_oku())


def taban(ad: str) -> str:
    """The population name without its channel number."""
    parts = ad.split("_")
    while parts and parts[-1].isdigit():
        parts.pop()
    return "_".join(parts)


def oran(pre: str, post: str) -> Optional[float]:
    """How far this pair sits from the average mapped pair, or None."""
    t = _oku()
    if not t or _ORT <= 0:
        return None
    a, b = taban(pre), taban(post)
    if a not in GUVENILIR or b not in GUVENILIR:
        _SAYAC["paylasilan_bolge"] += 1
        return None
    v = t.get((a, b))
    if v is None:
        _SAYAC["atlasta_yok"] += 1
        return None
    if v <= 0:
        _SAYAC["bos_hucre"] += 1
        return None
    return min(UST, max(ALT, v / _ORT))


def uygula(pre: str, post: str, kw: dict, kazanc: float) -> dict:
    """Return the connection keywords bent toward the atlas."""
    if kazanc <= 0:
        return kw
    o = oran(pre, post)
    if o is None:
        return kw
    kw = dict(kw)
    w = kw.get("w", 0.05)
    wmax = kw.get("w_max") or 3.0 * w
    m = (1.0 - kazanc) + kazanc * o
    kw["w"], kw["w_max"] = w * m, wmax * m
    _SAYAC["uygulandi"] += 1
    return kw


def rapor() -> Dict[str, int]:
    """How many connections the atlas spoke for, and where it stayed silent."""
    return dict(_SAYAC)


def sifirla() -> None:
    _SAYAC.update({"uygulandi": 0, "bos_hucre": 0, "atlasta_yok": 0,
                   "paylasilan_bolge": 0})
