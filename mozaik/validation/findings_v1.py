"""V1 findings: reward loop (VTA, striatum, prefrontal cortex)."""
from __future__ import annotations

from functools import lru_cache

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.optimize import curve_fit  # noqa: E402

from ..circuits import build_v1  # noqa: E402
from ..tasks import choice as ch  # noqa: E402
from ..tasks import intertemporal as it  # noqa: E402
from ..tasks import pavlovian as pv  # noqa: E402
from ..tasks import stop_signal as ss  # noqa: E402
from .registry import GECTI, KALDI, KISMEN, Result, finding, future  # noqa: E402

N_SUBJECTS = 30
T_AXIS = (np.arange(pv.T) - pv.CUE_ON) * 0.1  # seconds from cue onset


def _status(ok: bool, partial: bool = False) -> str:
    return GECTI if ok else (KISMEN if partial else KALDI)


def _fig(w=6.0, h=3.2, n=1):
    fig, axes = plt.subplots(1, n, figsize=(w * n if n > 1 else w, h))
    return fig, axes


def _mark_events(ax):
    ax.axvline(0, color="tab:green", ls=":", lw=1)
    ax.axvline((pv.REWARD_BIN - pv.CUE_ON) * 0.1, color="tab:orange", ls=":",
               lw=1)
    ax.set_xlabel("ipucundan sonra süre (s)  [yeşil: ipucu, turuncu: ödül]")
    ax.set_ylabel("dopamin ateşleme (Hz)")


# ----------------------------------------------------------------------
# Pavlovian experiments (deterministic; cached and shared by findings)
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def acquisition():
    b = build_v1(seed=0, n_cues=5)
    rng = np.random.default_rng(0)
    recs = pv.run_block(b, 200, [0], 1.0, 5, rng)
    omit = pv.run_trial(b, [0], 0.0, 5)
    return recs, omit


@lru_cache(maxsize=None)
def probability_experiment():
    ps = (0.0, 0.25, 0.5, 0.75, 1.0)
    b = build_v1(seed=0, n_cues=5)
    rng = np.random.default_rng(1)
    cue_resp = {p: [] for p in ps}
    rew_resp = {p: [] for p in ps}
    for k in range(600):
        for i, p in enumerate(ps):
            rewarded = rng.random() < p
            rec = pv.run_trial(b, [i], 1.0 if rewarded else 0.0, 5)
            if k >= 300:
                cue_resp[p].append(pv.cue_response(rec))
                if rewarded:
                    rew_resp[p].append(pv.reward_response(rec))
    return ps, ({p: float(np.mean(v)) for p, v in cue_resp.items()},
                {p: (float(np.mean(v)) if v else np.nan)
                 for p, v in rew_resp.items()})


@lru_cache(maxsize=None)
def extinction_experiment():
    b = build_v1(seed=0, n_cues=5)
    rng = np.random.default_rng(2)
    pv.run_block(b, 200, [0], 1.0, 5, rng)
    ext = pv.run_block(b, 150, [0], 0.0, 5, rng)
    return ext


@lru_cache(maxsize=None)
def blocking_experiment():
    rng = np.random.default_rng(3)
    # blocking group: A+ then AB+
    b = build_v1(seed=0, n_cues=5)
    pv.run_block(b, 150, [0], 1.0, 5, rng)
    pv.run_block(b, 150, [0, 1], 1.0, 5, rng)
    blocked = pv.run_trial(b, [1], 0.0, 5)
    # control group: CD+ only (overshadowing)
    c = build_v1(seed=0, n_cues=5)
    pv.run_block(c, 150, [2, 3], 1.0, 5, rng)
    control = pv.run_trial(c, [3], 0.0, 5)
    return blocked, control


# ----------------------------------------------------------------------
@finding("V1-01", "V1", "Beklenmedik ödülde dopamin patlaması",
         "Schultz, Dayan & Montague 1997", "tasarımla")
def f_unexpected_reward():
    recs, _ = acquisition()
    r0 = pv.reward_response(recs[0])
    fig, ax = _fig()
    ax.plot(T_AXIS, recs[0].rate, color="k")
    _mark_events(ax)
    ax.set_title("İlk deneme: ödül beklenmiyor")
    return Result(_status(r0 > 5.0), f"ödülde +{r0:.1f} Hz",
                  "ödülde taban çizgisinin en az 5 Hz üstü", fig)


