"""V2 findings: arousal and attention (locus coeruleus, basal forebrain,
dorsal raphe). Every experiment runs on the whole current circuit."""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from ..circuits import build_latest
from ..tasks import attention as at
from ..tasks import choice as ch
from ..tasks import intertemporal as it
from ..tasks import pavlovian as pv
from ..tasks import stop_signal as ss
from ..tasks import waiting as wt
from .findings_v1 import DELAYS, N_SUBJECTS, _fig, _fit_discount, _status
from .registry import Result, finding

# ----------------------------------------------------------------------
# Noradrenaline: bandit with a reversal, recording LC
# ----------------------------------------------------------------------


def _bandit_with_lc(b, rng, n_trials=200, p=(0.7, 0.3), reversal_at=100):
    stri, lc = b.regions["striatum"], b.regions["lc"]
    drive, explore, best = [], [], []
    drive_now = 0.0
    for t in range(n_trials):
        probs = p if t < reversal_at else p[::-1]
        mf = stri.model_free_values(0, 2, stri._rho(b.field)).copy()
        a, r, _ = ch.choice_trial(
            b, 0, 2, 4, lambda a: (1.0 if rng.random() < probs[a] else 0.0, ""))
        # tonic drive in force when the choice was made (set on the
        # previous trial's outcome)
        drive.append(drive_now)
        drive_now = b.field.drive["noradrenaline"]
        explore.append(mf[a] < mf[1 - a] - 1e-9)
        best.append(a == (0 if t < reversal_at else 1))
    return np.array(drive), np.array(explore), np.array(best, dtype=float)


@lru_cache(maxsize=None)
def ne_bandit_experiment():
    out = {}
    for label, lc in (("normal LC", {}), ("sabitlenmiş LC", dict(adaptive=False))):
        D, E, B = [], [], []
        for s in range(N_SUBJECTS):
            b = build_latest(seed=s, lc=lc)
            rng = np.random.default_rng(100 + s)
            d, e, bb = _bandit_with_lc(b, rng)
            D.append(d), E.append(e), B.append(bb)
        out[label] = (np.array(D), np.array(E), np.array(B))
    return out


@finding("V2-01", "V2",
         "Uyarlanır kazanç: ortam değişince tonik noradrenalin yükselir, "
         "uyum sağlanınca düşer", "Aston-Jones & Cohen 2005", "kendiliğinden")
def f_adaptive_gain():
    D, _, _ = ne_bandit_experiment()["normal LC"]
    m = D.mean(0)
    before, after, late = m[80:100].mean(), m[100:120].mean(), m[180:200].mean()
    ok = after > 1.5 * before and late < after
    fig, ax = _fig()
    k = 5
    ax.plot(np.convolve(m, np.ones(k) / k, mode="same"), color="tab:purple")
    ax.axvline(100, color="tab:red", ls=":", label="olasılıklar tersine döndü")
    ax.set_xlabel("deneme")
    ax.set_ylabel("tonik noradrenalin artışı")
    ax.legend()
    ax.set_title("Locus coeruleus tonik etkinliği, iki kollu görev")
    return Result(_status(ok),
                  f"değişimden önce {before:.2f}, hemen sonra {after:.2f}, "
                  f"80 deneme sonra {late:.2f}",
                  "değişimden sonraki 20 denemede önceki 20'nin en az 1,5 katı; "
                  "sonra yeniden düşer", fig,
                  note="LC, sonuç sürprizinin hızlı ortalamasını yavaş "
                       "ortalamasıyla karşılaştırıyor (Yu & Dayan 2005).")


@finding("V2-05", "V2", "Keşif seçimlerinden önce tonik noradrenalin daha yüksek",
         "Jepma & Nieuwenhuis 2011", "tasarımla")
