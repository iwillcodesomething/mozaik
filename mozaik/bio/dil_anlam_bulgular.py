"""Language track D2 findings: word-object mapping from cross-situational
statistics, one set of settings for Turkish, English and invented words.

    python -m mozaik.bio.dil_anlam_bulgular [--quick] [--ayri-grup]
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from . import dil_anlam as A
from .bulgular import GECTI, KALDI, KISMEN
from .dil_bulgular import LANGS, table

# Yu & Smith (2007), adults, 18 pairs, each pair in 6 scenes, 4-choice test
YS_ADULT = {2: 0.89, 3: 0.76, 4: 0.53}


def _job(j):
    seed, lang, kw = j
    return A.cross_situational(seed, lang, **kw)


def run_all(quick=False, separate=False, workers=None, beyin=False):
    seeds = (0,) if quick else (0, 1, 2)
    if separate:
        from ..validation.holdout import TEST_OFFSET
        seeds = tuple(s + TEST_OFFSET for s in seeds)
    t0 = time.time()
    conds = [("infant", dict()), ("kontrol", dict(consistent=False))]
    conds += [(f"m{m}", dict(n_pairs=18, per_scene=m, reps=6, n_choices=4)) for m in (2, 3, 4)]
    jobs = [(s, lang, {**kw, "beyin": beyin}) for _, kw in conds for lang, _ in LANGS for s in seeds]
    workers = workers or int(os.environ.get("MOZAIK_ISCI", os.cpu_count() or 1))
    if workers > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(min(workers, len(jobs))) as pool:
            out = pool.map(_job, jobs, chunksize=1)
    else:
        out = [_job(j) for j in jobs]
    k = len(LANGS) * len(seeds)
    res = {c: out[i * k:(i + 1) * k] for i, (c, _) in enumerate(conds)}

    def per_lang(c, lang):
        return [r for r in res[c] if r["lang"] == lang]

    rows = []
    for i, (lang, name) in enumerate(LANGS):
        inf = per_lang("infant", lang)
        acc = [r["correct"] for r in inf]
        rows.append(dict(
            id=f"D2-0{i + 1}", ad=f"{name}: sahneler arası istatistikle kelime–nesne eşleme (Smith ve Yu 2008)",
            sonuc=(f"hedef nesne seçimi %{100 * np.mean(acc):.0f} (şans %50; denekler: "
                   f"{', '.join(f'%{100 * a:.0f}' for a in acc)})"),
            olcut="12–14 aylık bebekler gibi: 6 kelime, ikişerli 30 sahne; hedef şanstan yüksek, her denekte",
            durum=GECTI if min(acc) > 0.5 else (KISMEN if np.mean(acc) > 0.5 else KALDI)))

    ctrl = [r["correct"] for r in res["kontrol"]]
    inf_all = [r["correct"] for r in res["infant"]]
    gap = np.mean(inf_all) - np.mean(ctrl)
    rows.append(dict(
        id="D2-04", ad="Kontrol: kelime ile nesne tutarlı eşleşmezse öğrenilecek bir şey yok",
        sonuc=f"tutarsız eşlemede %{100 * np.mean(ctrl):.0f}, tutarlıda %{100 * np.mean(inf_all):.0f} (üç dil)",
        olcut="tutarsız eşlemede şans düzeyi (%35–65) ve tutarlıdan en az 20 puan düşük",
        durum=GECTI if 0.35 <= np.mean(ctrl) <= 0.65 and gap >= 0.2 else (KISMEN if gap > 0 else KALDI)))

    m = {c: np.mean([r["correct"] for r in res[f"m{c}"]]) for c in (2, 3, 4)}
    by_lang = {lang: [np.mean([r["correct"] for r in per_lang(f"m{c}", lang)]) for c in (2, 3, 4)]
               for lang, _ in LANGS}
    order = all(a >= b >= c for a, b, c in by_lang.values())
    above = all(min(v) > 0.25 for v in by_lang.values())
    rows.append(dict(
        id="D2-05", ad="Belirsizlik arttıkça eşleme zorlaşır ama şanstan yüksek kalır (Yu ve Smith 2007)",
        sonuc=(f"18 kelime, sahnede 2/3/4 nesne: %{100 * m[2]:.0f} / %{100 * m[3]:.0f} / %{100 * m[4]:.0f} "
               f"(yetişkin insanlar %89 / %76 / %53; şans %25)"),
        olcut="her dilde 2 ≥ 3 ≥ 4 ve hepsi şanstan (%25) yüksek",
        durum=GECTI if order and above else (KISMEN if above or m[2] > m[4] else KALDI)))
    return rows, res, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/dil2")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--ayri-grup", action="store_true")
    ap.add_argument("--beyin", action="store_true", help="bütün beyinde ölç (nesne katmanı dil ağına bağlı)")
    a = ap.parse_args()
    rows, res, secs = run_all(a.quick, a.ayri_grup, beyin=a.beyin)
    os.makedirs(a.out, exist_ok=True)
    md = table(rows)
    n = sum(r["durum"] == GECTI for r in rows)
    grp = "ayrı grup (ayarda kullanılmamış tohumlar)" if a.ayri_grup else "ayar grubu"
    yer = "bütün beyinde" if a.beyin else "dil ağı ve nesne katmanı tek başına"
    head = f"Dil hattı D2 (kelime–nesne), {yer}, {grp}: {n}/{len(rows)} bulgu geçti ({secs:.0f} s)\n\n"
    open(os.path.join(a.out, "dil2.md"), "w").write(head + md + "\n")
    json.dump(dict(rows=rows, runs=res), open(os.path.join(a.out, "dil2.json"), "w"), ensure_ascii=False, indent=1)
    print(head + md)
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        open(summ, "a").write("## " + head + md + "\n")


if __name__ == "__main__":
    main()