@finding("V1-02", "V1", "Dopamin tepkisinin ödülden ipucuna kayması",
         "Schultz, Dayan & Montague 1997", "kendiliğinden")
def f_shift():
    recs, _ = acquisition()
    early_c, early_r = pv.cue_response(recs[0]), pv.reward_response(recs[0])
    late_c, late_r = pv.cue_response(recs[-1]), pv.reward_response(recs[-1])
    ok = early_r > early_c and late_c > late_r and late_r < 0.2 * early_r
    fig, axes = _fig(n=2)
    for i, idx in enumerate([0, 5, 20, 199]):
        axes[0].plot(T_AXIS, recs[idx].rate + 12 * i, label=f"deneme {idx + 1}")
    _mark_events(axes[0])
    axes[0].set_ylabel("Hz (denemeler kaydırıldı)")
    axes[0].legend(fontsize=7)
    tr = np.arange(len(recs))
    axes[1].plot(tr, [pv.cue_response(r) for r in recs], label="ipucunda")
    axes[1].plot(tr, [pv.reward_response(r) for r in recs], label="ödülde")
    axes[1].set_xlabel("deneme")
    axes[1].set_ylabel("tepki (Hz)")
    axes[1].legend()
    fig.suptitle("Öğrenmeyle dopamin tepkisi ipucuna kayıyor")
    fig.tight_layout()
    return Result(_status(ok),
                  f"başta ipucu {early_c:.1f}/ödül {early_r:.1f} Hz; "
                  f"sonda ipucu {late_c:.1f}/ödül {late_r:.1f} Hz",
                  "başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi "
                  "başlangıcın %20'sinden az", fig)


@finding("V1-03", "V1", "Tamamen beklenen ödüle tepki yok",
         "Schultz, Dayan & Montague 1997", "kendiliğinden")
def f_predicted_reward():
    recs, _ = acquisition()
    r = pv.reward_response(recs[-1])
    return Result(_status(abs(r) < 1.0), f"{r:+.2f} Hz",
                  "eğitimden sonra ödüldeki tepki |x| < 1 Hz")


@finding("V1-04", "V1", "Beklenen ödül gelmezse tam beklenen anda düşüş",
         "Schultz, Dayan & Montague 1997", "kendiliğinden")
def f_omission():
    _, omit = acquisition()
    dip_t = int(np.argmin(omit.rate))
    dip = omit.rate[dip_t] - omit.rate[0]
    ok = dip_t == pv.REWARD_BIN and dip < -2.0
    fig, ax = _fig()
    ax.plot(T_AXIS, omit.rate, color="k")
    _mark_events(ax)
    ax.set_title("Eğitilmiş ipucu, ödül verilmedi")
    return Result(_status(ok),
                  f"en düşük nokta ödül anında ({dip:+.1f} Hz)"
                  if dip_t == pv.REWARD_BIN else
                  f"en düşük nokta yanlış anda (kutu {dip_t})",
                  "düşüş beklenen ödül anında ve en az 2 Hz", fig)


@finding("V1-05", "V1", "Ödül olasılığına göre ölçeklenme",
         "Fiorillo, Tobler & Schultz 2003", "kendiliğinden")
def f_probability():
    ps, (cue, rew) = probability_experiment()
    c = np.array([cue[p] for p in ps])
    r = np.array([rew[p] for p in ps[1:]])
    ok = np.all(np.diff(c) > 0) and np.all(np.diff(r) < 0)
    fig, ax = _fig()
    ax.plot(ps, c, "o-", label="ipucunda")
    ax.plot(ps[1:], r, "s-", label="ödülde (ödül geldiyse)")
    ax.set_xlabel("ödül olasılığı")
    ax.set_ylabel("tepki (Hz)")
    ax.legend()
    ax.set_title("Fiorillo 2003 deseni")
    return Result(_status(ok),
                  "ipucu: " + ", ".join(f"{x:.1f}" for x in c) +
                  " | ödül: " + ", ".join(f"{x:.1f}" for x in r),
                  "ipucu tepkisi olasılıkla artar, ödül tepkisi azalır", fig)