def f_explore_pupil():
    D, E, _ = ne_bandit_experiment()["normal LC"]
    ex = D[:, 20:][E[:, 20:]].mean()
    xp = D[:, 20:][~E[:, 20:]].mean()
    ok = ex > xp * 1.2
    fig, ax = _fig()
    ax.bar([0, 1], [xp, ex], color=["tab:gray", "tab:purple"])
    ax.set_xticks([0, 1], ["sürdür (iyi bilineni seç)", "keşfet"])
    ax.set_ylabel("seçimden önceki tonik NA artışı")
    ax.set_title("Seçimden önce noradrenalin")
    return Result(_status(ok), f"keşif öncesi {ex:.3f}, sürdür öncesi {xp:.3f}",
                  "keşif öncesi en az %20 yüksek", fig,
                  note="Yüksek noradrenalinin seçim kazancını düşürmesi "
                       "modele konuldu; ölçülen, bunun davranışta görünmesi.")


@finding("V2-14", "V2",
         "Sabitlenmiş locus coeruleus tersine çevirmeye uyumu yavaşlatır",
         "Yu & Dayan 2005; Jepma ve ark. 2016", "kendiliğinden")
def f_clamped_lc():
    d = ne_bandit_experiment()
    a = d["normal LC"][2][:, 100:140].mean()
    c = d["sabitlenmiş LC"][2][:, 100:140].mean()
    fig, ax = _fig()
    k = 5
    for label, (_, _, B) in d.items():
        ax.plot(np.convolve(B.mean(0), np.ones(k) / k, mode="same"), label=label)
    ax.axvline(100, color="tab:red", ls=":")
    ax.set_xlabel("deneme")
    ax.set_ylabel("iyi seçeneği seçme oranı")
    ax.set_ylim(0, 1)
    ax.legend()
    ax.set_title("Tersine çevirme, LC normal ve sabit")
    return Result(_status(a > c + 0.03),
                  f"değişimden sonraki 40 denemede iyi seçenek: normal LC "
                  f"%{100 * a:.0f}, sabit LC %{100 * c:.0f}",
                  "normal LC en az 3 puan daha hızlı uyum sağlar", fig)


@lru_cache(maxsize=None)
def lc_phasic_experiment():
    b = build_latest(seed=0, n_cues=5)
    rng = np.random.default_rng(0)
    early, late = [], []
    for k in range(200):
        b.reset()
        for t in range(pv.T):
            cue = np.zeros(5)
            if pv.CUE_ON <= t < pv.REWARD_BIN:
                cue[0] = 1.0
            out = b.step({"cue": cue,
                          "reward": 1.0 if t == pv.REWARD_BIN else 0.0})
            if t == pv.REWARD_BIN:
                (early if k < 5 else late if k >= 150 else []).append(
                    out["lc"]["rate"])
    b.reset()
    omit = None
    for t in range(pv.T):
        cue = np.zeros(5)
        if pv.CUE_ON <= t < pv.REWARD_BIN:
            cue[0] = 1.0
        out = b.step({"cue": cue, "reward": 0.0})
        if t == pv.REWARD_BIN:
            omit = out["lc"]["rate"]
    return float(np.mean(early)), float(np.mean(late)), float(omit)


@finding("V2-13", "V2",
         "Beklenmedik sonuca fazik LC yanıtı; beklenen ödüle yanıt zayıflar",
         "Bouret & Sara 2004; Preuschoff ve ark. 2011", "tasarımla")
def f_lc_phasic():
    e, l, o = lc_phasic_experiment()
    ok = e > 1.5 * l and o > 1.5 * l
    fig, ax = _fig()
    ax.bar(range(3), [e, l, o], color=["tab:purple", "tab:gray", "tab:orange"])
    ax.set_xticks(range(3), ["ilk ödüller", "öğrenilmiş ödül", "beklenen ödül gelmedi"])
    ax.set_ylabel("LC ateşleme (Hz)")
    ax.set_title("Ödül anında locus coeruleus")
    return Result(_status(ok),
                  f"ilk ödüller {e:.1f} Hz, öğrenilmiş {l:.1f} Hz, "
                  f"gelmeyen ödül {o:.1f} Hz",
                  "beklenmedik ödül ve beklenmedik yokluk, öğrenilmiş ödülün "
                  "en az 1,5 katı", fig,
                  note="LC işaretsiz sürprizle (|tahmin hatası|) sürülüyor; "
                       "bu V2'de VTA'dan kısayolla geliyor.")


