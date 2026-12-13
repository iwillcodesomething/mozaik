"""Female and male brains (H4).

Only average differences that have been replicated are used, and only as
changes to physiology, never to behaviour. Female and male brains overlap far
more than they differ: for almost every measure the distributions of women and
men lie largely on top of each other, and most brains are a mosaic of features
more common in one sex or the other (Joel et al. 2015; Eliot et al. 2021).
Each setting below is one typical brain, not a statement about any person.

What is used
- Maturation timing: grey-matter volume peaks 1-2 years earlier in girls than
  in boys (Lenroot et al. 2007; Giedd et al. 2015). For the adolescent stage
  the female brain is therefore set a little further along the way to the
  adult values: a quarter of the remaining adolescent-adult gap is closed.
- Oestradiol and extinction: women tested in the low-oestradiol (early
  follicular) phase recall fear extinction worse than women in the
  high-oestradiol phase and than men, and oestradiol raises ventromedial
  prefrontal activity during extinction (Milad et al. 2010; Zeidan et al. 2011;
  Graham & Milad 2013). Men's brains make oestradiol from testosterone. Set:
  infralimbic output 15 % weaker in the low-oestradiol phase.
- Oestradiol and dopamine: striatal dopamine release rises with oestradiol
  (Becker 1999; Yoest et al. 2018), and the reward system responds more in the
  follicular phase (Dreher et al. 2007). Set: dopamine learning signal 10 %
  stronger in the high-oestradiol phase.

What is not used, and why
- Brain size: men's brains are on average about 10 % larger (Ruigrok et al.
  2014; Ritchie et al. 2018). Once size is accounted for, regional differences
  are very small (Eliot et al. 2021), and this model's size is a choice of
  resolution, not of anatomy, so the female and male networks have the same
  number of neurons.
- Testosterone and risk or aggression, "systemising" or "empathising" brains:
  the evidence is mixed or not replicated, so nothing is coded.

The sizes (15 %, 10 %, a quarter of the gap) were chosen before running and
are not tuned (KARARLAR #85).

People, not two brains (KARARLAR #87)
A measured subject is not "the female brain" but one person drawn from a
distribution: each of the three factors varies from person to person
(``BIREY_SD``, 15 % on a log scale; maturation timing by a quarter of the gap),
and the sexes differ only in the group mean. The person-to-person spread is
larger than the group difference, so the two distributions overlap heavily,
as they do in the measured data. The live page shows the typical (mean)
person of each group.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from .evreler import EVRELER, Evre, evre_al


@dataclass(frozen=True)
class Cinsiyet:
    ad: str
    il: float = 1.0          # infralimbic output
    da: float = 1.0          # dopamine learning signal (striatum)
    olgunlasma: float = 0.0  # share of the adolescent-adult gap already closed


CINSIYETLER = {
    "erkek": Cinsiyet("Erkek"),
    "kadin_yuksek_e2": Cinsiyet("Kadın, yüksek östradiol (geç foliküler)", il=1.0, da=1.10, olgunlasma=0.25),
    "kadin_dusuk_e2": Cinsiyet("Kadın, düşük östradiol (erken foliküler)", il=0.85, da=1.0, olgunlasma=0.25),
}


BIREY_SD = 0.15        # person-to-person spread of il and da (log scale)
OLGUNLASMA_SD = 0.25   # person-to-person spread of maturation timing


def grup(cinsiyet: str) -> str:
    return "kadin" if cinsiyet.startswith("kadin") else "erkek"


def birey(cinsiyet: str, seed: int) -> Cinsiyet:
    """One person of this group: the group's mean factors times a personal
    draw. The draw depends on the person (seed) and the group, not on the
    hormonal phase, so the same woman measured in two phases is the same
    person; a man and a woman with the same seed are different people."""
    c = CINSIYETLER[cinsiyet]
    z = np.random.default_rng([int(seed) % (2 ** 32), 0x5EC5, 1 if grup(cinsiyet) == "kadin" else 2]).standard_normal(3)
    ln = lambda m, x: m * float(np.exp(BIREY_SD * x - 0.5 * BIREY_SD ** 2))
    olg = c.olgunlasma + OLGUNLASMA_SD * float(z[2]) if grup(cinsiyet) == "kadin" else OLGUNLASMA_SD * float(z[2])
    return replace(c, il=ln(c.il, z[0]), da=ln(c.da, z[1]), olgunlasma=float(np.clip(olg, -0.5, 1.0)))


def evre_icin(evre: str, cinsiyet, ) -> Evre:
    """The stage settings shifted by this sex's (or person's) maturation timing."""
    e = evre_al(evre)
    c = CINSIYETLER[cinsiyet] if isinstance(cinsiyet, str) else cinsiyet
    # maturation timing matters only where the schedule is still moving
    if not (10.0 <= (float(evre[4:]) if evre.startswith("yas:") else {"ergen": 15.0}.get(evre, 0.0)) < 25.0) \
            or c.olgunlasma == 0.0:
        return e
    f = 1.0 - c.olgunlasma
    mix = lambda x: 1.0 + (x - 1.0) * f
    return replace(e, kontrol=mix(e.kontrol), gecikme=mix(e.gecikme), yogunluk=mix(e.yogunluk),
                   da_ogrenme=mix(e.da_ogrenme))


def uygula(c: Cinsiyet, pre: str, post: str, kw: dict) -> dict:
    if c.il == 1.0 and c.da == 1.0:
        return kw
    kw = dict(kw)
    if pre == "IL" and c.il != 1.0:
        w = kw.get("w", 0.05)
        kw["w_max"] = (kw.get("w_max") or 3.0 * w) * c.il
        kw["w"] = w * c.il
    if c.da != 1.0 and kw.get("plastic") in ("d1", "d2") and kw.get("modulator", "da") == "da" \
            and post.startswith(("STR", "VS")):
        kw["lr"] = kw.get("lr", 0.0) * c.da
    return kw