@finding("V1-06", "V1", "Olumsuz hatanın ateşlemede daha dar aralıkta kodlanması",
         "Bayer & Glimcher 2005", "tasarımla")
def f_asymmetry():
    recs, omit = acquisition()
    up = pv.reward_response(recs[0])
    down = -(omit.rate[pv.REWARD_BIN] - omit.rate[0])
    ratio = up / max(down, 1e-9)
    return Result(_status(ratio > 2.0),
                  f"+1 hata: +{up:.1f} Hz, -1 hata: -{down:.1f} Hz (oran {ratio:.1f})",
                  "olumlu tepki aralığı olumsuzun en az 2 katı")


@finding("V1-07", "V1", "Sönme: ödül kesilince ipucu tepkisi ve değer söner",
         "Pavlov 1927; Pan ve ark. 2008", "kendiliğinden")
def f_extinction():
    ext = extinction_experiment()
    c = np.array([pv.cue_response(r) for r in ext])
    first_dip = ext[0].rate[pv.REWARD_BIN] - ext[0].rate[0]
    ok = c[-1] < 0.3 * c[0] and first_dip < -2.0
    fig, ax = _fig()
    ax.plot(c, label="ipucu tepkisi")
    ax.plot([r.value[pv.REWARD_BIN - 1] * 10 for r in ext],
            label="striatal değer ×10")
    ax.set_xlabel("sönme denemesi")
    ax.set_ylabel("Hz / değer")
    ax.legend()
    ax.set_title("Sönme")
    return Result(_status(ok),
                  f"ipucu tepkisi {c[0]:.1f} → {c[-1]:.1f} Hz; "
                  f"ilk denemede ödül anında {first_dip:+.1f} Hz",
                  "150 denemede ipucu tepkisi başlangıcın %30'unun altına "
                  "iner ve ilk denemede ödül anında düşüş olur", fig)


@finding("V1-08", "V1", "Engelleme (blocking)",
         "Kamin 1969; Waelti, Dickinson & Schultz 2001", "kendiliğinden")
def f_blocking():
    blocked, control = blocking_experiment()
    vb = pv.cue_response(blocked)
    vc = pv.cue_response(control)
    ok = vb < 0.5 * vc
    fig, ax = _fig()
    ax.bar(["engellenen ipucu", "kontrol ipucu"], [vb, vc],
           color=["tab:gray", "tab:blue"])
    ax.set_ylabel("ipucu tepkisi (Hz)")
    ax.set_title("Önceden öğrenilmiş ipucu yenisini engelliyor")
    return Result(_status(ok), f"engellenen {vb:.2f} Hz, kontrol {vc:.2f} Hz",
                  "engellenen ipucunun tepkisi kontrolün yarısından az", fig)


# ----------------------------------------------------------------------
# Choice experiments (stochastic; averaged over simulated subjects)
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def bandit_experiment():
    rows, curves = [], []
    for s in range(N_SUBJECTS):
        b = build_v1(seed=s)
        rng = np.random.default_rng(100 + s)
        c, r = ch.bandit(b, rng)
        best = np.where(np.arange(len(c)) < 100, c == 0, c == 1)
        stay = c[1:] == c[:-1]
        win = r[:-1] > 0
        rows.append(dict(
            pre=best[80:100].mean(), post_early=best[100:105].mean(),
            post_late=best[180:200].mean(),
            win_stay=stay[win].mean(), lose_stay=stay[~win].mean(),
            switch_early=(~stay[:20]).mean(),
            switch_late=(~stay[79:99]).mean()))
        curves.append(best.astype(float))
    m = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    return m, np.array(curves)


def _bandit_fig():
    m, curves = bandit_experiment()
    fig, ax = _fig()
    k = 5
    sm = np.convolve(curves.mean(0), np.ones(k) / k, mode="same")
    ax.plot(sm, color="k")
    ax.axvline(100, color="tab:red", ls=":", label="olasılıklar tersine döndü")
    ax.axhline(0.5, color="gray", lw=0.5)
    ax.set_xlabel("deneme")
    ax.set_ylabel("iyi seçeneği seçme oranı")
    ax.set_ylim(0, 1)
    ax.legend()
    ax.set_title(f"İki kollu görev, {N_SUBJECTS} sanal kişi")
    return fig