# ----------------------------------------------------------------------
# Noradrenaline and prefrontal control
# ----------------------------------------------------------------------
NE_LEVELS = (("düşük (LC hasarı)", -0.6), ("normal", 0.0),
             ("orta artış (atomoksetin)", 0.4), ("yüksek (stres)", 1.5))


@lru_cache(maxsize=None)
def ne_stop_experiment():
    out = {}
    for label, off in NE_LEVELS:
        go_all, sig_all = [], {}
        for s in range(4):
            b = build_latest(seed=s, dt=0.001, tonic_noradrenaline=off)
            rng = np.random.default_rng(400 + s)
            go, sig = ss.run_session(b, rng)
            go_all.append(go)
            for k, v in sig.items():
                sig_all.setdefault(k, []).extend(v)
        go = np.concatenate(go_all)
        out[label] = dict(ssrt=ss.ssrt_integration(go, sig_all), go=go.mean())
    return out


def _ssrt_fig():
    d = ne_stop_experiment()
    fig, ax = _fig()
    x = [1 + off for _, off in NE_LEVELS]
    ax.plot(x, [d[k]["ssrt"] * 1000 for k, _ in NE_LEVELS], "o-", color="k")
    for (k, _), xx in zip(NE_LEVELS, x):
        ax.annotate(k, (xx, d[k]["ssrt"] * 1000), fontsize=7,
                    textcoords="offset points", xytext=(4, 4))
    ax.set_xlabel("noradrenalin düzeyi (normal = 1)")
    ax.set_ylabel("SSRT (ms), düşük = iyi")
    ax.set_title("Noradrenalin ve durdurma (ters U)")
    return fig


@finding("V2-07", "V2",
         "Noradrenalin ile prefrontal kontrol arasında ters U (Yerkes-Dodson)",
         "Arnsten 2009; Yerkes & Dodson 1908", "tasarımla")
def f_inverted_u():
    d = ne_stop_experiment()
    s = [d[k]["ssrt"] for k, _ in NE_LEVELS]
    best = min(s[1], s[2])
    ok = s[0] > best + 0.02 and s[3] > best + 0.02
    return Result(_status(ok),
                  "SSRT: " + ", ".join(f"{k} {d[k]['ssrt'] * 1000:.0f} ms"
                                       for k, _ in NE_LEVELS),
                  "hem çok düşük hem çok yüksek noradrenalinde SSRT, en iyi "
                  "düzeyden en az 20 ms uzun", _ssrt_fig(),
                  note="Ters U biçimi prefrontal modele doğrudan konuldu; "
                       "burada sınanan, durdurma davranışına doğru "
                       "yansıması.")


@finding("V2-08", "V2",
         "Noradrenalin geri alım engelleyici (atomoksetin) durdurmayı "
         "hızlandırır, normal tepki hızını değiştirmez",
         "Chamberlain ve ark. 2006", "ayarlandı")
def f_atomoxetine():
    d = ne_stop_experiment()
    n, a = d["normal"], d["orta artış (atomoksetin)"]
    ok = a["ssrt"] < n["ssrt"] - 0.01 and abs(a["go"] - n["go"]) < 0.02
    return Result(_status(ok),
                  f"SSRT {n['ssrt'] * 1000:.0f} → {a['ssrt'] * 1000:.0f} ms; "
                  f"normal tepki {n['go'] * 1000:.0f} → {a['go'] * 1000:.0f} ms",
                  "SSRT en az 10 ms kısalır, normal tepki süresi 20 ms'den az "
                  "değişir",
                  note="Ters U'nun tepe noktası (ne_opt=1,4) bu bulguyu "
                       "verecek biçimde normalin biraz üstüne kondu.")


