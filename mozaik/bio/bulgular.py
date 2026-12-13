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


def pavlov_findings(seeds=(0, 1), n_trials=100, n_ext=30):
    early_cue, late_cue, early_rew, late_rew, first_rew, base, dips = [], [], [], [], [], [], []
    naive = []
    ext_cue_first, ext_cue_last, ext_dip_first = [], [], []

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
        # extinction: reward withheld, learning on (V1-07)
        ext = T.pavlov(sk, n_trials=n_ext, reward=0.0)
        ec_, eb_ = np.array(ext.da_cue), np.array(ext.da_base)
        ext_cue_first.append(ec_[:5].mean() - eb_[:5].mean())
        ext_cue_last.append(ec_[-5:].mean() - eb_[-5:].mean())
        tr0 = np.mean(ext.traces[:3], axis=0)
        w0 = np.convolve(tr0[300 + 600: 300 + 900], np.ones(50) / 50, mode="valid")
        ext_dip_first.append(w0.min() - tr0[:300].mean())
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
    out.append(dict(id="V1-03", ad="Tamamen beklenen ödüle tepki yok",
                    sonuc=f"son 10 denemede ödülde {lr_:+.1f} Hz",
                    olcut="eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt)",
                    durum=GECTI if abs(lr_) < 1 else (KISMEN if abs(lr_) < 2 else KALDI)))
    d, d0 = m(dips), m(naive)
    out.append(dict(id="V1-04", ad="Beklenen ödül gelmezse tam beklenen anda düşüş",
                    sonuc=f"beklenen anda {d:.1f} Hz düşüş (eğitimsiz beyinde {d0:.1f} Hz)",
                    olcut="düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük",
                    durum=GECTI if (d >= 2 and d - d0 >= 1) else (KISMEN if d - d0 >= 0.5 else KALDI)))
    c0, c1, fd = m(ext_cue_first), m(ext_cue_last), m(ext_dip_first)
    ok_dip = fd < -2.0
    ok_cue = c0 > 1.0 and c1 < 0.3 * c0
    out.append(dict(id="V1-07", ad="Sönme: ödül kesilince ipucu tepkisi ve değer söner",
                    sonuc=f"ipucu tepkisi {c0:+.1f} → {c1:+.1f} Hz (ilk/son 5 sönme denemesi); "
                          f"ilk sönme denemelerinde ödül anında {fd:+.1f} Hz",
                    olcut="ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş",
                    durum=GECTI if (ok_dip and ok_cue) else (KISMEN if (ok_dip or ok_cue) else KALDI)))
    return out


def probability_findings(seeds=(0, 1), n_per=60, ps=(0.0, 0.25, 0.5, 1.0)):
    """Fiorillo 2003: four cues predict reward with different probabilities,
    trials interleaved."""
    cue = {p: [] for p in ps}
    rew = {p: [] for p in ps}
    for seed in seeds:
        sk = _warm(build_skeleton(seed=seed))
        rng = np.random.default_rng(seed + 31)
        order = np.repeat(np.arange(len(ps)), n_per)
        rng.shuffle(order)
        c_s = {p: [] for p in ps}
        r_s = {p: [] for p in ps}
        for i, k in enumerate(order):
            p = ps[k]
            r = 1.0 if rng.random() < p else 0.0
            tr = T.pavlov_trial(sk, stim=int(k), reward=r)
            b = tr[:300].mean()
            if i >= len(order) // 2:            # second half: after learning
                c_s[p].append(tr[330:430].mean() - b)
                if r:
                    r_s[p].append(tr[930:1030].mean() - b)
        for p in ps:
            cue[p].append(np.mean(c_s[p]))
            if r_s[p]:
                rew[p].append(np.mean(r_s[p]))
    c = np.array([np.mean(cue[p]) for p in ps])
    r = np.array([np.mean(rew[p]) for p in ps[1:]])
    ok_c, ok_r = bool(np.all(np.diff(c) > 0)), bool(np.all(np.diff(r) < 0))
    return [dict(id="V1-05", ad="Ödül olasılığına göre ölçeklenme",
                 sonuc="olasılık " + ", ".join(f"{p:g}" for p in ps) + "; ipucu: " +
                       ", ".join(f"{x:+.1f}" for x in c) + "; ödül (geldiyse): " +
                       ", ".join(f"{x:+.1f}" for x in r) + " Hz",
                 olcut="ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003)",
                 durum=GECTI if (ok_c and ok_r) else (KISMEN if (ok_c or ok_r) else KALDI))]


