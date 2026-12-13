"""Builds the offline trial page: one self-contained HTML file.

The brain cannot run in a phone browser, so every experiment on the page
is run here in advance, once per manipulation (lesion, drug, stress), and
the results are embedded in the page as data. The page only draws them.

    python -m mozaik.demo --out out/deneme
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import pathlib
import subprocess
import time

import numpy as np

from ..circuits import build_latest
from ..tasks import choice as ch
from ..tasks import fear as fe
from ..tasks import flanker as fl
from ..tasks import gamble as gm
from ..tasks import horizon as hz
from ..tasks import memory as mm

LES = dict(lesion=True)


def _r(x, n=3):
    return [round(float(v), n) for v in np.asarray(x, dtype=float).ravel()]


# ----------------------------------------------------------------------
# Experiments: each returns a chart description
#   {"kind": "line"|"bar", "x": [...], "xlabel", "ylabel",
#    "variants": {name: {"y": [...], "note": str}}}
# ----------------------------------------------------------------------
def exp_fear(n=6):
    variants = {
        "Normal": {},
        "Amigdala hasarı": dict(amygdala=LES),
        "Hipokampus hasarı": dict(hippocampus=LES),
        "vmPFC (IL) hasarı": dict(vmpfc=LES),
    }
    out = {}
    for name, kw in variants.items():
        ys = []
        for s in range(n):
            b = build_latest(seed=s, **kw)
            acq = fe.block(b, 8, 0, 1.0, first_gap=fe.DAY)
            ext = fe.block(b, 12, 0, 0.0, first_gap=fe.DAY)
            test = fe.block(b, 1, 0, 0.0, first_gap=fe.DAY)
            ys.append(np.concatenate([acq, ext, test]))
        out[name] = {"y": _r(fe.freezing(np.mean(ys, 0)), 1)}
    x = [f"Ö{i + 1}" for i in range(8)] + [f"S{i + 1}" for i in range(12)] + ["Ertesi gün"]
    return {"kind": "line", "x": x, "xlabel": "deneme (Ö: ses + şok, S: yalnız ses)",
            "ylabel": "donma (%)", "variants": out}


def exp_renewal(n=6):
    groups = {"Normal": {}, "Hipokampus hasarı": dict(hippocampus=LES)}
    out = {}
    for name, kw in groups.items():
        vals = []
        for test_ctx in (0, 1):
            v = []
            for s in range(n):
                b = build_latest(seed=s, **kw)
                fe.block(b, 8, 0, 1.0, first_gap=fe.DAY)
                fe.block(b, 12, 1, 0.0, first_gap=fe.DAY)
                v.append(fe.trial(b, test_ctx, 0.0, elapsed=fe.DAY)["tone"])
            vals.append(fe.freezing(np.mean(v)))
        out[name] = {"y": _r(vals, 1)}
    return {"kind": "bar", "x": ["öğrenilen odada (A)", "sönme odasında (B)"],
            "xlabel": "ertesi gün sesin çalındığı yer", "ylabel": "donma (%)",
            "variants": out}


def exp_gamble(n=6):
    variants = {"Normal": {}, "Amigdala hasarı": dict(amygdala=LES),
                "Propranolol": dict(amygdala=dict(beta_block=1.0)),
                "Yüksek noradrenalin (stres)": dict(tonic_noradrenaline=0.5)}
    bins = np.array([0.5, 1, 1.5, 2, 2.5, 3, 4, 8.1])
    out = {}
    for name, kw in variants.items():
        rows, lam = [], []
        for s in range(n):
            b = build_latest(seed=s, **kw)
            r = gm.session(b, np.random.default_rng(s), reps=2)
            rows.append(r)
            lam.append(gm.fit_lambda(r)[0])
        rows = np.vstack(rows)
        idx = np.digitize(rows[:, 0] / rows[:, 1], bins)
        y = [100 * rows[idx == i, 3].mean() for i in range(1, len(bins))]
        out[name] = {"y": _r(y, 1), "note": f"kayıptan kaçınma λ ≈ {np.median(lam):.2f}"}
    x = [f"{a:g}-{b:g}" for a, b in zip(bins[:-1], bins[1:])]
    return {"kind": "line", "x": x, "xlabel": "kazanç / kayıp oranı",
            "ylabel": "%50'lik kumarı kabul etme olasılığı (%)", "variants": out}


def exp_bandit(n=8):
    variants = {"Normal": {}, "Yüksek dopamin": dict(tonic_dopamine=0.5),
                "Düşük dopamin": dict(tonic_dopamine=-0.5),
                "Stres": dict(tonic_noradrenaline=0.5)}
    out = {}
    for name, kw in variants.items():
        cs = []
        for s in range(n):
            b = build_latest(seed=s, **kw)
            c, _ = ch.bandit(b, np.random.default_rng(100 + s), n_trials=160, reversal_at=80)
            cs.append(c == 0)
        y = np.convolve(np.mean(cs, 0), np.ones(8) / 8, mode="valid")
        out[name] = {"y": _r(100 * y[::2], 1)}
    x = [str(i + 8) for i in range(0, 153, 2)]
    return {"kind": "line", "x": x, "xlabel": "deneme (80. denemede ödüllü makine değişir)",
            "ylabel": "ilk iyi makineyi seçme (%)", "variants": out}


def exp_memory(n=4):
    delays = (0.5, 24.0, 72.0, 168.0)
    variants = {"Normal": {}, "Propranolol": dict(amygdala=dict(beta_block=1.0)),
                "Amigdala hasarı": dict(amygdala=LES),
                "Hipokampus hasarı": dict(hippocampus=LES)}
    out = {}
    for name, kw in variants.items():
        emo_y, neu_y = [], []
        for d in delays:
            e, u = [], []
            for s in range(n):
                b = build_latest(seed=s, **kw)
                rng = np.random.default_rng(s + 77)
                life = mm.Life(b, rng)
                life.advance(48)
                life.advance_to(10.0)
                P = mm.make_pairs(rng, 20, life.size, life.k)
                emo = np.zeros(20)
                emo[::2] = 1.0
                b.step({"pattern": P, "encode": life.strengths(20), "emotional": emo,
                        "elapsed": 120.0})
                b.step({"elapsed": 60.0})
                life.clock += 3 / 60
                life.advance(d)
                half = P.shape[1] // 2
                cue = P.copy()
                cue[:, half:] = 0
                r = b.step({"recall_cue": cue})["neocortex"]["recalled"]
                ok = (r[:, half:] * P[:, half:]).sum(1) / life.k >= 0.8
                e.append(ok[emo == 1].mean())
                u.append(ok[emo == 0].mean())
            emo_y.append(100 * np.mean(e))
            neu_y.append(100 * np.mean(u))
        out[f"{name}: duygusal"] = {"y": _r(emo_y, 1)}
        out[f"{name}: nötr"] = {"y": _r(neu_y, 1)}
    return {"kind": "line", "x": ["30 dk", "1 gün", "3 gün", "1 hafta"],
            "xlabel": "öğrendikten sonra geçen süre", "ylabel": "hatırlanan kelime çifti (%)",
            "variants": out}


def exp_cortisol():
    variants = {"Normal": {}, "Hipokampus hasarı": dict(hippocampus=LES),
                "Amigdala hasarı": dict(amygdala=LES)}
    out = {}
    for name, kw in variants.items():
        b = build_latest(seed=0, hypothalamus=dict(start_hour=13.0), **kw)
        for _ in range(60):
            b.step({"elapsed": 60.0})
        tr = []
        for m in range(150):
            o = b.step({"elapsed": 60.0, "stress": 1.0 if m < 20 else 0.0})
            tr.append(o["hypothalamus"]["cortisol"])
        out[name] = {"y": _r(tr[::5], 3)}
    return {"kind": "line", "x": [str(m) for m in range(1, 151, 5)],
            "xlabel": "stres başlangıcından sonra dakika (ilk 20 dk stres)",
            "ylabel": "kortizol (göreli)", "variants": out}


def exp_flanker(n=4):
    variants = {"Normal": {}, "ACC hasarı": dict(acc=LES)}
    out = {}
    for name, kw in variants.items():
        rt_c, rt_i, e_c, e_i = [], [], [], []
        for s in range(n):
            b = build_latest(seed=s, dt=fl.DT, **kw)
            rows = fl.session(b, np.random.default_rng(s), 120)
            for r in rows:
                (rt_c if r["congruent"] else rt_i).append(r["rt"] if r["correct"] and r["rt"] else np.nan)
                (e_c if r["congruent"] else e_i).append(0.0 if r["correct"] else 1.0)
        out[name] = {"y": _r([1000 * np.nanmean(rt_c), 1000 * np.nanmean(rt_i)], 0),
                     "note": f"hata: uyumlu %{100 * np.mean(e_c):.1f}, uyumsuz %{100 * np.mean(e_i):.1f}"}
    return {"kind": "bar", "x": ["uyumlu (>>>>>)", "uyumsuz (>><>>)"],
            "xlabel": "ortadaki okun yönünü söyle", "ylabel": "tepki süresi (ms)",
            "variants": out}


def exp_horizon(n=6):
    variants = {"Normal": {}, "ACC hasarı": dict(acc=LES)}
    out = {}
    for name, kw in variants.items():
        R = np.vstack([hz.session(build_latest(seed=s, **kw), np.random.default_rng(s), 20)
                       for s in range(n)])
        for h in (1, 6):
            m = R[:, 0] == h
            out[f"{name}, {h} seçim kaldı"] = {
                "y": _r([100 * R[m & (R[:, 1] == d), 2].mean() for d in hz.DIFFS], 1)}
    return {"kind": "line", "x": [f"{d:+g}" for d in hz.DIFFS],
            "xlabel": "az bilinen makinenin ortalaması − iyi bilinenin (puan)",
            "ylabel": "az bilineni deneme (%)", "variants": out}


EXPERIMENTS = [
    ("korku", "Korku öğrenme ve sönme", exp_fear,
     "Bir ses 8 kez hafif bir şokla birlikte çalınıyor, sonra 12 kez şoksuz çalınıyor; "
     "ertesi gün ses bir kez daha çalınıyor. Donma, korkunun ölçüsü. Amigdala hasarında "
     "korku hiç öğrenilmez. vmPFC (IL) hasarında korku oturum içinde söner ama ertesi gün "
     "geri gelir: sönmenin kalıcı izi orada."),
    ("yenilenme", "Korkunun başka odada geri gelmesi", exp_renewal,
     "Korku A odasında öğreniliyor, B odasında söndürülüyor. Ertesi gün ses A'da çalınınca "
     "korku geri gelir, B'de gelmez. Hipokampus odaları ayırt eder; hasarında fark kaybolur."),
    ("kumar", "Kayıptan kaçınma", exp_gamble,
     "Her turda yazı-tura: kazanırsan G, kaybedersen K. İnsanlar kazanç kaybın yaklaşık iki "
     "katı olmadan oynamaz (λ ≈ 2). Amigdala hasarında ve beta-blokerle (propranolol) bu "
     "ağırlık kaybolur."),
    ("secim", "Ödülle öğrenme ve fikir değiştirme", exp_bandit,
     "İki slot makinesi: biri %70, öbürü %30 ödül veriyor; 80. denemede yer değiştiriyorlar. "
     "Dopamin hatası öğrenmeyi sürüyor; noradrenalin (stres) keşfi artırıyor."),
    ("bellek", "Duygusal ve nötr anılar", exp_memory,
     "20 kelime çifti öğreniliyor; yarısı duygusal. Uykuda hipokampus anıları yeniden oynatıp "
     "neokortekse aktarıyor. Amigdala, duygusal olanları öne alıyor; propranolol (beta-bloker) "
     "ve amigdala hasarı bunu kaldırıyor. Hipokampus hasarında yeni anı kurulamıyor."),
    ("kortizol", "Stres hormonu (kortizol)", exp_cortisol,
     "Öğleden sonra 20 dakikalık bir stres. Kortizol 20-40 dakika sonra tepe yapıp yavaşça "
     "iner. Hipokampus freni kalkınca daha yüksek kalır; amigdala olmadan stres hipotalamusa "
     "ulaşmaz (modelde fiziksel stres yolu henüz yok)."),
    ("flanker", "Dikkat ve çatışma (flanker)", exp_flanker,
     "Ortadaki okun yönünü söyle; yandaki oklar aynı ya da ters yönde. Ters olanlar "
     "yavaşlatır ve hata yaptırır. ACC çatışmayı ölçüp dikkati ayarlıyor."),
    ("ufuk", "Merak: az bilineni deneme", exp_horizon,
     "Bir makineyi 1 kez, öbürünü 3 kez gördün. Önünde 6 seçim varsa az bilineni denemeye "
     "değer; 1 seçim kaldıysa değmez. ACC bu bilgi primini ekliyor."),
]


def build(out_dir: pathlib.Path, only=None) -> pathlib.Path:
    data = []
    for key, title, fn, text in EXPERIMENTS:
        if only and key not in only:
            continue
        t0 = time.time()
        chart = fn()
        data.append({"key": key, "title": title, "text": text, "chart": chart})
        print(f"{key}: {time.time() - t0:.0f} s", flush=True)
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True).stdout.strip()
    except OSError:
        sha = ""
    meta = {"built": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "commit": sha}
    tpl = (pathlib.Path(__file__).parent / "page.html").read_text(encoding="utf-8")
    html = tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)) \
              .replace("/*META*/null", json.dumps(meta, ensure_ascii=False))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "mozaik.html"
    path.write_text(html, encoding="utf-8")
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/deneme")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    print(build(pathlib.Path(a.out), a.only))


if __name__ == "__main__":
    main()