@finding("V1-09", "V1", "İki seçenekli görevde iyi seçeneği öğrenme",
         "Sutton & Barto 1998; Daw ve ark. 2006", "kendiliğinden")
def f_bandit_learn():
    m, _ = bandit_experiment()
    return Result(_status(m["pre"] > 0.7), f"son 20 denemede %{100 * m['pre']:.0f}",
                  "100 denemeden sonra iyi seçeneği %70'ten fazla seçer",
                  _bandit_fig())


@finding("V1-10", "V1", "Tersine çevirmede önce ısrar, sonra uyum",
         "Cools ve ark. 2002", "kendiliğinden")
def f_reversal():
    m, _ = bandit_experiment()
    ok = m["post_early"] < 0.5 and m["post_late"] > 0.65
    return Result(_status(ok),
                  f"değişimden hemen sonra %{100 * m['post_early']:.0f}, "
                  f"80 deneme sonra %{100 * m['post_late']:.0f}",
                  "ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65")


@finding("V1-11", "V1", "Kazanınca aynı seçimde kalma, kaybedince kalmaktan daha sık",
         "Worthy ve ark. 2013", "kendiliğinden")
def f_win_stay():
    m, _ = bandit_experiment()
    ok = m["win_stay"] - m["lose_stay"] > 0.05
    return Result(_status(ok),
                  f"kazan-kal %{100 * m['win_stay']:.0f}, kaybet-kal "
                  f"%{100 * m['lose_stay']:.0f}",
                  "kazan-kal, kaybet-kal oranından en az 5 puan yüksek")


@finding("V1-12", "V1", "Kaybettikten sonra değiştirme oranı insan aralığında",
         "Worthy ve ark. 2013; den Ouden ve ark. 2013", "")
def f_lose_shift():
    m, _ = bandit_experiment()
    ls = 1 - m["lose_stay"]
    return Result(_status(0.3 <= ls <= 0.6), f"kaybet-değiştir %{100 * ls:.0f}",
                  "insanlarda yaklaşık %30-60",
                  note="Model insanlardan daha ısrarcı: Go/NoGo ağırlıkları "
                       "ayrıştıktan sonra seçim fazla kararlı hale geliyor. "
                       "V2'de noradrenalin (uyarılma) ile keşif ayarı bunu "
                       "düzeltmek için ilk aday.")


@finding("V1-13", "V1", "Deneyim arttıkça keşif azalır",
         "Daw ve ark. 2006", "kendiliğinden")
def f_explore_decrease():
    m, _ = bandit_experiment()
    ok = m["switch_early"] > m["switch_late"] + 0.1
    return Result(_status(ok),
                  f"ilk 20 denemede değiştirme %{100 * m['switch_early']:.0f}, "
                  f"80-100 arası %{100 * m['switch_late']:.0f}",
                  "baştaki değiştirme oranı en az 10 puan yüksek")


@lru_cache(maxsize=None)
def pst_experiment():
    out = {}
    for label, d in (("yüksek", 0.5), ("normal", 0.0), ("düşük", -0.5)):
        res = []
        for s in range(N_SUBJECTS):
            b = build_v1(seed=s, tonic_dopamine=d)
            rng = np.random.default_rng(200 + s)
            ch.probabilistic_selection(b, rng)
            res.append(ch.pst_test(b, rng))
        out[label] = tuple(np.mean(res, axis=0))
    return out


@finding("V1-14", "V1",
         "Dopamin yüksekken ödülden, düşükken cezadan daha iyi öğrenme",
         "Frank, Seeberger & O'Reilly 2004", "tasarımla")