@lru_cache(maxsize=None)
def stress_habit_experiment():
    out = {}
    for label, stress in (("kontrol", 0.0), ("stres", 1.0)):
        res = []
        for s in range(N_SUBJECTS):
            b = build_latest(seed=s)
            rng = np.random.default_rng(300 + s)
            res.append(ch.devaluation(b, rng, 30, stress_test=stress))
        out[label] = tuple(float(x) for x in np.mean(res, axis=0))
    return out


@finding("V2-04", "V2",
         "Stres altında amaca yönelik davranıştan alışkanlığa kayış",
         "Schwabe & Wolf 2009, 2010", "ayarlandı")
def f_stress_habit():
    d = stress_habit_experiment()
    ratio = {k: dv / max(v, 1e-9) for k, (dv, v) in d.items()}
    ok = (ratio["stres"] > ratio["kontrol"] + 0.2 and d["stres"][1] > 0.5)
    fig, ax = _fig()
    x = np.arange(2)
    ax.bar(x - 0.2, [d[k][1] for k in d], 0.4, label="değeri duran yiyecek")
    ax.bar(x + 0.2, [d[k][0] for k in d], 0.4, label="doyulan yiyecek")
    ax.set_xticks(x, list(d))
    ax.set_ylabel("sönme testinde basma oranı")
    ax.legend()
    ax.set_title("Kısa eğitimden sonra değersizleştirme, stresli test")
    return Result(_status(ok),
                  "; ".join(f"{k}: doyulan/değerli oranı {ratio[k]:.2f}, "
                            f"değerliye basma %{100 * d[k][1]:.0f}" for k in d),
                  "stres oranı en az 0,2 artırır; değerli yiyeceğe basma "
                  "%50'nin üstünde kalır", fig,
                  note="Mekanizma: stres LC üzerinden noradrenalini yükseltiyor; "
                       "bu prefrontal amaç değerlerini zayıflatıyor ve seçim "
                       "kazancını düşürüyor. Yalnız test sırasındaki stres "
                       "modellendi (Schwabe & Wolf 2010); eğitim öncesi stres "
                       "(2009) henüz modelde etkisiz. Stres düzeyi 1 seçildi; "
                       "1,5'te seçim kazancı o kadar düşüyor ki değerli "
                       "yiyeceğe basma da %49'a iniyordu. V3'te striatumun girdisi "
                       "hipokampustan gelmeye başlayınca stresli değerli basma "
                       "%52'den %50'ye indi ve bulgu sınırın altında kaldı; fark, "
                       "30 kişi × 10 test denemesinin ölçüm gürültüsü (±3 puan) "
                       "kadar. Eşik yeniden ayarlanmadı. Ayarlamada hiç kullanılmamış "
                       "ayrı grupta stresli değerli basma %54 ve bulgu geçiyor; bu da "
                       "farkın gürültüden geldiğini gösteriyor.")


# ----------------------------------------------------------------------
# Serotonin: patience
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def serotonin_discount_experiment():
    out = {}
    for label, off in (("normal", 0.0), ("triptofan azaltma", -0.4)):
        b = build_latest(seed=0, tonic_serotonin=off)
        ip = it.indifference_curve(b, DELAYS) / 100.0
        out[label] = (ip, *_fit_discount(ip))
    return out


@finding("V2-06", "V2", "Serotonin azalınca gecikmeli ödül daha dik indirgenir",
         "Schweighofer ve ark. 2008", "tasarımla")
