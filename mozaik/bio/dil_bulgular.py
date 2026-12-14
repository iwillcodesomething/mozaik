"""Language track D1 findings: known infant results reproduced by the spiking
auditory network in mozaik/bio/dil.py, with one set of settings for every
language.

    python -m mozaik.bio.dil_bulgular [--quick] [--ayri-grup]
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from . import dil
from .bulgular import GECTI, KALDI, KISMEN

LANGS = (("tr", "Türkçe"), ("en", "İngilizce"), ("yapay", "yapay dil"))


def _job(j):
    kind, args, kw = j
    return dil.saffran(*args, **kw) if kind == "saffran" else dil.segmentation(*args, **kw)


def run_all(quick=False, separate=False, beyin=False, workers=None):
    """``beyin=True`` runs every experiment on the whole brain with the
    language network wired in (roadmap step 7), not on the language network
    alone."""
    seeds = (0,) if quick else (0, 1, 2)
    if separate:
        from ..validation.holdout import TEST_OFFSET
        seeds = tuple(s + TEST_OFFSET for s in seeds)
    t0 = time.time()
    rows = []
    passes = 1 if quick else 3
    jobs = [("saffran", (s,), dict(beyin=beyin)) for s in seeds]
    jobs += [("seg", (lang, s), dict(passes=passes, beyin=beyin)) for lang, _ in LANGS for s in seeds]
    workers = workers or int(os.environ.get("MOZAIK_ISCI", os.cpu_count() or 1))
    if workers > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(min(workers, len(jobs))) as pool:
            out = pool.map(_job, jobs, chunksize=1)
    else:
        out = [_job(j) for j in jobs]
    sf, seg = out[:len(seeds)], out[len(seeds):]


    diffs = [np.mean(r["words"]) - np.mean(r["parts"]) for r in sf]
    w, p = np.mean([np.mean(r["words"]) for r in sf]), np.mean([np.mean(r["parts"]) for r in sf])
    rows.append(dict(
        id="D1-01", ad="Kesintisiz hece akışından sözcük bulma (Saffran, Aslin ve Newport 1996)",
        sonuc=f"sözcük {w:.2f}, sözcük-parçası {p:.2f} mV (fark/denek: {', '.join(f'{d:+.2f}' for d in diffs)})",
        olcut="8 aylık bebekler gibi: sözcüklerde beklenti sözcük-parçalarından yüksek, her denekte",
        durum=GECTI if min(diffs) > 0 else (KISMEN if np.mean(diffs) > 0 else KALDI)))

    dips = []
    for k, (lang, name) in enumerate(LANGS):
        res = seg[k * len(seeds):(k + 1) * len(seeds)]
        f1 = [r["F1"] for r in res]
        fr = [r["F1_rand"] for r in res]
        gain = np.mean(f1) - np.mean(fr)
        dips += [r["at_b"] < r["inside"] for r in res]
        rows.append(dict(
            id=f"D1-0{k + 2}", ad=f"{name}: duyulmamış cümlelerde sözcük sınırı (Pelucchi, Hay ve Saffran 2009)",
            sonuc=(f"F1 {np.mean(f1):.2f} (kesinlik {np.mean([r['P'] for r in res]):.2f}, "
                   f"duyarlılık {np.mean([r['R'] for r in res]):.2f}); rastgele {np.mean(fr):.2f}"),
            olcut="aynı ayarlarla, rastgele sınırdan en az 0,05 yüksek ve her denekte rastgeleden yüksek",
            durum=GECTI if gain >= 0.05 and all(a > b for a, b in zip(f1, fr)) else (KISMEN if gain > 0 else KALDI)))

    rows.append(dict(
        id="D1-05", ad="Sözcük sınırında bir sonraki sesin beklentisi düşer (geçiş olasılığı, Aslin ve ark. 1998)",
        sonuc=f"{sum(dips)}/{len(dips)} dil×denek ölçümünde sınırda beklenti sözcük içinden düşük",
        olcut="üç dilde, her denekte",
        durum=GECTI if all(dips) else (KISMEN if sum(dips) > len(dips) / 2 else KALDI)))
    return rows, time.time() - t0


def table(rows):
    from ..validation.holdout import bio_tuned_ids
    tuned = bio_tuned_ids()
    lines = ["| Kimlik | Bulgu | Sonuç | Ölçüt | Ayarlı değer | Durum |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['id']} | {r['ad']} | {r['sonuc']} | {r['olcut']} | {'evet' if r['id'] in tuned else 'hayır'} | {r['durum']} |"
              for r in rows]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/dil")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--ayri-grup", action="store_true")
    ap.add_argument("--beyin", action="store_true", help="bütün beyinde ölç (dil ağı bağlı)")
    a = ap.parse_args()
    rows, secs = run_all(a.quick, a.ayri_grup, a.beyin)
    os.makedirs(a.out, exist_ok=True)
    md = table(rows)
    n = sum(r["durum"] == GECTI for r in rows)
    grp = "ayrı grup (ayarda kullanılmamış tohumlar)" if a.ayri_grup else "ayar grubu"
    yer = "bütün beyinde (dil ağı ana beyne bağlı)" if a.beyin else "dil ağı tek başına"
    head = f"Dil hattı D1, {yer}, {grp}: {n}/{len(rows)} bulgu geçti ({secs:.0f} s)\n\n"
    open(os.path.join(a.out, "dil.md"), "w").write(head + md + "\n")
    json.dump(rows, open(os.path.join(a.out, "dil.json"), "w"), ensure_ascii=False, indent=1)
    print(head + md)
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        open(summ, "a").write("## " + head + md + "\n")


if __name__ == "__main__":
    main()