def f_frank():
    out = pst_experiment()
    diff = {k: v[0] - v[1] for k, v in out.items()}
    monotone = diff["yüksek"] > diff["normal"] > diff["düşük"]
    ok = monotone and diff["yüksek"] > 0 and diff["düşük"] < 0
    partial = monotone and diff["yüksek"] - diff["düşük"] > 0.15
    fig, ax = _fig()
    labels = list(out)
    x = np.arange(len(labels))
    ax.bar(x - 0.2, [out[k][0] for k in labels], 0.4, label="A'yı seç (ödülden)")
    ax.bar(x + 0.2, [out[k][1] for k in labels], 0.4, label="B'den kaçın (cezadan)")
    ax.set_xticks(x, [f"dopamin {k}" for k in labels])
    ax.set_ylim(0.4, 1.0)
    ax.legend(fontsize=8)
    ax.set_title("Olasılıklı seçim görevi")
    meas = "; ".join(f"{k}: A-seç {v[0]:.2f}, B-kaçın {v[1]:.2f}"
                     for k, v in out.items())
    return Result(_status(ok, partial), meas,
                  "yüksek dopaminde A-seç > B-kaçın, düşük dopaminde "
                  "B-kaçın > A-seç", fig,
                  note=("Yön doğru (fark dopaminle düzenli azalıyor), ama düşük "
                        "dopaminde B-kaçın A-seç'i geçmiyor." if not ok else
                        (f"Geçti, ama düşük dopamindeki fark çok küçük "
                         f"({-diff['düşük']:.2f}); insan verisinde daha belirgin."
                         if diff["düşük"] > -0.05 else "")))


@lru_cache(maxsize=None)
def devaluation_experiment():
    out = {}
    for label, n in (("kısa eğitim", 30), ("uzun eğitim", 240)):
        res = []
        for s in range(N_SUBJECTS):
            b = build_v1(seed=s)
            rng = np.random.default_rng(300 + s)
            res.append(ch.devaluation(b, rng, n))
        dev, val = np.mean(res, axis=0)
        out[label] = (float(dev), float(val))
    return out


@finding("V1-15", "V1",
         "Kısa eğitimde amaca yönelik, uzun eğitimde alışkanlık davranışı",
         "Adams 1982; Tricomi, Balleine & O'Doherty 2009", "ayarlandı")
def f_habit():
    out = devaluation_experiment()
    ratio = {k: d / max(v, 1e-9) for k, (d, v) in out.items()}
    ok = (ratio["kısa eğitim"] < 0.7 and ratio["uzun eğitim"] > 0.85
          and ratio["uzun eğitim"] - ratio["kısa eğitim"] > 0.25)
    fig, ax = _fig()
    labels = list(out)
    x = np.arange(2)
    ax.bar(x - 0.2, [out[k][1] for k in labels], 0.4, label="değeri duran yiyecek")
    ax.bar(x + 0.2, [out[k][0] for k in labels], 0.4, label="doyulan yiyecek")
    ax.set_xticks(x, labels)
    ax.set_ylabel("sönme testinde basma oranı")
    ax.legend()
    ax.set_title("Değersizleştirme testi")
    return Result(_status(ok),
                  "; ".join(f"{k}: doyulan/değerli oranı {ratio[k]:.2f}"
                            for k in labels),
                  "kısa eğitimde oran < 0.7, uzun eğitimde > 0.85", fig,
                  note="Alışkanlığa geçiş hızı (habit_trials) bu bulguya göre "
                       "seçildi.")


DELAYS = np.array([1, 7, 14, 30, 60, 90, 180, 365], dtype=float)


def _fit_discount(ip):
    hyp = lambda D, k: 1 / (1 + k * D)  # noqa: E731
    ex = lambda D, r: np.exp(-r * D)  # noqa: E731
    (k,), _ = curve_fit(hyp, DELAYS, ip, p0=[0.01])
    (r,), _ = curve_fit(ex, DELAYS, ip, p0=[0.01])
    sst = np.sum((ip - ip.mean()) ** 2)
    r2h = 1 - np.sum((ip - hyp(DELAYS, k)) ** 2) / sst
    r2e = 1 - np.sum((ip - ex(DELAYS, r)) ** 2) / sst
    return k, r2h, r, r2e


@lru_cache(maxsize=None)
def discount_experiment():
    out = {}
    for label, ctrl in (("normal PFC", 1.0), ("zayıflatılmış PFC", 0.5)):
        b = build_v1(seed=0, pfc=dict(control=ctrl))
        ip = it.indifference_curve(b, DELAYS) / 100.0
        out[label] = (ip, *_fit_discount(ip))
    return out