def f_serotonin_discount():
    d = serotonin_discount_experiment()
    kn, kl = d["normal"][1], d["triptofan azaltma"][1]
    fig, ax = _fig()
    dd = np.linspace(0, 365, 200)
    for label, (ip, k, *_r) in d.items():
        ax.plot(DELAYS, ip, "o", label=f"{label} (k={k:.4f})")
        ax.plot(dd, 1 / (1 + k * dd), lw=1)
    ax.set_xlabel("gecikme (gün)")
    ax.set_ylabel("öznel değer")
    ax.legend()
    ax.set_title("Serotonin ve indirgeme")
    return Result(_status(kl > 1.3 * kn), f"k: {kn:.4f} → {kl:.4f}",
                  "serotonin azalınca k en az %30 artar", fig,
                  note="İnsan verisi karışık: Schweighofer ve ark. 2008 etki "
                       "buldu, Crockett ve ark. 2010 bulamadı. Model, "
                       "serotoninin gecikmeleri kısa hissettirdiği varsayımını "
                       "kullanıyor (Doya 2002).")


@lru_cache(maxsize=None)
def waiting_experiment():
    out = {}
    for label, stim in (("uyarım yok", 0.0), ("raphe uyarımı", 1.0)):
        om, rw = [], []
        for s in range(N_SUBJECTS):
            b = build_latest(seed=s)
            rng = np.random.default_rng(500 + s)
            o, r = wt.session(b, rng, 40, stim=stim)
            om.extend(o), rw.extend(r)
        out[label] = (np.array(om), np.array(rw))
    return out


@finding("V2-03", "V2",
         "Serotonin nöronları uyarılınca gecikmeli ödül için daha uzun "
         "beklenir", "Miyazaki ve ark. 2014, 2018", "tasarımla")
def f_waiting():
    d = waiting_experiment()
    o0, r0 = d["uyarım yok"]
    o1, r1 = d["raphe uyarımı"]
    ok = o1.mean() > o0.mean() + 0.5 and np.mean(r1 >= 6.0) > 0.9
    fig, ax = _fig()
    bins = np.arange(0, 16, 0.5)
    ax.hist(o0, bins, alpha=0.6, label=f"uyarım yok (ort. {o0.mean():.1f} s)")
    ax.hist(o1, bins, alpha=0.6, label=f"raphe uyarımı (ort. {o1.mean():.1f} s)")
    ax.axvline(6, color="k", ls=":", label="ödülün normal geldiği an")
    ax.set_xlabel("ödül gelmeyen denemelerde bekleme süresi (s)")
    ax.set_ylabel("deneme sayısı")
    ax.legend(fontsize=8)
    ax.set_title("Gecikmeli ödülü bekleme")
    return Result(_status(ok),
                  f"ödül gelmeyen denemelerde bekleme {o0.mean():.1f} → "
                  f"{o1.mean():.1f} s; ödüllü denemelerde ödüle kadar bekleme "
                  f"%{100 * np.mean(r0 >= 6.0):.0f} / %{100 * np.mean(r1 >= 6.0):.0f}",
                  "uyarım bekleme süresini en az 0,5 s uzatır; ödüllü "
                  "denemelerin %90'ından fazlasında ödüle kadar beklenir", fig,
                  note="Serotoninin 'ödül gelecek' önsel inancını artırdığı "
                       "varsayımı (Miyazaki ve ark. 2018) modele konuldu.")


# ----------------------------------------------------------------------
# Acetylcholine: attention
# ----------------------------------------------------------------------
N_ATT = 10
LESION = dict(tonic_acetylcholine=-0.7, bf=dict(demand_gain=0.15))


@lru_cache(maxsize=None)
def attention_experiment():
    out = {}
    for label, kw, dist in (("normal", {}, False),
                            ("normal + dikkat dağıtıcı", {}, True),
                            ("kolinerjik hasar", LESION, False)):
        H, F, A = [], [], []
        for s in range(N_ATT):
            b = build_latest(seed=s, dt=at.DT, **kw)
            rng = np.random.default_rng(600 + s)
            h, fa, ach = at.session(b, rng, distractor=dist)
            H.append([h[d] for d in at.DURATIONS]), F.append(fa), A.append(ach)
        out[label] = (np.mean(H, axis=0), float(np.mean(F)), float(np.mean(A)))
    return out