def bandit_findings(seeds=(0, 1), n_trials=100, n_rev=3, n_after=80):
    last, ws, ls, post_early, post_late, sw_early, sw_late = [], [], [], [], [], [], []
    for i, seed in enumerate(seeds):
        sk = _warm(build_skeleton(seed=seed))
        r = T.bandit(sk, (0.8, 0.2), n_trials=n_trials)
        c1, r1 = r.choices, r.rewards
        if i < n_rev:
            # reversal (V1-10): the same brain goes on with the machines swapped;
            # only some subjects, to keep the CI run short
            c2 = T.bandit(sk, (0.2, 0.8), n_trials=n_after).choices
            post_early.append(float((c2[:5] == 1).mean()))
            post_late.append(float((c2[-20:] == 1).mean()))
        last.append(float((c1[-20:] == 0).mean()))
        stay = c1[1:] == c1[:-1]
        win = r1[:-1]
        ws.append(stay[win].mean())
        ls.append((~stay[~win]).mean())
        sw = c1[1:] != c1[:-1]
        sw_early.append(sw[:20].mean())
        sw_late.append(sw[-20:].mean())
    p, w, l = float(np.mean(last)), float(np.mean(ws)), float(np.mean(ls))
    pe, pl = float(np.mean(post_early)), float(np.mean(post_late))
    se, sl = float(np.mean(sw_early)), float(np.mean(sw_late))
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
        dict(id="V1-10", ad="Tersine çevirmede önce ısrar, sonra uyum",
             sonuc=f"değişimden sonraki ilk 5 denemede yeni iyi makine %{100 * pe:.0f}, "
                   f"son 20 denemede %{100 * pl:.0f} (tohumlar: {', '.join(f'%{100 * x:.0f}' for x in post_late)})",
             olcut="ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte)",
             durum=GECTI if (pe < 0.5 and pl > 0.65) else (KISMEN if (pe < 0.5 or pl > 0.65) else KALDI)),
        dict(id="V1-13", ad="Deneyim arttıkça keşif azalır",
             sonuc=f"ilk 20 denemede değiştirme %{100 * se:.0f}, 80-100 arası %{100 * sl:.0f}",
             olcut="baştaki değiştirme oranı en az 10 puan yüksek",
             durum=GECTI if se > sl + 0.1 else (KISMEN if se > sl else KALDI)),
    ]


def fear_findings(seeds=(0, 1), n_train=12, n_ext=30):
    pre_p, post_p, post_u, ext_p, ext_u = [], [], [], [], []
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
        # extinction: the conditioned tone alone, no shock (standard protocol)
        sk.net.plasticity = True
        for _ in range(n_ext):
            T.fear_trial(sk, stim=2)
        sk.net.plasticity = False
        ext_p.append(np.mean([T.fear_trial(sk, stim=2)[0] for _ in range(3)]))
        ext_u.append(np.mean([T.fear_trial(sk, stim=3)[0] for _ in range(3)]))
    a, b, c, d, e = map(lambda x: float(np.mean(x)), (pre_p, post_p, post_u, ext_p, ext_u))
    ok = b > 2 * max(a, 0.5) and b > 1.5 * c
    rows = [dict(id="V4-01a", ad="Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır",
                 sonuc=f"merkezi amigdala: eşlenen ses {a:.1f} → {b:.1f} Hz, eşlenmeyen ses {c:.1f} Hz",
                 olcut="eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi)",
                 durum=GECTI if ok else (KISMEN if b > 2 * max(a, 0.5) else KALDI))]
    gain, left = b - a, d - a
    frac = left / gain if gain > 0 else float("nan")
    ok2 = gain > 0 and frac < 0.2
    rows.append(dict(id="V4-01b", ad="Korku sönmesi: şoksuz seslerle korku tepkisi azalır",
                     sonuc=f"eşlenen ses: öğrenme sonu {b:.1f} Hz, {n_ext} şoksuz sesten sonra {d:.1f} Hz "
                           f"(öğrenmeyle gelen artışın %{100 * frac:.0f}'i kaldı); eşlenmeyen ses {c:.1f} → {e:.1f} Hz",
                     olcut="öğrenmeyle gelen artış beşte birin altına iner (eski modeldeki ölçütün karşılığı)",
                     durum=GECTI if ok2 else (KISMEN if gain > 0 and frac < 0.6 else KALDI)))
    return rows


def _ssrt(go_rts, stop_by_ssd):
    """Integration method (Verbruggen et al. 2019): for each SSD with
    0 < p(respond) < 1, SSRT = the go RT at the p-th quantile minus the SSD;
    averaged over SSDs. Go omissions count as the longest RT."""
    go = np.sort(np.array([r if r is not None else T.GO_MAX_MS + T.MOTOR_DELAY_MS for r in go_rts], float))
    est = []
    for ssd, rts in stop_by_ssd.items():
        p = np.mean([r is not None for r in rts])
        if 0 < p < 1:
            n = min(max(int(np.ceil(p * len(go))) - 1, 0), len(go) - 1)
            est.append(go[n] - ssd)
    return float(np.mean(est)) if est else float("nan")