@finding("V1-16", "V1", "Gecikmeli ödül hiperbolik biçimde indirgenir",
         "Mazur 1987; Kirby 1997", "tasarımla")
def f_hyperbolic():
    ip, k, r2h, r, r2e = discount_experiment()["normal PFC"]
    fig, ax = _fig()
    for label, (ipl, kl, *_rest) in discount_experiment().items():
        ax.plot(DELAYS, ipl, "o", label=f"{label} (k={kl:.4f})")
        dd = np.linspace(0, 365, 200)
        ax.plot(dd, 1 / (1 + kl * dd), lw=1)
    ax.set_xlabel("gecikme (gün)")
    ax.set_ylabel("öznel değer (100 TL'nin kesri)")
    ax.legend()
    ax.set_title("Kayıtsızlık noktaları ve hiperbolik uyum")
    return Result(_status(r2h > r2e and r2h > 0.85),
                  f"hiperbolik R²={r2h:.3f}, üstel R²={r2e:.3f}",
                  "hiperbolik uyum üstelden iyi ve R² > 0.85", fig,
                  note="Biçim, striatumdaki farklı indirgeme hızlarına sahip "
                       "birimler topluluğundan geliyor (Tanaka ve ark. 2004).")


@finding("V1-17", "V1", "Ortak gecikme eklenince tercih tersine döner",
         "Ainslie 1975; Kirby & Herrnstein 1995", "kendiliğinden")
def f_reversal_pref():
    b = build_v1(seed=0)
    near = float(it.choose(b, [[80, 0], [100, 30]])[1][1])
    far = float(it.choose(b, [[80, 90], [100, 120]])[1][1])
    ok = near < 0.5 < far
    return Result(_status(ok),
                  f"bugün 80 / 30 gün sonra 100: büyük-geç %{100 * near:.0f}; "
                  f"90 gün sonra 80 / 120 gün sonra 100: büyük-geç %{100 * far:.0f}",
                  "yakın çiftte küçük-erken, uzak çiftte büyük-geç tercih edilir")


@finding("V1-18", "V1", "Lateral PFC zayıflayınca seçim dürtüselleşir",
         "Figner ve ark. 2010; McClure ve ark. 2004", "kendiliğinden")
def f_pfc_impulsive():
    out = discount_experiment()
    k_n = out["normal PFC"][1]
    k_w = out["zayıflatılmış PFC"][1]
    return Result(_status(k_w > 1.3 * k_n), f"k: {k_n:.4f} → {k_w:.4f}",
                  "PFC gücü yarıya inince k en az %30 artar")


@finding("V1-19", "V1", "İndirgeme katsayısı insan aralığında",
         "Kirby, Petry & Bickel 1999", "ayarlandı")
def f_k_range():
    k = discount_experiment()["normal PFC"][1]
    return Result(_status(0.002 <= k <= 0.05), f"k = {k:.4f}/gün",
                  "sağlıklı yetişkinlerde büyük miktarlar için ~0.002-0.05/gün")


@lru_cache(maxsize=None)
def stop_experiment():
    out = {}
    for label, ctrl in (("normal", 1.0), ("zayıf rIFG", 0.6)):
        go_all, sig_all = [], {}
        for s in range(4):
            b = build_v1(seed=s, dt=0.001, pfc=dict(control=ctrl))
            rng = np.random.default_rng(400 + s)
            go, sig = ss.run_session(b, rng)
            go_all.append(go)
            for k, v in sig.items():
                sig_all.setdefault(k, []).extend(v)
        go = np.concatenate(go_all)
        ssrt = ss.ssrt_integration(go, sig_all)
        p = {k: float(np.mean([r is not None for r in v]))
             for k, v in sig_all.items()}
        srt = np.array([r for v in sig_all.values() for r in v if r is not None])
        out[label] = dict(go=go, p=p, srt=srt, ssrt=ssrt)
    return out


@finding("V1-20", "V1", "Dur sinyali geciktikçe durabilme azalır",
         "Logan & Cowan 1984", "kendiliğinden")
