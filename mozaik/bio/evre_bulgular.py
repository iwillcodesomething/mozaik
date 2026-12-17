"""Life-stage (H3) and sex (H4) findings: the same subjects measured in two
settings (adolescent and adult; low- and high-oestradiol phase; woman and
man), paired by seed (same wiring streams; only the setting's changes differ).

Each finding is a paired difference A - B, one value per subject,
with a 95 % interval. The rules below were written before any stage was run
(KARARLAR #84): the mean must point the right way (GEÇTİ needs the whole
interval on the right side; mean right but interval across zero = KISMEN).

    python -m mozaik.bio.evre_bulgular --denek 12 [--ayri-grup] [--parca i/n | --birlestir f...]
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import time

import numpy as np

from . import bulgular as B
from . import ortam

GECTI, KISMEN, KALDI = B.GECTI, B.KISMEN, B.KALDI

BULGULAR = [
    dict(id="Y1-01", ad="Ergende durma daha yavaş (SSRT ergen > yetişkin)",
         kaynak="Williams et al. 1999 (SSRT çocukluktan genç yetişkinliğe kısalır); Luna et al. 2004",
         gorev="stop", a=("ergen", None), b=("yetiskin", None), olcu="SSRT farkı ergen − yetişkin (ms)"),
    dict(id="Y1-02", ad="Ergende korku sönmesi daha zayıf (sönmeden sonra kalan korku ergende fazla)",
         kaynak="Pattwell et al. 2012 (insan ve fare ergenlerde sönme azalmış)",
         gorev="fear", a=("ergen", None), b=("yetiskin", None), olcu="kalan pay farkı ergen − yetişkin"),
    dict(id="Y1-03", ad="Ergende ödül öğrenmesi daha güçlü (eğitim sonrası ipucuna dopamin yanıtı ergende büyük)",
         kaynak="Cohen et al. 2010 (ergende striatal ödül tahmin hatası sinyali büyük); Galván et al. 2006",
         gorev="pavlov", a=("ergen", None), b=("yetiskin", None), olcu="son 10 ipucu DA farkı ergen − yetişkin (Hz)"),
    # H4 (KARARLAR #85): adults; the oestradiol setting acts on physiology only
    dict(id="K1-01", ad="Düşük östradiol evresinde sönmenin hatırlanması daha zayıf (kadın: düşük E2 > yüksek E2 kalan korku)",
         kaynak="Milad et al. 2010; Zeidan et al. 2011",
         gorev="fear", a=("yetiskin", "kadin_dusuk_e2"), b=("yetiskin", "kadin_yuksek_e2"),
         olcu="kalan pay farkı düşük E2 − yüksek E2"),
    dict(id="K1-02", ad="Düşük östradiol evresindeki kadında sönme, erkekten daha zayıf",
         kaynak="Milad et al. 2010",
         gorev="fear", a=("yetiskin", "kadin_dusuk_e2"), b=("yetiskin", "erkek"),
         olcu="kalan pay farkı kadın (düşük E2) − erkek"),
]

ETIKET = {None: "", "erkek": "erkek", "kadin_yuksek_e2": "kadın yüksek E2", "kadin_dusuk_e2": "kadın düşük E2"}


def _key(g, cond):
    return f"{g}:{cond[0]}:{cond[1]}"


def plan(n_subj=12, separate=False, quick=False):
    off = 0
    if separate:
        from ..validation.holdout import TEST_OFFSET
        off = TEST_OFFSET
    seeds = range(n_subj)
    kw = dict(stop=dict(n_go=10 if quick else 20, n_per=2 if quick else 4),
              fear=dict(n_train=4 if quick else 12, n_ext=10 if quick else 30),
              pavlov=dict(n_trials=40 if quick else 100, n_ext=10 if quick else 30))
    fns = dict(stop=B.stop_subject, fear=B.fear_subject, pavlov=B.pavlov_subject)
    groups, seen = [], set()
    for f in BULGULAR:
        g = f["gorev"]
        for cond in (f["a"], f["b"]):
            k = _key(g, cond)
            if k in seen:
                continue
            seen.add(k)
            groups.append((k, fns[g], [(s + off, dict(kw[g], evre=cond[0], cinsiyet=cond[1])) for s in seeds]))
    return groups


def _value(task, r):
    if task == "stop":
        return r["ss"]
    if task == "fear":
        a, b, e = r["pre_p"], r["post_p"], r["ext_p"]
        return (e - a) / (b - a) if b - a > 0 else np.nan
    return r["late_cue"]


def aggregate(groups, results):
    by, i = {}, 0
    for name, _, lst in groups:
        by[name] = [results[k] for k in range(i, i + len(lst))]
        i += len(lst)
    rows = []
    for f in BULGULAR:
        g = f["gorev"]
        te = [_value(g, r) for r in by[_key(g, f["a"])]]
        ad = [_value(g, r) for r in by[_key(g, f["b"])]]
        from .cinsiyet import grup
        ga = grup(f["a"][1]) if f["a"][1] else None
        gb = grup(f["b"][1]) if f["b"][1] else None
        eslesik = ga == gb   # same person in both settings (stage, or a woman's two phases)
        fa_, fb_ = np.array([x for x in te if np.isfinite(x)]), np.array([x for x in ad if np.isfinite(x)])
        if eslesik:
            d = [x - y for x, y in zip(te, ad) if np.isfinite(x) and np.isfinite(y)]
            m, lo, hi = B.ci95(d)
        else:
            # different people (a woman and a man): unpaired difference of means
            d = list(fa_ - fa_.mean() + (fa_.mean() - fb_.mean()))
            m = float(fa_.mean() - fb_.mean())
            se = float(np.sqrt(fa_.var(ddof=1) / len(fa_) + fb_.var(ddof=1) / len(fb_)))
            lo, hi = m - 2.07 * se, m + 2.07 * se
        sd = float(np.sqrt(0.5 * (fa_.var(ddof=1) + fb_.var(ddof=1)))) if len(fa_) > 1 and len(fb_) > 1 else np.nan
        etki = m / sd if sd and sd > 0 else np.nan   # standardised effect size (Cohen's d)
        durum = KALDI if not (m > 0) else (GECTI if lo > 0 else KISMEN)
        # overlap: share of A's subjects that fall inside B's range (H4: the
        # distributions overlap far more than they differ)
        fa, fb = [x for x in te if np.isfinite(x)], [x for x in ad if np.isfinite(x)]
        ort = float(np.mean([(min(fb) <= x <= max(fb)) for x in fa])) if fa and fb else np.nan
        rows.append(dict(f, durum=durum, etki=float(etki), eslesik=eslesik, ergen=float(np.nanmean(te)), yetiskin=float(np.nanmean(ad)), ortusme=ort,
                         a_ad=f"{f['a'][0]} {ETIKET[f['a'][1]]}".strip(), b_ad=f"{f['b'][0]} {ETIKET[f['b'][1]]}".strip(),
                         olcum=dict(ad=f["olcu"], denekler=[float(x) for x in d], ort=m, alt=lo, ust=hi)))
    return rows


def table(rows):
    from ..validation.holdout import bio_tuned_ids
    tuned = bio_tuned_ids()
    out = ["| Kod | Bulgu (kaynak) | A | B | Fark A − B [%95 aralık] | Etki (d) | Örtüşme | Ayarlı değer | Durum |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        o = r["olcum"]
        out.append(f"| {r['id']} | {r['ad']} ({r['kaynak']}) | {r['a_ad']}: {B._fmt(r['ergen'])} | {r['b_ad']}: {B._fmt(r['yetiskin'])} | "
                   f"{B._fmt(o['ort'])} [{B._fmt(o['alt'])}, {B._fmt(o['ust'])}]{'' if r.get('eslesik', True) else ' (eşsiz)'} | {B._fmt(r.get('etki', float('nan')))} | %{round(100 * r['ortusme']) if np.isfinite(r['ortusme']) else '–'} | {'evet' if r['id'] in tuned else 'hayır'} | {r['durum']} |")
    n = sum(r["durum"] == GECTI for r in rows)
    out.append("")
    out.append(f"**{n}/{len(rows)} geçti.** Kural (ölçümden önce yazıldı): fark ortalaması doğru yönde ve %95 aralığın tamamı "
               "sıfırın doğru tarafında = geçti; ortalama doğru yönde ama aralık sıfırı içeriyor = kısmen. "
               "Örtüşme: A'daki deneklerin yüzde kaçının değeri B'deki deneklerin aralığında. "
               "Evre karşılaştırmalarında ve bir kadının iki döngü evresinde aynı kişiler eşli ölçülür; kadın ve erkek "
               "farklı kişilerdir (eşsiz fark). Etki (d): fark / birleşik standart sapma; yayımlanmış etki büyüklükleriyle "
               "karşılaştırmak için (KARARLAR #87).")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/evre")
    ap.add_argument("--denek", type=int, default=12)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--ayri-grup", action="store_true")
    ap.add_argument("--olcek", type=float, default=None)
    ap.add_argument("--parca", default="")
    ap.add_argument("--birlestir", nargs="*", default=None)
    a = ap.parse_args()
    if a.olcek is not None:
        B.OLCEK = a.olcek
    groups = plan(a.denek, a.ayri_grup, a.quick)
    os.makedirs(a.out, exist_ok=True)
    if a.parca:
        i, n = map(int, a.parca.split("/"))
        t0 = time.time()
        res = B.execute(groups, shard=(i, n))
        with open(os.path.join(a.out, f"parca-{i}-{n}.pkl"), "wb") as fh:
            pickle.dump(dict(res=res, secs=time.time() - t0, ortam=ortam.kayit()), fh)
        return
    if a.birlestir is not None:
        res, env = {}, []
        for f in a.birlestir:
            with open(f, "rb") as fh:
                d = pickle.load(fh)
            res.update(d["res"])
            env.append(d.get("ortam"))
        not_ = ortam.birlestir(env)
    else:
        res = B.execute(groups)
        not_ = ortam.birlestir([ortam.kayit()])
    rows = aggregate(groups, res)
    tag = "ayri" if a.ayri_grup else "ayar"
    md = f"## Yaşam evreleri ve cinsiyet ({'ayrı' if a.ayri_grup else 'ayar'} grubu, {a.denek} denek)\n\n" + table(rows) + f"\n\n{not_}"
    open(os.path.join(a.out, f"evre-{tag}.md"), "w").write(md + "\n")
    json.dump(rows, open(os.path.join(a.out, f"evre-{tag}.json"), "w"), ensure_ascii=False, indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        open(summ, "a").write(md + "\n")
    print(md)


if __name__ == "__main__":
    main()
