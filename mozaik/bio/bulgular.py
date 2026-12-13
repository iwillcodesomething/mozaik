"""Known findings measured on the biological (spiking) layer.

The same yardstick as docs/DOGRULUK.md, but run on the spiking skeleton,
where behaviour has to emerge from neurons and synapses. Criteria are the
old ones where the task allows it; where they had to change, the row says so.

    python -m mozaik.bio.bulgular --out out/bio      # table + json
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from mozaik.bio import tasks as T
from mozaik.bio.skeleton import build_skeleton

GECTI, KISMEN, KALDI = "✅ GEÇTİ", "🟡 KISMEN", "❌ KALDI"


def _warm(sk, ms=500):
    sk.step(ms)
    return sk


def pavlov_findings(seeds=(0, 1), n_trials=100):
    early_cue, late_cue, early_rew, late_rew, first_rew, base, dips = [], [], [], [], [], [], []
    naive = []

    def dip(sk):
        sk.net.plasticity = False
        tr = np.mean([T.pavlov_trial(sk, reward=0.0) for _ in range(5)], axis=0)
        sk.net.plasticity = True
        w = tr[300 + 600: 300 + 600 + 300]          # 0-300 ms after expected reward
        w = np.convolve(w, np.ones(50) / 50, mode="valid")
        return tr[:300].mean() - w.min()

    for seed in seeds:
        # control: the same probe on an untrained brain (no expectation yet)
        naive.append(dip(_warm(build_skeleton(seed=seed))))
        sk = _warm(build_skeleton(seed=seed))
        r = T.pavlov(sk, n_trials=n_trials)
        cue, rew, b = map(np.array, (r.da_cue, r.da_reward, r.da_base))
        first_rew.append(rew[0] - b[0])
        early_cue.append(cue[:10].mean() - b[:10].mean())
        late_cue.append(cue[-10:].mean() - b[-10:].mean())
        early_rew.append(rew[:10].mean() - b[:10].mean())
        late_rew.append(rew[-10:].mean() - b[-10:].mean())
        base.append(b[-10:].mean())
        # omission probes after training (no learning, so probes don't teach)
        dips.append(dip(sk))
    m = lambda x: float(np.mean(x))
    out = []
    v = m(first_rew)
    out.append(dict(id="V1-01", ad="Beklenmedik ödülde dopamin patlaması",
                    sonuc=f"ilk denemede ödülde +{v:.1f} Hz",
                    olcut="ödülde taban çizgisinin en az 5 Hz üstü",
                    durum=GECTI if v >= 5 else KALDI))
    ec, lc, er, lr_ = m(early_cue), m(late_cue), m(early_rew), m(late_rew)
    ok_shift = lc > lr_ and er > ec
    ok_full = ok_shift and lr_ < 0.2 * er
    out.append(dict(id="V1-02", ad="Dopamin tepkisinin ödülden ipucuna kayması",
                    sonuc=f"ilk 10 deneme ipucu {ec:+.1f}/ödül {er:+.1f} Hz; son 10 ipucu {lc:+.1f}/ödül {lr_:+.1f} Hz",
                    olcut="başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az",
                    durum=GECTI if ok_full else (KISMEN if (ok_shift or lr_ < er) else KALDI)))
    d, d0 = m(dips), m(naive)
    out.append(dict(id="V1-04", ad="Beklenen ödül gelmezse tam beklenen anda düşüş",
                    sonuc=f"beklenen anda {d:.1f} Hz düşüş (eğitimsiz beyinde {d0:.1f} Hz)",
                    olcut="düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük",
                    durum=GECTI if (d >= 2 and d - d0 >= 1) else (KISMEN if d - d0 >= 0.5 else KALDI)))
    return out


def bandit_findings(seeds=(0, 1), n_trials=100):
    last, ws, ls = [], [], []
    for seed in seeds:
        sk = _warm(build_skeleton(seed=seed))
        r = T.bandit(sk, (0.8, 0.2), n_trials=n_trials)
        last.append(float((r.choices[-20:] == 0).mean()))
        a, b = r.win_stay_lose_shift()
        ws.append(a)
        ls.append(b)
    p, w, l = float(np.mean(last)), float(np.mean(ws)), float(np.mean(ls))
    return [
        dict(id="V1-09", ad="İki seçenekli görevde iyi seçeneği öğrenme",
             sonuc=f"son 20 denemede %{100 * p:.0f} (tohumlar: {', '.join(f'%{100 * x:.0f}' for x in last)})",
             olcut="100 denemeden sonra iyi seçeneği %70'ten fazla seçer",
             durum=GECTI if p > 0.7 else (KISMEN if p > 0.55 else KALDI)),
        dict(id="V1-11", ad="Kazanınca kalma, kaybedince kalmaktan daha sık",
             sonuc=f"kazan-kal %{100 * w:.0f}, kaybet-kal %{100 * (1 - l):.0f}",
             olcut="kazan-kal, kaybet-kal oranından en az 5 puan yüksek",
             durum=GECTI if w - (1 - l) >= 0.05 else KALDI),
        dict(id="V1-12", ad="Kaybettikten sonra değiştirme oranı insan aralığında",
             sonuc=f"kaybet-değiştir %{100 * l:.0f}" + ("" if w - (1 - l) >= 0.05 else
                   " (kazanınca da aynı oranda değiştiriyor: seçim sonuca bağlı değil, rastgele)"),
             olcut="insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer)",
             durum=(GECTI if w - (1 - l) >= 0.05 else KISMEN) if 0.3 <= l <= 0.6 else KALDI),
    ]


def fear_findings(seeds=(0, 1), n_train=12):
    pre_p, post_p, post_u = [], [], []
    for seed in seeds:
        sk = _warm(build_skeleton(seed=seed))
        sk.net.plasticity = False
        pre_p.append(T.fear_trial(sk, stim=2)[0])
        sk.net.plasticity = True
        for _ in range(n_train):
            T.fear_trial(sk, stim=2, shock=10.0)
            T.fear_trial(sk, stim=3)              # unpaired tone, never shocked
        sk.net.plasticity = False
        post_p.append(np.mean([T.fear_trial(sk, stim=2)[0] for _ in range(3)]))
        post_u.append(np.mean([T.fear_trial(sk, stim=3)[0] for _ in range(3)]))
    a, b, c = map(lambda x: float(np.mean(x)), (pre_p, post_p, post_u))
    ok = b > 2 * max(a, 0.5) and b > 1.5 * c
    return [dict(id="V4-01a", ad="Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır",
                 sonuc=f"merkezi amigdala: eşlenen ses {a:.1f} → {b:.1f} Hz, eşlenmeyen ses {c:.1f} Hz",
                 olcut="eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi; sönme henüz yok)",
                 durum=GECTI if ok else (KISMEN if b > 2 * max(a, 0.5) else KALDI))]


def run_all(quick=False, separate=False):
    seeds = (0,) if quick else (0, 1)
    # Choice behaviour varies a lot between simulated subjects (one subject can
    # drift to the poor machine for a block), so the two-machine task uses six
    # subjects; two gave too noisy an estimate (KARARLAR #74).
    bseeds = (0,) if quick else tuple(range(6))
    if separate:
        from ..validation.holdout import TEST_OFFSET
        seeds = tuple(s + TEST_OFFSET for s in seeds)
        bseeds = tuple(s + TEST_OFFSET for s in bseeds)
    rows = []
    t0 = time.time()
    rows += pavlov_findings(seeds, n_trials=40 if quick else 100)
    rows += bandit_findings(bseeds, n_trials=40 if quick else 100)
    rows += fear_findings(seeds, n_train=4 if quick else 12)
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
    ap.add_argument("--out", default="out/bio")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--ayri-grup", action="store_true",
                    help="ayarda hiç kullanılmamış ayrı tohum grubu (holdout.TEST_OFFSET)")
    a = ap.parse_args()
    rows, secs = run_all(a.quick, a.ayri_grup)
    os.makedirs(a.out, exist_ok=True)
    md = table(rows)
    n = sum(r["durum"] == GECTI for r in rows)
    grp = "ayrı grup (ayarda kullanılmamış tohumlar)" if a.ayri_grup else "ayar grubu"
    head = f"Biyolojik katman, {grp}: {n}/{len(rows)} bulgu geçti ({secs:.0f} s)\n\n"
    open(os.path.join(a.out, "biyolojik.md"), "w").write(head + md + "\n")
    json.dump(rows, open(os.path.join(a.out, "biyolojik.json"), "w"), ensure_ascii=False, indent=1)
    print(head + md)
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        open(summ, "a").write("## " + head + md + "\n")


if __name__ == "__main__":
    main()