def f_inhibition_function():
    d = stop_experiment()["normal"]
    ssds = sorted(d["p"])
    p = np.array([d["p"][s] for s in ssds])
    ok = np.all(np.diff(p) >= -0.02) and p[-1] - p[0] > 0.5
    fig, ax = _fig()
    for label, dd in stop_experiment().items():
        ax.plot([s * 1000 for s in ssds], [dd["p"][s] for s in ssds], "o-",
                label=f"{label} (SSRT {dd['ssrt'] * 1000:.0f} ms)")
    ax.set_xlabel("dur sinyali gecikmesi (ms)")
    ax.set_ylabel("yine de tepki verme olasılığı")
    ax.legend()
    ax.set_title("Engelleme fonksiyonu")
    return Result(_status(ok), "p(tepki): " + ", ".join(f"{x:.2f}" for x in p),
                  "gecikmeyle artar (en az 0.5 puan)", fig)


@finding("V1-21", "V1", "Durdurulamayan tepkiler normal tepkilerden hızlı",
         "Logan & Cowan 1984", "kendiliğinden")
def f_signal_respond():
    d = stop_experiment()["normal"]
    go, srt = d["go"].mean(), d["srt"].mean()
    return Result(_status(srt < go),
                  f"durdurulamayan {srt * 1000:.0f} ms, normal {go * 1000:.0f} ms",
                  "durdurulamayan tepki süresi < normal tepki süresi")


@finding("V1-22", "V1", "Durdurma süresi (SSRT) yaklaşık 200 ms",
         "Verbruggen ve ark. 2019", "ayarlandı")
def f_ssrt():
    s = stop_experiment()["normal"]["ssrt"]
    return Result(_status(0.15 <= s <= 0.30), f"SSRT = {s * 1000:.0f} ms",
                  "sağlıklı yetişkinlerde ~150-300 ms")


@finding("V1-23", "V1", "Sağ alt frontal korteks zayıflayınca durdurma yavaşlar",
         "Aron ve ark. 2003", "kendiliğinden")
def f_rifg():
    d = stop_experiment()
    a, b = d["normal"]["ssrt"], d["zayıf rIFG"]["ssrt"]
    return Result(_status(b > a + 0.02), f"SSRT {a * 1000:.0f} → {b * 1000:.0f} ms",
                  "rIFG gücü azalınca SSRT en az 20 ms uzar")


# ----------------------------------------------------------------------
# Targets for later versions (listed so the table shows what is missing)
# ----------------------------------------------------------------------
future("V2-01", "V2", "Uyarılmaya göre keşif/sürdür geçişi (uyarlanır kazanç)",
       "Aston-Jones & Cohen 2005")
future("V2-02", "V2", "Uzun ufukta daha çok yönlü keşif", "Wilson ve ark. 2014")
future("V2-03", "V2", "Serotonin azalınca sabırsızlık artar", "Miyazaki ve ark. 2014")
future("V2-04", "V2", "Stres altında alışkanlığa kayış", "Schwabe & Wolf 2009")
future("V3-01", "V3", "Yeniden öğrenmede hızlanma (savings)", "Napier ve ark. 1992")
future("V3-02", "V3", "Sönmeden sonra kendiliğinden geri dönüş", "Pavlov 1927; Bouton 2004")
future("V3-03", "V3", "Bağlam değişince sönmüş tepkinin geri gelmesi (renewal)",
       "Bouton 2004")
future("V3-04", "V3", "Ebbinghaus unutma eğrisi", "Ebbinghaus 1885")
future("V3-05", "V3", "Yer hücreleri ve yer bulma", "O'Keefe & Dostrovsky 1971; Morris 1984")
future("V4-01", "V4", "Korku koşullanması ve sönmesi", "LeDoux 2000; Milad & Quirk 2002")
future("V4-02", "V4", "Kayıptan kaçınma (kayıp ~2 kat ağır)", "Kahneman & Tversky 1979")
future("V6-01", "V6", "Uzaktaki ödüle yaklaşırken dopamin rampası", "Howe ve ark. 2013")
future("V11-01", "V11", "Büyüklük etkisi: büyük ödüller daha az indirgenir",
       "Green, Myerson & McFadden 1997")