def _att_fig():
    d = attention_experiment()
    fig, ax = _fig()
    x = [int(dd * 1000) for dd in at.DURATIONS]
    for label, (h, fa, _a) in d.items():
        ax.plot(range(3), h, "o-", label=f"{label} (yanlış alarm %{100 * fa:.0f})")
    ax.set_xticks(range(3), [f"{v} ms" for v in x])
    ax.set_xlabel("sinyal süresi")
    ax.set_ylabel("isabet oranı")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=7)
    ax.set_title("Sürekli dikkat görevi")
    return fig


@finding("V2-09", "V2", "Sinyal süresi uzadıkça fark etme artar",
         "McGaughy & Sarter 1995", "kendiliğinden")
def f_sat_duration():
    h, fa, _ = attention_experiment()["normal"]
    ok = h[0] < h[1] < h[2] and fa < 0.3
    return Result(_status(ok),
                  "isabet: " + ", ".join(f"{int(d * 1000)} ms %{100 * v:.0f}"
                                         for d, v in zip(at.DURATIONS, h))
                  + f"; yanlış alarm %{100 * fa:.0f}",
                  "isabet süreyle artar; yanlış alarm %30'un altında",
                  _att_fig(),
                  note="Eşik ve sinyal kazancı, kabaca sıçan verisine "
                       "(kısa sinyalde düşük, uzunda yüksek isabet) "
                       "benzeyecek biçimde seçildi. Uzun sinyalde isabet "
                       "%100'e dayanıyor; sıçanlarda yaklaşık %85-90.")


@finding("V2-10", "V2", "Dikkat dağıtıcı fark etmeyi azaltır",
         "McGaughy & Sarter 1995; St. Peters ve ark. 2011", "tasarımla")
def f_distractor():
    d = attention_experiment()
    hn, fn, _ = d["normal"]
    hd, fd, _ = d["normal + dikkat dağıtıcı"]
    ok = hd.mean() < hn.mean() - 0.05
    return Result(_status(ok),
                  f"ortalama isabet %{100 * hn.mean():.0f} → %{100 * hd.mean():.0f}; "
                  f"yanlış alarm %{100 * fn:.0f} → %{100 * fd:.0f}",
                  "dikkat dağıtıcı ortalama isabeti en az 5 puan düşürür",
                  note="Dikkat dağıtıcının hedefle işlem kaynağı için "
                       "yarışması (bölücü normalleştirme) modele konuldu.")


@finding("V2-11", "V2",
         "Bazal önbeyin kolinerjik hasarı isabeti düşürür, doğru reddi korur",
         "McGaughy, Kaiser & Sarter 1996", "kendiliğinden")
def f_cholinergic_lesion():
    d = attention_experiment()
    hn, fn, _ = d["normal"]
    hl, fl, _ = d["kolinerjik hasar"]
    ok = hl.mean() < hn.mean() - 0.2 and abs(fl - fn) < 0.1
    return Result(_status(ok),
                  f"ortalama isabet %{100 * hn.mean():.0f} → %{100 * hl.mean():.0f}; "
                  f"yanlış alarm %{100 * fn:.0f} → %{100 * fl:.0f}",
                  "isabet en az 20 puan düşer; yanlış alarm 10 puandan az "
                  "değişir")


@finding("V2-12", "V2", "Dikkat dağıtıcı varken kortikal asetilkolin artar",
         "St. Peters ve ark. 2011; Sarter, Gehring & Kozak 2006", "tasarımla")
def f_ach_effort():
    d = attention_experiment()
    an, ad = d["normal"][2], d["normal + dikkat dağıtıcı"][2]
    return Result(_status(ad > an * 1.1),
                  f"asetilkolin düzeyi {an:.2f} → {ad:.2f} (normal dinlenme = 1)",
                  "dikkat dağıtıcıyla en az %10 artar",
                  note="Prefrontal korteksin dikkat dağıtıcı varken bazal "
                       "önbeyinden daha çok asetilkolin istemesi modele "
                       "konuldu ('dikkat çabası').")