def _stop_block(sk, rng, n_go, ssds, n_per):
    kinds = [None] * n_go + [s for s in ssds for _ in range(n_per)]
    rng.shuffle(kinds)
    go, stop = [], {s: [] for s in ssds}
    for k in kinds:
        rt = T.stop_trial(sk, ssd=k)
        (go.append(rt) if k is None else stop[k].append(rt))
    return go, stop


def stop_findings(seeds=(0, 1, 2), n_go=20, ssds=(200, 250, 300, 350, 400, 450), n_per=4):
    """Stop-signal task (V1-20-23). Each subject first learns, in the
    two-machine task with a sure machine, which action the go stimulus
    calls for; then plasticity is switched off and go and stop trials are
    mixed. V1-23 halves the right IFG -> STN pathway in the same brain."""
    p_short, p_long, go_m, fail_m, ss, ss_half, prow = [], [], [], [], [], [], []
    for seed in seeds:
        sk = _warm(build_skeleton(seed=seed))
        T.bandit(sk, (1.0, 0.0), n_trials=60)
        sk.net.plasticity = False
        rng = np.random.default_rng(seed + 7)
        go, stop = _stop_block(sk, rng, n_go, ssds, n_per)
        ps = [float(np.mean([r is not None for r in stop[s]])) for s in ssds]
        prow.append(ps)
        p_short.append(ps[0]); p_long.append(ps[-1])
        g = [r for r in go if r is not None]
        f = [r for s in ssds for r in stop[s] if r is not None]
        go_m.append(np.mean(g) if g else np.nan)
        fail_m.append(np.mean(f) if f else np.nan)
        ss.append(_ssrt(go, stop))
        for pr in sk.net.projs:
            if pr.pre.name == "rIFG" and pr.post.name.startswith("STN_"):
                pr.scale(0.5)
        go2, stop2 = _stop_block(sk, rng, n_go, ssds, n_per)
        ss_half.append(_ssrt(go2, stop2))
    pmean = np.mean(prow, 0)
    dp = float(pmean[-1] - pmean[0])
    gm, fm = float(np.nanmean(go_m)), float(np.nanmean(fail_m))
    s1, s2 = float(np.nanmean(ss)), float(np.nanmean(ss_half))
    return [
        dict(id="V1-20", ad="Dur sinyali geciktikçe durabilme azalır",
             sonuc="p(tepki): " + ", ".join(f"{x:.2f}" for x in pmean) + f" (dur gecikmesi {ssds[0]}-{ssds[-1]} ms)",
             olcut="gecikmeyle artar (en az 0.5 puan)",
             durum=GECTI if dp >= 0.5 else (KISMEN if dp > 0.2 else KALDI)),
        dict(id="V1-21", ad="Durdurulamayan tepkiler normal tepkilerden hızlı",
             sonuc=f"durdurulamayan {fm:.0f} ms, normal {gm:.0f} ms",
             olcut="durdurulamayan tepki süresi < normal tepki süresi",
             durum=GECTI if fm < gm else KALDI),
        dict(id="V1-22", ad="Durdurma süresi (SSRT) yaklaşık 200 ms",
             sonuc=f"SSRT = {s1:.0f} ms (denekler: {', '.join(f'{x:.0f}' for x in ss)})",
             olcut="sağlıklı yetişkinlerde ~150-300 ms",
             durum=GECTI if 150 <= s1 <= 300 else (KISMEN if 100 <= s1 <= 350 else KALDI)),
        dict(id="V1-23", ad="Sağ alt frontal korteks zayıflayınca durdurma yavaşlar",
             sonuc=f"SSRT {s1:.0f} → {s2:.0f} ms (sağ IFG → STN yolu yarıya indirilince, aynı beyinde)",
             olcut="rIFG gücü azalınca SSRT en az 20 ms uzar",
             durum=GECTI if s2 - s1 >= 20 else (KISMEN if s2 > s1 else KALDI)),
    ]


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
    rows += pavlov_findings(seeds, n_trials=40 if quick else 100, n_ext=10 if quick else 30)
    rows += probability_findings(seeds, n_per=20 if quick else 60)
    rows += bandit_findings(bseeds, n_trials=40 if quick else 100, n_rev=1 if quick else 3,
                            n_after=30 if quick else 80)
    rows += fear_findings(seeds, n_train=4 if quick else 12, n_ext=10 if quick else 30)
    sseeds = (0,) if quick else (0, 1, 2)
    if separate:
        sseeds = tuple(s + TEST_OFFSET for s in sseeds)
    rows += stop_findings(sseeds, n_go=10 if quick else 20, n_per=2 if quick else 4)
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
